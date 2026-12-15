# Tài liệu nghiên cứu

Tìm nhanh ngày 2026-12-15. **Mới đọc phần tóm tắt và kết quả tìm kiếm, chưa đọc toàn văn bài nào.** Khi đọc kỹ một bài, tạo file `docs/research/<tên-ngắn>.md` theo mẫu cuối trang và đổi cột "Đã đọc".

## Ưu tiên cao (sát với thiết kế)

| Bài / chuẩn | Liên quan lớp | Vì sao đọc | Đã đọc |
|---|---|---|---|
| Hu và cộng sự, *Few-Shot Charge Prediction with Discriminative Legal Attributes*, COLING 2018. [ACL](https://aclanthology.org/C18-1041/) · [code](https://www.github.com/thunlp/attribute_charge) | 2 | Thuộc tính pháp lý làm lớp trung gian giữa sự kiện và tội danh, để phân biệt tội dễ nhầm (trộm cắp / cướp). Tóm tắt báo cáo tốt hơn mô hình so sánh hơn 50% ở tội ít dữ liệu | tóm tắt |
| *Do Charge Prediction Models Learn Legal Theory?* [arXiv 2210.17108](https://arxiv.org/pdf/2210.17108) | 2 | Phản biện bài trên: 10 thuộc tính cho hơn 200 tội là quá thô; mô hình ít nhạy với yếu tố then chốt. Bài học cho N2 | tóm tắt |
| Bài dựng đồ thị tri thức cho **Bộ luật Hình sự** VN để hỏi đáp, Tạp chí KH&CN ĐH Đà Nẵng. [PDF](https://jst-ud.vn/jst-ud/article/download/10109/6777/29887) | 1 | Công trình gần nhất cho BLHS; **chưa xác minh tác giả, năm** | chưa |
| *L4M: Towards Trustworthy Legal AI through LLM Agents and Formal Reasoning*. [arXiv 2511.21033](https://arxiv.org/html/2511.21033v1) | 3 + luồng | LLM trích quy tắc và sự kiện, bộ giải SMT kiểm tra, LLM viết lại. Gần với luồng B1–B6 | tóm tắt |
| *Language Models and Logic Programs for Trustworthy Tax Reasoning* (AAAI-26). [arXiv 2508.21051](https://arxiv.org/html/2508.21051v3) · [code](https://github.com/wjurayj/legal_logic_programs) | 3 + luồng | LLM dịch luật và sự kiện sang Prolog, bộ giải chạy; đo trên SARA | tóm tắt |
| Merigoux, Chataing, Protzenko, *Catala: A Programming Language for the Law*, ICFP 2021. [arXiv 2103.03198](https://arxiv.org/abs/2103.03198v2) | 3 | Default logic cho ngoại lệ; tìm ra lỗi trong chương trình tính trợ cấp chính thức của Pháp. Cho N5 | tóm tắt |
| OASIS **LegalRuleML** Core v1.0 (2021). [Spec](https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.html) · [Enabling Reasoning with LegalRuleML](https://arxiv.org/pdf/1711.06128) | 3 | Chuẩn cho defeasible rule, quy tắc loại trừ, thời gian. Cho N4, N5, N8 | tóm tắt |

## Ưu tiên vừa

| Bài / chuẩn | Liên quan | Ghi chú |
|---|---|---|
| *SOLAR*. [arXiv 2509.00710](https://www.arxiv.org/pdf/2509.00710) | luồng | Đa tác tử: ontology quy tắc, ánh xạ sự kiện, suy luận ký hiệu |
| Vuong và cộng sự, *Constructing a Knowledge Graph for Vietnamese Legal Cases with Heterogeneous Graphs* (2023). [arXiv 2309.09069](https://arxiv.org/abs/2309.09069v1) | 1, 2 | Đồ thị từ bản án VN |
| *SBV-LawGraph* (ACIIDS 2026). [PDF](https://lexuanbach.github.io/publication/ACIIDS2026a.pdf) | truy xuất | RAG kết hợp ngữ nghĩa và đồ thị cho luật VN |
| *Legal-Onto Graph* (VKU). [PDF](https://elib.vku.udn.vn/bitstream/123456789/4028/1/P13.134-147.pdf) | 2 | Ontology + đồ thị, thử trên Luật Đất đai 2013 |
| *VLQA* dataset. [arXiv 2507.19995](https://arxiv.org/abs/2507.19995v1) | đánh giá | Bộ hỏi đáp luật VN có chuyên gia gán nhãn; có thể bổ sung bộ câu hỏi |
| Akoma Ntoso (OASIS LegalDocML) | 1 | Chuẩn đánh dấu cấu trúc văn bản luật (chưa tra link) |
| LegalGraphRAG (bài mà Agent-Graph-Rag tái hiện) | 1 | Xem README của Agent-Graph-Rag |

## Câu hỏi nghiên cứu cần trả lời khi đọc
1. Lớp 2: các bài chọn bao nhiêu loại thuộc tính/thực thể, chọn thế nào, ai gán nhãn? (N1, N2)
2. Lớp 3: bộ giải nào, xử lý ngoại lệ và "chưa rõ" thế nào? (N4, N5)
3. LLM điền sự kiện vào khuôn đóng đúng tới đâu? (N9)
4. Có bài nào cho luật hình sự VN đi tới phần suy luận chạy được không? (đến 2026-12-15: chưa thấy)

## Mẫu ghi chú khi đọc một bài
```markdown
# <Tên bài> (<năm>)
- Link:
- Đã đọc: toàn văn / tóm tắt
- Bài toán và dữ liệu:
- Cách làm (liên quan lớp nào):
- Kết quả chính (số liệu, kèm trang/bảng):
- Hạn chế:
- Dùng được gì cho dự án này (câu hỏi mở nào):
```
