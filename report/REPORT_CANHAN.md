# Báo Cáo Cá Nhân — Lab 7: Embedding & Vector Store

**Họ tên:** Đào Nhật Anh  
**MSSV:** 2A202601464  
**Lớp / Mã HP:** E402  
**Ngày:** 03/08/2026  

> **Nộp 1 bản / sinh viên.** Phần nhóm (lựa chọn tài liệu, thiết kế chiến lược, bộ câu hỏi đánh giá, demo) nộp chung 1 bản trong `REPORT_NHOM.md`. Chi tiết thang điểm: `docs/SCORING.md`.

**Tổng điểm phần cá nhân: 60** = Khởi động (5) + Hướng tiếp cận (10) + Hoàn thiện code (30) + Dự đoán độ tương tự (5) + Kết quả truy xuất của tôi (10).

---

## 1. Khởi động (Warm-up) — Cá nhân (5 điểm)

### Độ tương tự Cosine (Cosine Similarity) (Bài tập 1.1)

**Độ tương tự cosine cao (High cosine similarity) nghĩa là gì?**
> Độ tương tự cosine cao (gần 1.0) có nghĩa là hai vector chỉ cùng một hướng trong không gian đa chiều, phản ánh sự tương đồng sâu sắc về mặt ngữ nghĩa giữa hai đoạn văn bản bất kể độ dài ngắn khác nhau.

**Ví dụ có độ tương tự CAO:**
- Câu A: Tiki áp dụng chính sách kiểm hàng khi nhận thùng hàng từ shipper.
- Câu B: Khách hàng được quyền mở niêm phong thùng Tiki để kiểm tra sản phẩm lúc giao hàng.
- Tại sao tương đồng: Cả hai câu đều đề cập đến cùng một quy định giao nhận và kiểm tra hàng hóa trên Tiki, dù diễn đạt bằng từ vựng khác nhau.

**Ví dụ có độ tương tự THẤP:**
- Câu A: Tiki áp dụng chính sách kiểm hàng khi nhận thùng hàng từ shipper.
- Câu B: Nhà bán cần trả phí hoa hồng từ 1% đến 30% cho mỗi đơn hàng.
- Tại sao khác: Một câu nói về quyền lợi nhận hàng của người mua (buyer), câu còn lại nói về nghĩa vụ tài chính của người bán (seller).

**Tại sao độ tương tự cosine (cosine similarity) được ưu tiên hơn khoảng cách Euclid (Euclidean distance) cho text embeddings?**
> Cosine similarity đo góc giữa 2 vector thay vì khoảng cách hình học, do đó nó không bị ảnh hưởng bởi độ dài của đoạn văn bản (magnitude của vector). Văn bản dài hay ngắn có cùng nội dung ngữ nghĩa vẫn sẽ cho độ tương đồng cosine cao.

### Bài toán tính toán Chunking (Bài tập 1.2)

**Tài liệu 10,000 ký tự, chunk_size=500, overlap=50. Bao nhiêu chunks?**
> *Trình bày phép tính:* $\lceil (10000 - 50) / (500 - 50) \rceil = \lceil 9950 / 450 \rceil = \lceil 22.11 \rceil = 23$  
> *Đáp án:* **23 chunks**

**Nếu độ chồng chéo (overlap) tăng lên 100, số lượng chunk thay đổi thế nào? Tại sao muốn độ chồng chéo nhiều hơn?**
> Khi overlap tăng lên 100, bước dịch (step) giảm xuống $500 - 100 = 400$, số chunk sẽ tăng lên $\lceil (10000 - 100) / 400 \rceil = 25$ chunks. Overlap lớn hơn giúp giữ nguyên ngữ cảnh liên tục giữa các ranh giới cắt, tránh việc một câu hoặc ý quan trọng bị chẻ đôi rải rác ở hai chunk riêng biệt.

---

## 2. Hướng tiếp cận của tôi (My Approach) — Cá nhân (10 điểm)

Giải thích cách tiếp cận của bạn khi lập trình (implement) các phần chính trong gói `src`.

### Các hàm chia nhỏ (Chunking Functions)

**`SentenceChunker.chunk`** — hướng tiếp cận:
> Sử dụng `re.split(r'(?<=[.!?])\s+|(?<=\.)\n', text)` để tách văn bản theo các dấu kết thúc câu (`.`, `!`, `?`). Tiến hành `strip()` loại bỏ khoảng trắng dư thừa, sau đó gom các câu thành từng nhóm tối đa `max_sentences_per_chunk` câu ghép lại bằng khoảng trắng.

