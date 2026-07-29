import json
import numpy as np
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

# ✅ Load Faster Embedding Model (Optimized for CPU)
device = "cpu"
embedding_model = SentenceTransformer("intfloat/e5-small-v2").to(device)  # Faster than MiniLM

# ✅ Paths
input_json_path = "pdf_to_text/Laws_structured.json"

# ✅ Initialize Qdrant (In-memory or persistent)
qdrant = QdrantClient(path="qdrant_storage")  # Persistent storage (stored locally)
collection_name = "legal_docs"

# ✅ Create Collection with HNSW index for better recall
qdrant.recreate_collection(
    collection_name=collection_name,
    vectors_config=VectorParams(size=embedding_model.get_sentence_embedding_dimension(), distance=Distance.COSINE)
)

metadata = []  # Store metadata (ID → Chunk Text)
doc_id = 0  # Unique ID for each chunk

chunk_size = 200
chunk_overlap = 50
text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)

# ✅ Load Extracted Legal Text
with open(input_json_path, "r", encoding="utf-8") as f:
    laws_data = json.load(f)

for law_name, chapters in laws_data.items():
    print(f"📖 Processing {law_name}...")

    for chapter_name, chapter_content in chapters.items():
        text_chunks = text_splitter.split_text(chapter_content)  # ✅ Split text
        embeddings = embedding_model.encode(text_chunks, batch_size=16, convert_to_numpy=True)  # ✅ Compute embeddings

        # ✅ Store embeddings in Qdrant
        points = [
            PointStruct(id=doc_id + i, vector=emb.tolist(), payload={
                "law": law_name,
                "chapter": chapter_name,
                "text": chunk.strip()
            }) 
            for i, (emb, chunk) in enumerate(zip(embeddings, text_chunks)) if chunk.strip()
        ]

        qdrant.upsert(collection_name=collection_name, points=points)
        metadata.extend(points)  # ✅ Store metadata
        doc_id += len(points)

print(f"✅ Qdrant database initialized with {doc_id} chunks.")