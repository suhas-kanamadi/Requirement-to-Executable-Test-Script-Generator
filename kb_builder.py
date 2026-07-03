"""
kb_builder.py
-------------
Run this ONCE to embed your knowledge base into ChromaDB.
Command: python kb_builder.py

It creates a local folder called 'chroma_db/' in your project directory.
"""

import chromadb
from sentence_transformers import SentenceTransformer
from knowledge_base import KNOWLEDGE_BASE


def build_knowledge_base(db_path: str = "./chroma_db"):
    print("=" * 55)
    print("  Building Knowledge Base")
    print("=" * 55)

    # 1. Load embedding model (downloads ~90MB on first run)
    print("\n[1/3] Loading embedding model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    print("      Model loaded.")

    # 2. Connect to ChromaDB (creates folder if not exists)
    print("[2/3] Connecting to ChromaDB...")
    client = chromadb.PersistentClient(path=db_path)

    # Delete old collection if rebuilding
    try:
        client.delete_collection("test_patterns")
        print("      Cleared existing collection.")
    except Exception:
        pass

    collection = client.create_collection(
        name="test_patterns",
        metadata={"hnsw:space": "cosine"}
    )

    # 3. Embed and store all entries
    print(f"[3/3] Embedding {len(KNOWLEDGE_BASE)} knowledge base entries...")

    texts = [entry["text"] for entry in KNOWLEDGE_BASE]
    ids   = [entry["id"]   for entry in KNOWLEDGE_BASE]
    metas = [{"tags": entry["tags"]} for entry in KNOWLEDGE_BASE]

    embeddings = model.encode(texts, show_progress_bar=True).tolist()

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metas
    )

    print(f"\n  Done! {len(KNOWLEDGE_BASE)} entries stored in '{db_path}/'")
    print("  You can now run: streamlit run app.py")
    print("=" * 55)


if __name__ == "__main__":
    build_knowledge_base()