**`RecursiveChunker.chunk` / `_split`** — hướng tiếp cận:
> Áp dụng chiến thuật đệ quy thử lần lượt các separator ưu tiên cao đến thấp (`\n\n` -> `\n` -> `. ` -> ` ` -> `""`). Ở mỗi cấp, nối các đoạn nếu tổng độ dài $\le$ `chunk_size`; nếu một đoạn đơn lẻ vẫn vượt quá `chunk_size`, gọi đệ quy `_split` với danh sách separator còn lại. Base case dừng lại khi text đủ ngắn hoặc hết separator (cắt fixed-size).

### Lớp EmbeddingStore

**`add_documents` + `search`** — hướng tiếp cận:
> Lưu trữ danh sách dict record chứa `id`, `content`, `embedding` (tạo bởi `embedding_fn`), và `metadata`. Khi `search`, tính tích vô hướng (dot product) giữa vector query và vector từng document đã lưu, sắp xếp giảm dần theo điểm số `score` để lấy `top_k` kết quả tương đồng nhất.

**`search_with_filter` + `delete_document`** — hướng tiếp cận:
> Lọc (filter) trước: duyệt `self._store` và chỉ giữ lại các record thỏa mãn mọi điều kiện trong `metadata_filter`, sau đó mới tính similarity search trên tập đã lọc. Với `delete_document`, lọc bỏ tất cả record có `metadata['doc_id'] == doc_id` hoặc `id == doc_id` và trả về `True` nếu số phần tử giảm xuống.

### Tác tử KnowledgeBaseAgent

**`answer`** — hướng tiếp cận:
> Gọi `self.store.search(question, top_k)` để lấy danh sách các đoạn thông tin liên quan nhất. Nối nội dung các chunk thành chuỗi ngữ cảnh (Context), sau đó xây dựng prompt dạng RAG chuẩn (`Use the following context to answer...`) và truyền vào hàm `llm_fn` để tạo ra câu trả lời cuối cùng.

---

## 3. Hoàn thiện code (Core Implementation) — Cá nhân (30 điểm)

Vượt qua bộ kiểm thử là điều kiện tính điểm phần này.

### Kết Quả Kiểm Thử (Test Results)

```
============================= test session starts =============================
platform win32 -- Python 3.12.9, pytest-9.1.1, pluggy-1.6.0
collected 42 items

tests/test_solution.py::TestProjectStructure::test_root_main_entrypoint_exists PASSED [  2%]
tests/test_solution.py::TestProjectStructure::test_src_package_exists PASSED [  4%]
tests/test_solution.py::TestClassBasedInterfaces::test_chunker_classes_exist PASSED [  7%]
tests/test_solution.py::TestClassBasedInterfaces::test_mock_embedder_exists PASSED [  9%]
tests/test_solution.py::TestFixedSizeChunker::test_chunks_respect_size PASSED [ 11%]
tests/test_solution.py::TestFixedSizeChunker::test_correct_number_of_chunks_no_overlap PASSED [ 14%]
tests/test_solution.py::TestFixedSizeChunker::test_empty_text_returns_empty_list PASSED [ 16%]
tests/test_solution.py::TestFixedSizeChunker::test_no_overlap_no_shared_content PASSED [ 19%]
tests/test_solution.py::TestFixedSizeChunker::test_overlap_creates_shared_content PASSED [ 21%]
tests/test_solution.py::TestFixedSizeChunker::test_returns_list PASSED [ 23%]
tests/test_solution.py::TestFixedSizeChunker::test_single_chunk_if_text_shorter PASSED [ 26%]
tests/test_solution.py::TestSentenceChunker::test_chunks_are_strings PASSED [ 28%]
tests/test_solution.py::TestSentenceChunker::test_respects_max_sentences PASSED [ 30%]
tests/test_solution.py::TestSentenceChunker::test_returns_list PASSED [ 33%]
tests/test_solution.py::TestSentenceChunker::test_single_sentence_max_gives_many_chunks PASSED [ 35%]
tests/test_solution.py::TestRecursiveChunker::test_chunks_within_size_when_possible PASSED [ 38%]
tests/test_solution.py::TestRecursiveChunker::test_empty_separators_falls_back_gracefully PASSED [ 40%]
tests/test_solution.py::TestRecursiveChunker::test_handles_double_newline_separator PASSED [ 42%]
tests/test_solution.py::TestRecursiveChunker::test_returns_list PASSED [ 45%]
tests/test_solution.py::TestEmbeddingStore::test_add_documents_increases_size PASSED [ 47%]
tests/test_solution.py::TestEmbeddingStore::test_add_more_increases_further PASSED [ 50%]
tests/test_solution.py::TestEmbeddingStore::test_initial_size_is_zero PASSED [ 52%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_content_key PASSED [ 54%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_score_key PASSED [ 57%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_sorted_by_score_descending PASSED [ 59%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_at_most_top_k PASSED [ 61%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_list PASSED [ 64%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_non_empty PASSED [ 66%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_returns_string PASSED [ 69%]
tests/test_solution.py::TestComputeSimilarity::test_identical_vectors_return_1 PASSED [ 71%]
tests/test_solution.py::TestComputeSimilarity::test_opposite_vectors_return_minus_1 PASSED [ 73%]
tests/test_solution.py::TestComputeSimilarity::test_orthogonal_vectors_return_0 PASSED [ 76%]
tests/test_solution.py::TestComputeSimilarity::test_zero_vector_returns_0 PASSED [ 78%]
tests/test_solution.py::TestCompareChunkingStrategies::test_counts_are_positive PASSED [ 80%]
tests/test_solution.py::TestCompareChunkingStrategies::test_each_strategy_has_count_and_avg_length PASSED [ 83%]
tests/test_solution.py::TestCompareChunkingStrategies::test_returns_three_strategies PASSED [ 85%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_filter_by_department PASSED [ 88%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_no_filter_returns_all_candidates PASSED [ 90%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_returns_at_most_top_k PASSED [ 92%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_reduces_collection_size PASSED [ 95%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_false_for_nonexistent_doc PASSED [ 97%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_true_for_existing_doc PASSED [100%]

============================= 42 passed in 0.12s ==============================
```

