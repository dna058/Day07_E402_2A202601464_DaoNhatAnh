"""
test_benchmark.py — Chạy benchmark_tiki.json với SentenceChunker + LocalEmbedder
"""
from __future__ import annotations

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from ingest import build_knowledge_base
from src.chunking import SentenceChunker
from src.embeddings import LocalEmbedder, _mock_embed


BENCHMARK_PATH = "data/k4_ecommerce/benchmark_tiki.json"
DATA_DIR       = "data/k4_ecommerce"
CHUNKER_NAME   = "SentenceChunker(max_sentences_per_chunk=3)"
TOP_K          = 3


def run():
    print("=" * 60)
    print(f"  BENCHMARK TEST — {CHUNKER_NAME} (LOCAL EMBEDDING)")
    print("=" * 60)

    # 1. Khởi tạo Local Embedder
    try:
        print("Đang tải/khởi tạo LocalEmbedder (sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2)...")
        embedder = LocalEmbedder(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        print("=> LocalEmbedder sẵn sàng!")
    except Exception as e:
        print(f"Lỗi khởi tạo LocalEmbedder: {e}")
        print("Fallback về MockEmbedder...")
        embedder = _mock_embed

    # 2. Load benchmark spec
    with open(BENCHMARK_PATH, encoding="utf-8") as f:
        bench = json.load(f)

    print(f"Benchmark ID : {bench['benchmark_id']} v{bench['version']}")
    print(f"Language     : {bench['language']}")
    print(f"Top-K        : {bench['top_k']}")
    print()

    # 3. Build store với SentenceChunker & LocalEmbedder
    chunker = SentenceChunker(max_sentences_per_chunk=3)
    store = build_knowledge_base(DATA_DIR, embedding_fn=embedder, chunker=chunker)
    print(f"Chunks nạp   : {store.get_collection_size()}")
    print("-" * 60)

    queries = bench["queries"]
    total = len(queries)
    pass_count = 0

    for q in queries:
        qid         = q["id"]
        query_text  = q["query"]
        gold_answer = q["gold_answer"]
        mfilter     = q.get("metadata_filter")
        req_facts   = q.get("required_facts", [])

        print(f"\n[{qid}] {query_text}")
        print(f"  Gold: {gold_answer[:80]}...")

        if mfilter:
            results = store.search_with_filter(query_text, top_k=TOP_K, metadata_filter=mfilter)
        else:
            results = store.search(query_text, top_k=TOP_K)

        combined_context = " ".join(r["content"] for r in results).lower()

        print(f"\n  Top-{TOP_K} Chunks Retrieved:")
        for idx, res in enumerate(results, 1):
            doc_id  = res.get("metadata", {}).get("doc_id", "?")
            score   = res.get("score", 0.0)
            preview = res.get("content", "").replace("\n", " ")[:80]
            print(f"    [{idx}] score={score:.4f} | {doc_id} | {preview}...")

        fact_results = []
        for fact_obj in req_facts:
            fact       = fact_obj["fact"]
            phrases    = fact_obj["evidence_phrases"]
            found      = any(ph.lower() in combined_context for ph in phrases)
            fact_results.append((fact, phrases, found))

        print(f"\n  Fact-check ({len(req_facts)} facts):")
        query_pass = True
        for fact, phrases, found in fact_results:
            status = "✓ FOUND" if found else "✗ MISSING"
            if not found:
                query_pass = False
            print(f"    {status}  \"{fact[:60]}\"")
            if not found:
                print(f"           Phrases cần tìm: {phrases}")

        if query_pass:
            pass_count += 1
            print(f"\n  => KẾT QUẢ: PASS ✓")
        else:
            print(f"\n  => KẾT QUẢ: FAIL ✗")

        print("-" * 60)

    print(f"\n{'='*60}")
    print(f"  TỔNG KẾT: {pass_count}/{total} queries PASS")
    print(f"  Chunker  : {CHUNKER_NAME}")
    print(f"  Embedder : Local (paraphrase-multilingual-MiniLM-L12-v2)")
    print(f"{'='*60}")


if __name__ == "__main__":
    run()
