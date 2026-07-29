from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import json
import signal
import sys
from datetime import datetime
from typing import AsyncGenerator, Dict, Any
import asyncio
import numpy as np
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
import ollama

# Configure FastAPI to use a single process to avoid Qdrant lock issues
os.environ["UVICORN_WORKERS"] = "1"

app = FastAPI(title="Legal Assistant API")

# Allow CORS for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create a separate route for the main HTML page
@app.get("/", response_class=HTMLResponse)
async def get_index():
    with open("Frontend/samp.html", "r", encoding="utf-8") as f:
        return f.read()

# Serve static files from Frontend directory
app.mount("/static", StaticFiles(directory="Frontend"), name="static")

# Initialize models and clients once at startup instead of per-request
# This prevents the Qdrant locking issue
device = "cpu"
embedding_model = SentenceTransformer("intfloat/e5-small-v2").to(device)
collection_name = "legal_docs"

# Create a single Qdrant client instance for the app
# We'll use a connection strategy that checks if the storage is locked
try:
    # Connect to the storage path from app_Qdrant
    qdrant_path = "qdrant_storage"
    # Create a client that will be initialized during startup event
    qdrant_client = None
    
    # Try to create a shared function for legal text retrieval
    def retrieve_legal_text(query, top_k=2):
        """Retrieve legal text using the global qdrant client"""
        global qdrant_client
        if qdrant_client is None:
            return ["Qdrant client not initialized. Please wait."]
        
        try:
            # Generate query embedding
            query_embedding = embedding_model.encode(query, convert_to_numpy=True).tolist()

            # Search using our Qdrant client
            search_results = qdrant_client.search(
                collection_name=collection_name,
                query_vector=query_embedding,
                limit=top_k,
                with_payload=True
            )

            # Extract relevant legal text
            retrieved_texts = [point.payload.get("text", "") for point in search_results]
            return retrieved_texts if retrieved_texts else ["No relevant legal text found."]
        except Exception as e:
            print(f"Error in retrieve_legal_text: {e}")
            return ["Could not retrieve legal text. Please try again."]
            
except Exception as e:
    print(f"Warning: Could not set up Qdrant client: {e}")
    # Define a fallback function if import fails
    def retrieve_legal_text(query, top_k=2):
        return ["Could not retrieve legal text. Please check your Qdrant setup."]

# Function to retrieve legal text directly using our single instance
def retrieve_legal_text_safely(query, top_k=2):
    """Retrieve top-k most relevant legal sections without locking issues."""
    global qdrant_client
    
    if qdrant_client is None:
        return ["Qdrant client not initialized. Please try again later."]
        
    try:
        # Generate query embedding
        query_embedding = embedding_model.encode(query, convert_to_numpy=True).tolist()

        # Search using our Qdrant client
        search_results = qdrant_client.search(
            collection_name=collection_name,
            query_vector=query_embedding,
            limit=top_k,
            with_payload=True
        )

        # Extract relevant legal text
        retrieved_texts = [point.payload.get("text", "") for point in search_results]
        if retrieved_texts:
            return retrieved_texts
        else:
            print("No relevant legal texts found in Qdrant")
            return ["No relevant legal text found for your query."]
    except Exception as e:
        print(f"Error retrieving legal text: {e}")
        return [f"Could not retrieve legal text. Error: {str(e)}"]

# API endpoint for streaming chat responses with thinking support
@app.post("/query_deepseek_r1/")
async def query_deepseek_r1(request: Request):
    """Process legal queries and stream responses from the LLM with thinking/answer separation"""
    # Parse request data
    data = await request.json()
    query = data.get("query", "")
    show_thinking = data.get("show_thinking", False)  # Option to show/hide thinking
    
    if not query:
        return {"error": "No query provided"}
        
    # Use our safe retrieval function
    try:
        # First try to use the imported function (for consistent results)
        retrieved_texts = retrieve_legal_text(query)
    except Exception:
        # If that fails, use our safe internal function
        retrieved_texts = retrieve_legal_text_safely(query)
    
    # Build the prompt with the query and retrieved legal texts
    prompt = f"""
    You are a legal AI assistant. Answer the legal query concisely.

    **Query:** {query}
    
    **Relevant Legal Sections:**
    {retrieved_texts[0] if retrieved_texts else "No relevant legal text found."}

    Provide a short and precise legal explanation.
    """

    # Stream the response with OpenWebUI-style thinking/answer separation
    async def generate():
        try:
            print(f"Starting LLM streaming for query: {query[:30]}...")
            
            # Add demo thinking content if requested
            if show_thinking:
                yield "<think>"
                yield "Analyzing your legal query and searching through relevant legal precedents..."
                await asyncio.sleep(0.1)
                yield " Let me examine the specific legal framework that applies to your situation."
                await asyncio.sleep(0.1)
                yield "</think>"
            
            # Stream from DeepSeek-R1 model
            for chunk in ollama.chat(
                model="deepseek-r1:32b",
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0.2, "max_tokens": 400},
                stream=True
            ):
                content = chunk.get("message", {}).get("content", "")
                if content:
                    # DeepSeek-R1 naturally uses <think>...</think> tags
                    # Just pass through the content as-is for proper parsing
                    yield content
                    
                    # Add small delay for natural streaming
                    await asyncio.sleep(0.02)
            
            print("LLM streaming completed")
            
        except Exception as e:
            print(f"Error in LLM streaming: {e}")
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            if "connection" in str(e).lower() or "refused" in str(e).lower():
                error_msg = "Ollama server is not running. Please start Ollama with 'ollama serve' command."
            yield error_msg
    
    # Return the streaming response with proper headers for fetch streaming
    headers = {
        "Content-Type": "text/plain",
        "Cache-Control": "no-cache",
        "X-Accel-Buffering": "no",  # Disable buffering in Nginx if used
        "Access-Control-Allow-Origin": "*",
    }
    return StreamingResponse(generate(), media_type="text/plain", headers=headers)