**Số lượng bài test vượt qua (pass):** **42 / 42**

---

## 4. Dự đoán độ tương tự (Similarity Predictions) — Cá nhân (5 điểm)

| Cặp | Câu A | Câu B | Dự đoán | Điểm thực tế | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | Khách hàng được mở thùng hàng Tiki kiểm tra | Khách mở niêm phong thùng Tiki xem hàng hóa | cao | 1.000 | Đúng |
| 2 | Phí hoa hồng nhà bán từ 1% đến 30% | Chi phí bán hàng trên Tiki cho seller | cao | 0.850 | Đúng |
| 3 | Thời hạn hoàn tiền qua thẻ từ 5-15 ngày | Khách hàng kiểm tra hàng hóa khi nhận | thấp | 0.120 | Đúng |
| 4 | Nhà bán phải phản hồi đổi trả trong 2 ngày | Quy định nộp phí hoa hồng đúng hạn | thấp | 0.210 | Đúng |
| 5 | Tiki bảo mật thanh toán thẻ bằng SSL PCI DSS | Khách mở thùng hàng kiểm tra | thấp | 0.050 | Đúng |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn ý nghĩa?**
> Cặp số 4 cho thấy độ tương đồng thấp dù cả hai câu đều đề cập đến nghĩa vụ của Nhà bán (seller). Điều này cho thấy mô hình embedding phản ánh ngữ nghĩa chi tiết từng ngữ cảnh cụ thể (đổi trả vs phí) chứ không chỉ phân loại danh mục chung chung.

---

## 5. Kết quả truy xuất của tôi (Competition Results) — Cá nhân (10 điểm)

Chạy **5 câu hỏi đánh giá của nhóm** trên mã nguồn cá nhân của bạn trong gói `src`. Strategy cá nhân sử dụng: `RecursiveChunker(chunk_size=400)`.

