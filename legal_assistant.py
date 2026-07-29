#!/usr/bin/env python3
"""
Standalone Legal Assistant that can run independently without FastAPI
This version handles Qdrant locking issues and provides a clean CLI interface
"""

import json
import sys
import time
import atexit
import numpy as np
import ollama
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue

class LegalAssistant:
    def __init__(self):
        self.qdrant_path = "qdrant_storage"
        self.collection_name = "legal_docs"
        self.device = "cpu"
        
        # Initialize components
        self.qdrant_client = None
        self.embedding_model = None
        self.setup_components()
        
        # Register cleanup
        atexit.register(self.cleanup)
    
    def setup_components(self):
        """Initialize Qdrant client and embedding model"""
        print("🚀 Initializing Legal Assistant...")
        
        # 1. Initialize embedding model
        try:
            print("📊 Loading embedding model...")
            self.embedding_model = SentenceTransformer("intfloat/e5-small-v2").to(self.device)
            print("✅ Embedding model loaded successfully")
        except Exception as e:
            print(f"❌ Error loading embedding model: {e}")
            sys.exit(1)
        
        # 2. Initialize Qdrant client with retry logic
        print("🔍 Connecting to Qdrant storage...")
        max_retries = 5
        
        for attempt in range(max_retries):
            try:
                self.qdrant_client = QdrantClient(path=self.qdrant_path)
                
                # Test the connection
                collections = self.qdrant_client.get_collections()
                collection_names = [c.name for c in collections.collections]
                
                if self.collection_name in collection_names:
                    print(f"✅ Connected to Qdrant. Found collection: {self.collection_name}")
                    return
                else:
                    print(f"⚠️  Collection '{self.collection_name}' not found.")
                    print(f"Available collections: {collection_names}")
                    return
                    
            except Exception as e:
                if "already accessed" in str(e) or "permission denied" in str(e).lower():
                    print(f"🔒 Attempt {attempt + 1}: Qdrant storage is locked by another process.")
                    if attempt < max_retries - 1:
                        print("⏳ Retrying in 3 seconds...")
                        time.sleep(3)
                        continue
                    else:
                        print("❌ Could not access Qdrant after multiple attempts.")
                        print("💡 Please stop other processes using Qdrant or wait for them to finish.")
                        sys.exit(1)
                else:
                    print(f"❌ Unexpected error: {e}")
                    sys.exit(1)
    
    def retrieve_legal_text(self, query: str, top_k: int = 2) -> list[str]:
        """Retrieve the top-k most relevant legal sections from Qdrant"""
        if not self.qdrant_client:
            return ["Qdrant client not available."]
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode(query, convert_to_numpy=True).tolist()
            
            # Search the collection
            search_results = self.qdrant_client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=top_k,
                with_payload=True
            )
            
            # Extract relevant legal text
            retrieved_texts = [point.payload.get("text", "") for point in search_results]
            
            if not retrieved_texts:
                return ["No relevant legal text found for your query."]
            
            return retrieved_texts
            
        except Exception as e:
            print(f"⚠️  Error retrieving legal text: {e}")
            return ["Could not retrieve legal text. Please try again."]
    
    def query_deepseek(self, query: str) -> str:
        """Query DeepSeek-R1 with legal context and stream the response"""
        print(f"🔍 Searching for relevant legal context...")
        
        # Get relevant legal passages
        retrieved_texts = self.retrieve_legal_text(query)
        
        # Build the prompt
        prompt = f"""
You are a legal AI assistant. Answer the legal query concisely and accurately.

**Query:** {query}

**Relevant Legal Sections:**
{retrieved_texts[0] if retrieved_texts else "No relevant legal text found."}

Provide a short and precise legal explanation based on the context provided.
"""
        
        print(f"🤖 Asking DeepSeek-R1...")
        print("=" * 60)
        
        try:
            # Stream response from DeepSeek-R1
            stream = ollama.chat(
                model="deepseek-r1:32b",
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0.2, "max_tokens": 300},
                stream=True
            )
            
            response_text = ""
            for chunk in stream:
                content = chunk.get("message", {}).get("content", "")
                if content:
                    print(content, end="", flush=True)
                    response_text += content
            
            print()  # Final newline
            print("=" * 60)
            return response_text.strip()
            
        except Exception as e:
            error_msg = f"❌ Error querying DeepSeek: {e}"
            if "connection" in str(e).lower() or "refused" in str(e).lower():
                error_msg += "\n💡 Make sure Ollama is running: 'ollama serve'"
            print(error_msg)
            return ""
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.qdrant_client:
                self.qdrant_client.close()
        except Exception:
            pass
    
    def run_interactive(self):
        """Run the interactive CLI interface"""
        print("\n" + "=" * 60)
        print("🏛️  LEGAL ASSISTANT - Interactive Mode")
        print("=" * 60)
        print("Ask legal questions and get AI-powered answers!")
        print("Type 'quit', 'exit', or press Ctrl+C to exit")
        print("=" * 60)
        
        try:
            while True:
                print()
                query = input("📝 Enter your legal question: ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if not query:
                    print("⚠️  Please enter a question.")
                    continue
                
                print()
                self.query_deepseek(query)
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")

def main():
    """Main entry point"""
    try:
        assistant = LegalAssistant()
        assistant.run_interactive()
    except Exception as e:
        print(f"❌ Failed to start Legal Assistant: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