# Initialize data on startup
@app.on_event("startup")
async def startup_event():
    print("Starting up Legal Assistant API...")
    
    # Initialize the Qdrant client - this is the only place where we access the file storage
    global qdrant_client
    try:
        print(f"Initializing Qdrant client from '{qdrant_path}'...")
        
        # Try to connect with a timeout to handle locks gracefully
        import time
        max_retries = 3
        for attempt in range(max_retries):
            try:
                qdrant_client = QdrantClient(path=qdrant_path)
                print("Qdrant client initialized successfully!")
                
                # Test the connection
                collections = qdrant_client.get_collections()
                print(f"Available collections: {[c.name for c in collections.collections]}")
                break
                
            except Exception as e:
                if "already accessed" in str(e) or "permission denied" in str(e).lower():
                    print(f"Attempt {attempt + 1}: Qdrant storage is locked. Retrying in 2 seconds...")
                    if attempt < max_retries - 1:
                        time.sleep(2)
                        continue
                    else:
                        print("Could not access Qdrant storage. Using fallback mode.")
                        qdrant_client = None
                        break
                else:
                    raise e
                    
    except Exception as e:
        print(f"Error initializing Qdrant client: {e}")
        print("Using fallback mode - some features may be limited")
        qdrant_client = None
    
    print("Ready to serve requests!")

# Graceful shutdown
@app.on_event("shutdown")
async def shutdown_event():
    print("Shutting down Legal Assistant API...")
    
    # Cleanup global resources
    global qdrant_client
    try:
        if qdrant_client:
            print("Closing Qdrant client...")
            # Qdrant client cleanup (if it has a close method)
            if hasattr(qdrant_client, 'close'):
                qdrant_client.close()
            qdrant_client = None
            
        # Give time for cleanup
        await asyncio.sleep(0.5)
        print("Shutdown complete!")
        
    except Exception as e:
        print(f"Error during shutdown: {e}")
        # Don't raise the error, just log it

# Debug endpoint to check system status
@app.get("/api/status")
async def get_status():
    """Return the status of the API and connected services"""
    try:
        qdrant_status = "Connected" if qdrant_client else "Not connected"
        embedding_status = "Loaded" if embedding_model else "Not loaded"
        
        return {
            "status": "ok",
            "qdrant": qdrant_status,
            "embedding_model": embedding_status,
            "collection_name": collection_name
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Test endpoint for frontend debugging
@app.post("/api/test")
async def test_endpoint(request: Request):
    """Simple test endpoint to verify frontend-backend communication"""
    data = await request.json()
    return {
        "message": "Test successful!",
        "received": data,
        "timestamp": str(datetime.now())
    }

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n🛑 Received interrupt signal. Shutting down gracefully...")
    
    # Cleanup global resources immediately
    global qdrant_client
    try:
        if qdrant_client:
            print("Closing Qdrant client...")
            if hasattr(qdrant_client, 'close'):
                qdrant_client.close()
            qdrant_client = None
    except Exception as e:
        print(f"Error during cleanup: {e}")
    
    print("✅ Cleanup complete. Goodbye!")
    sys.exit(0)

if __name__ == "__main__":
    # Register signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Run the FastAPI server with a single worker to avoid Qdrant locking issues
    print("Starting FastAPI server on http://localhost:8000")
    print("Frontend files served from Frontend/ directory")
    print("Press Ctrl+C to stop the server")
    
    try:
        uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False, workers=1)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
    finally:
        print("👋 Server shutdown complete")