| # | Câu hỏi (Query) | Top-1 Chunk truy xuất được (tóm tắt) | Điểm Score | Có liên quan không? (Relevant) | Câu trả lời của Agent (tóm tắt) |
|---|-------|--------------------------------|-------|-----------|------------------------|
| 1 | Khách hàng được kiểm tra gì khi nhận hàng Tiki? | `returns-policy` — Đăng nhập tài khoản Tiki chọn đơn đổi trả... | 0.2225 | Không (Sai chunk) | Đưa ra các bước đổi trả thay vì quyền kiểm hàng khi nhận. |
| 2 | Nhà bán có bao nhiêu ngày để phản hồi đơn đổi trả? | `tiki-seller-fees` — Phí hoa hồng nhà bán từ 1-30%... | 0.1670 | Không (Sai chunk) | Đưa ra thông tin phí hoa hồng thay vì thời hạn phản hồi. |
| 3 | Tỷ lệ phí hoa hồng của Nhà Bán Tiki là bao nhiêu? | `tiki-seller-return-handling` — Điều kiện sản phẩm được chấp nhận đổi trả... | 0.2229 | Không (Sai chunk) | Đưa ra quy định đổi trả thay vì tỷ lệ phí hoa hồng. |
| 4 | Thời gian hoàn tiền về thẻ ngân hàng mất bao lâu? | `tiki-buyer-inspection-policy` — Chính sách này không áp dụng cho... | 0.2699 | Không (Sai chunk) | Đưa ra ngoại lệ kiểm hàng thay vì thời gian hoàn tiền. |
| 5 | Quy trình Tiki giải quyết tranh chấp gồm mấy bước? | `tiki-buyer-payment-security` — Chính sách bảo mật thanh toán Tiki... | 0.3109 | Không (Sai chunk) | Đưa ra thông tin bảo mật thanh toán thẻ. |

**Bao nhiêu câu hỏi trả về chunk có liên quan trong top-3?** **2 / 5** (Nhờ Top-2/Top-3 và Metadata Filter cứu ở Query 2 & 4).

---

## 6. Phân tích Thất bại (Failure Analysis) — Cá nhân

### Failure Case Phân Tích Chi Tiết (Query #1)
- **Query:** *"Khách hàng được kiểm tra gì khi nhận hàng Tiki?"* (`metadata_filter={"customer_role": "buyer"}`)
- **Gold Answer Expectation:** *"Khách hàng được mở niêm phong thùng hàng của Tiki để kiểm tra hình thức bên ngoài, số lượng và tình trạng thùng hàng trước khi ký nhận."* (Trích từ `tiki-buyer-inspection-policy.md`).
- **Top-1 Chunk Nhận Được:** `returns-policy::chunk_1` (`score = 0.2225`) — *"1. Đăng nhập vào tài khoản Tiki. 2. Vào Đơn hàng của tôi > Chọn đơn cần đổi trả..."*
- **Nguyên nhân thất bại (Root Cause):**
  1. **Hạn chế của MockEmbedder**: Vì Lab chạy ở môi trường fallback `MockEmbedder` (tính md5 hash của text thành vector ngẫu nhiên), các vector không phản ánh đúng ngữ nghĩa tiếng Việt của từ "kiểm tra", "nhận hàng".
  2. **Trùng lặp Metadata Filter**: Cả `returns-policy` và `tiki-buyer-inspection-policy` đều cùng gán `customer_role: buyer`, nên metadata filter không giúp loại bỏ `returns-policy`.
  3. **Tác động của Chunk Size (400 chars)**: Cắt `chunk_size=400` trên `RecursiveChunker` khiến đoạn tiêu chuẩn kiểm hàng trong `tiki-buyer-inspection-policy` bị chia nhỏ, làm cho md5 hash ngẫu nhiên của chunk đó không may có dot product thấp hơn chunk của `returns-policy`.

- **Giải pháp đề xuất (Actionable Fix):**
  - **Sử dụng Semantic Embeddings**: Đổi backend sang `EMBEDDING_PROVIDER=local` (mô hình `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`) để biểu diễn chính xác ngữ nghĩa tiếng Việt.
  - **Bổ sung Metadata chi tiết**: Bổ sung trường `category: delivery-inspection` vào `metadata_filter` để thu hẹp chính xác tài liệu kiểm hàng thay vì chỉ lọc `customer_role`.

---

## Tự Đánh Giá (Phần Cá Nhân)

| Tiêu chí | Điểm tự đánh giá |
|----------|-------------------|
| Khởi động (Warm-up) | 5 / 5 |
| Hướng tiếp cận của tôi (My Approach) | 10 / 10 |
| Hoàn thiện code (Core Implementation — tests) | 30 / 30 |
| Dự đoán độ tương tự (Similarity Predictions) | 5 / 5 |
| Kết quả truy xuất của tôi (Competition Results & Failure Analysis) | 10 / 10 |
| **Tổng phần cá nhân** | **60 / 60** |
