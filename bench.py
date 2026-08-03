"""
bench.py — Chạy benchmark 5 câu hỏi đánh giá trên corpus k4_ecommerce
"""
from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

from ingest import build_knowledge_base
from src.agent import KnowledgeBaseAgent
from src.chunking import RecursiveChunker, FixedSizeChunker, SentenceChunker
from src.embeddings import _mock_embed, LocalEmbedder, OpenAIEmbedder, EMBEDDING_PROVIDER_ENV


def get_embedder():
    """Chọn embedder theo biến môi trường EMBEDDING_PROVIDER."""
    load_dotenv(override=False)
    provider = os.getenv(EMBEDDING_PROVIDER_ENV, "mock").strip().lower()
    if provider == "local":
        try:
            return LocalEmbedder()
        except Exception:
            print("Local embedder không sẵn sàng, fallback về mock.")
            return _mock_embed
    elif provider == "openai":
        try:
            return OpenAIEmbedder()
        except Exception:
            print("OpenAI embedder không sẵn sàng, fallback về mock.")
            return _mock_embed
    return _mock_embed


# 5 Benchmark Query chuẩn của nhóm (K4 Ecommerce)
BENCHMARK_QUERIES = [
    {
        "id": 1,
        "query": "Khách hàng được kiểm tra gì khi nhận hàng Tiki?",
        "filter": {"customer_role": "buyer"},
        "gold_answer": "Khách hàng được mở niêm phong thùng hàng của Tiki để kiểm tra hình thức bên ngoài, số lượng và tình trạng thùng hàng trước khi ký nhận.",
    },
    {
        "id": 2,
        "query": "Nhà bán có bao nhiêu ngày để phản hồi phương án xử lý đơn đổi trả?",
        "filter": {"customer_role": "seller"},
        "gold_answer": "Nhà Bán phản hồi phương án xử lý trên Seller Center trong 02 ngày làm việc.",
    },
    {
        "id": 3,
        "query": "Tỷ lệ phí hoa hồng của Nhà Bán Tiki là bao nhiêu?",
        "filter": {"customer_role": "seller"},
        "gold_answer": "Phí hoa hồng dao động từ 1% đến 30% giá trị sản phẩm tùy thuộc vào ngành hàng.",
    },
    {
        "id": 4,
        "query": "Thời gian hoàn tiền về thẻ ngân hàng mất bao lâu?",
        "filter": {"customer_role": "buyer"},
        "gold_answer": "Thời gian hoàn tiền về thẻ ngân hàng từ 5 đến 15 ngày làm việc.",
    },
    {
        "id": 5,
        "query": "Quy trình giải quyết tranh chấp giữa Người Mua và Nhà Bán Tiki gồm mấy bước?",
        "filter": None, # dành cho cả 2 hoặc chung
        "gold_answer": "Quy trình gồm 4 bước: 1. Tự thương lượng (24h), 2. Yêu cầu Tiki can thiệp, 3. Cung cấp bằng chứng (48h), 4. Tiki ra quyết định (5 ngày).",
    },
]


def run_benchmark():
    data_dir = os.getenv("LAB_DATA_DIR", "data/k4_ecommerce")
    embedder = get_embedder()
    backend_name = getattr(embedder, "_backend_name", embedder.__class__.__name__)

    # Strategy riêng của cá nhân: RecursiveChunker với chunk_size=400
    my_strategy_name = "RecursiveChunker(chunk_size=400)"
    chunker = RecursiveChunker(chunk_size=400)

    print("==================================================================")
    print("           BENCHMARK RETRIEVAL STRATEGY — LAB 07                 ")
    print("==================================================================")
    print(f"Data Dir      : {data_dir}")
    print(f"Strategy      : {my_strategy_name}")
    print(f"Embedder      : {backend_name}")

    store = build_knowledge_base(data_dir, embedding_fn=embedder, chunker=chunker)
    total_chunks = store.get_collection_size()
    print(f"Total Chunks  : {total_chunks}")
    print("------------------------------------------------------------------\n")

    agent = KnowledgeBaseAgent(store=store, llm_fn=lambda prompt: "[LLM Output Prompt Preview]\n" + prompt[:300] + "...")

    for q in BENCHMARK_QUERIES:
        qid = q["id"]
        query_text = q["query"]
        metadata_filter = q["filter"]
        gold = q["gold_answer"]

        print(f"Query #{qid}: {query_text}")
        print(f"Metadata Filter: {metadata_filter}")
        print(f"Gold Answer: {gold}")

        if metadata_filter:
            results = store.search_with_filter(query_text, top_k=3, metadata_filter=metadata_filter)
        else:
            results = store.search(query_text, top_k=3)

        print("\nTop-3 Chunks Retrieved:")
        for idx, res in enumerate(results, 1):
            score = res.get("score", 0.0)
            doc_id = res.get("metadata", {}).get("doc_id", "unknown")
            preview = res.get("content", "").replace("\n", " ")[:100]
            print(f"  [{idx}] score={score:.4f} | doc_id={doc_id} | content={preview}...")

        answer = agent.answer(query_text, top_k=3)
        print("\nAgent Answer:")
        print(f"  {answer[:200]}...")
        print("------------------------------------------------------------------\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(run_benchmark())
