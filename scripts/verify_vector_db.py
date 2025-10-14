#!/usr/bin/env python3
"""Verify vector database status and contents."""

import chromadb
from pathlib import Path


def verify_vector_db():
    """Check Chroma database collections and embedding counts."""

    # Connect to Chroma
    db_path = Path(__file__).parent.parent / "data" / "chroma_db"

    if not db_path.exists():
        print("❌ Vector database not found at:", db_path)
        return False

    print(f"✅ Vector database found at: {db_path}")
    print(f"📊 Database size: {sum(f.stat().st_size for f in db_path.rglob('*') if f.is_file()) / 1024 / 1024:.2f} MB\n")

    try:
        client = chromadb.PersistentClient(path=str(db_path))
        collections = client.list_collections()

        print(f"📚 Found {len(collections)} collections:\n")

        total_embeddings = 0
        for collection in collections:
            count = collection.count()
            total_embeddings += count

            # Get sample to check dimensions
            if count > 0:
                try:
                    sample = collection.get(limit=1, include=["embeddings", "metadatas"])
                    if sample["embeddings"] and len(sample["embeddings"]) > 0:
                        embedding_dim = len(sample["embeddings"][0])
                    else:
                        embedding_dim = "N/A"
                    metadata_sample = sample["metadatas"][0] if sample["metadatas"] and len(sample["metadatas"]) > 0 else {}
                except Exception as e:
                    embedding_dim = f"Error: {e}"
                    metadata_sample = {}
            else:
                embedding_dim = "N/A"
                metadata_sample = {}

            print(f"  📁 Collection: {collection.name}")
            print(f"     ID: {collection.id}")
            print(f"     Count: {count:,} embeddings")
            print(f"     Dimensions: {embedding_dim}")
            print(f"     Sample metadata: {metadata_sample}")
            print()

        print(f"✅ Total embeddings across all collections: {total_embeddings:,}")

        # Expected counts
        expected_verses = 719
        expected_commentaries = 22000
        expected_qa = 3500
        expected_total = expected_verses + expected_commentaries + expected_qa

        print(f"\n📊 Expected vs. Actual:")
        print(f"   Expected total: ~{expected_total:,} embeddings")
        print(f"   Actual total: {total_embeddings:,} embeddings")

        if total_embeddings >= expected_total * 0.9:  # 90% threshold
            print(f"   ✅ Database appears complete ({total_embeddings/expected_total*100:.1f}% of expected)")
            return True
        elif total_embeddings > 0:
            print(f"   ⚠️  Database partially populated ({total_embeddings/expected_total*100:.1f}% of expected)")
            return False
        else:
            print(f"   ❌ Database is empty")
            return False

    except Exception as e:
        print(f"❌ Error accessing database: {e}")
        return False


if __name__ == "__main__":
    is_complete = verify_vector_db()

    print("\n" + "="*60)
    if is_complete:
        print("✅ VERDICT: Vector database is ready for agent development")
        print("   Next step: Proceed to Phase 2 (Build Retrieval Agent)")
    else:
        print("⚠️  VERDICT: Vector database needs work")
        print("   Next step: Complete Phase 1 (Generate embeddings)")
    print("="*60)
