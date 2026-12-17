# exp14 · LLM tự dựng lớp 2 từ văn bản, đo bằng truy xuất

17/12/2026 · Claude Code chạy lại từ đầu sau khi phiên Codex dừng giữa chừng. Bản Codex (17 phản hồi trích xuất, chưa dựng đồ thị, chưa chấm) đã bị xoá theo yêu cầu chủ dự án.

**Câu hỏi:** khi LLM chỉ được xem ontology, 24 seed và văn bản (không xem 42 concept, 38 quan hệ dựng tay của exp12, không xem câu hỏi), lớp 2 tự dựng giữ được bao nhiêu lợi ích truy xuất của bản tay?

Thử nghiệm nội bộ. Concept, gợi ý và liên kết đều là đề xuất cần duyệt. Không nhập registry. Không dùng để kết luận pháp lý.

## Kết luận

- Lớp 2 tự dựng tăng Recall@5 nhóm chính từ 49,3% (B) lên **57,6%**. Mức tăng +8,3 điểm, khoảng tin cậy 95% [0; 18,8]. Bằng khoảng một nửa mức tăng của bản tay (66,0%). Thấp hơn exp13 (61,8%), vốn dùng sẵn danh sách concept tay.
- Gần như toàn bộ lợi ích đến từ **concept và cách nói đời thường** (C). Liên kết giữa concept do LLM đề xuất (D) không thêm gì ở nhóm chính và làm giảm một câu tự thiết kế. Gộp concept bằng embedding và LLM không đổi điểm truy xuất.
- Chỗ hụt chính là **cầu nối từ ngữ**, không phải cấu trúc đồ thị. LLM lấy cả tên tội ("trộm cắp tài sản") làm cụm, sinh cách nói đời thường yếu hoặc vô nghĩa ("tội phạm chung tay", "chiếm đoạt bày bản"). Bộ lọc trùng gợi ý loại cả gợi ý tốt ("có tiền án", "từng bị kết án").
- Điều 51 (tình tiết giảm nhẹ) hỏng cả hai lượt vì JSON sai cú pháp. 7/17 concept tay không phủ được nằm ở điều này.

## Kết quả truy xuất (Recall@5, trung bình theo câu)

| Lớp 2 | 24 câu sở hữu (B / C / D) | 22 câu phần chung | 10 câu tự thiết kế |
|---|---|---|---|
| exp12 dựng tay | 49,3 / 63,9 / 66,0 | 77,7 / 82,2 / 82,2 | 36,7 / 95,0 / 95,0 |
| exp13 liên kết tự động trên concept tay | 49,3 / 61,8 / 61,8 | 77,7 / 82,2 / 82,2 | 36,7 / 65,0 / 65,0 |
| **exp14 tự dựng (full)** | **49,3 / 57,6 / 57,6** | 77,7 / 82,2 / 82,2 | 36,7 / 50,0 / 45,0 |
| exp14 không gộp concept | 49,3 / 57,6 / 57,6 | 77,7 / 82,2 / 82,2 | 36,7 / 50,0 / 45,0 |
| exp14 bỏ cách nói đời thường | 49,3 / 53,5 / 53,5 | 77,7 / 82,2 / 82,2 | 36,7 / 50,0 / 45,0 |

Khoảng tin cậy 95% (bootstrap 10.000 lần theo câu, nhóm chính): exp14 D − B = +8,3 [0; 18,8]; exp14 D − exp12 tay = −8,3 [−18,8; 0]; exp14 D − exp13 = −4,2 [−10,4; 0]. Với 24 câu, mỗi câu thay đổi kéo điểm 2–4 điểm phần trăm.

So với bản tay, bản tự dựng mất điều chuẩn ở 7111 (168), 6503 (174), 138 (173) và 8 câu tự thiết kế. Chi tiết và concept kích hoạt từng câu ở [changes.json](changes.json), [results.json](results.json).

## Chất lượng đồ thị

| Chỉ số | Giá trị |
|---|---:|
| Đơn vị / điều | 240 / 17 (Điều 51 hỏng) |
| Đề cập hợp lệ / cụm khác nhau | 307 / 145 |
| Cụm bị loại: không có nguyên văn trong dòng / quá dài (>10 từ) | 26 / 8 |
| Concept sau gộp | 139 |
| Concept xuất hiện ở ≥ 2 điều | 54 (39%) |
| Nối với seed | 2 |
| Concept có nhiều loại khác nhau | 13 |
| Cặp gần (cosine ≥ 0,85) LLM xét: SAME / DIFFERENT | 6 / 22 |
| Cặp bị chặn vì lệch phủ định | 3 |
| Cách nói đời thường giữ lại / liên kết | 231 / 40 |
| Concept tay có term trùng nguyên văn trong bản tự dựng | 25/42 |
| Mục cần người duyệt | khoảng 429 |

Concept dùng lại qua nhiều điều tăng rõ so với exp11 (3/50). Chỉ số phủ concept tay chỉ so khớp nguyên văn term, nên tính thiếu: "trộm cắp" (tay) và "trộm cắp tài sản" (tự dựng) bị coi là không khớp.

Các cặp LLM gộp gồm "có tính chất chuyên nghiệp" và "tính chất chuyên nghiệp", "trộm cắp tài sản" và "tội trộm cắp tài sản", "đã bị kết án" và "đã bị kết án về tội này". Cặp cuối là gộp hẹp vào rộng, cần xem lại. Ba cặp bị chặn: "bị kết án" và "đã bị kết án", "tái phạm" và "đã tái phạm", "xử phạt vi phạm hành chính" và "đã bị xử phạt vi phạm hành chính".

## Phương pháp

1. `prepare.py`: 240 đơn vị của 17 điều từ `exp13/review-sources.json` (dòng 1294 đã tách c, d, đ), 24 seed từ exp04. Khoá hash mã, prompt, đầu vào và tệp so sánh của exp12, exp13 trước khi gọi API.
2. `extract.py`: một lượt cho mỗi điều. LLM trả cụm nguyên văn, loại, quan hệ (REQUIRES, HAS_SANCTION, DEFINED_IN, MENTIONS) và 0–3 cách nói đời thường. Nếu lượt đầu không dùng được thì gọi lại đúng một lần.
3. `merge.py`: code loại cụm không có nguyên văn trong dòng và cụm dài hơn 10 từ. Gom theo khoá chuẩn hoá (NFC, chữ thường, kiểu bỏ dấu). Embedding exp03 tìm cặp cosine ≥ 0,85. Code chặn cặp khác dấu hiệu phủ định (không, chưa, đã, được, bị). LLM xét SAME / DIFFERENT / UNSURE, chỉ gộp SAME.
4. `relate.py`: LLM đề xuất tối đa 40 liên kết có hướng giữa các concept tự phát hiện.
5. `graph.py`: xuất lớp 2 cùng định dạng `exp12/layer2.json`. Loại term và gợi ý xuất hiện ở hơn 5% đơn vị BLHS (ngưỡng chọn từ tần suất văn bản, trước khi chấm). Loại gợi ý trùng term hoặc gợi ý của concept khác.
6. `score.py`: chạy nguyên `exp12/retrieve.py`, kiểm tra B và bản tay tái tạo đúng exp12. Không gọi API.

Mô hình gpt-6-luna qua proxy TrollLLM, reasoning_effort minimal, giống exp10–13 để so được. 22 lượt gọi, proxy báo 96.485 total_tokens (cache_creation_input_tokens báo riêng). Không suy ra số tiền.

## Sai lệch giao thức, ghi rõ

- **Lỗi chuẩn hoá ở v1.** Bản khoá đầu đổi vị trí dấu cả trong âm tiết có phụ âm cuối ("đoạn" thành "đọan"). Các term như "chiếm đoạt tài sản" vì vậy không khớp được câu hỏi. Lỗi được phát hiện sau khi đã xem điểm v1 (nhóm chính C 55,6%, D 57,6%). Đã sửa để chỉ đổi khi nguyên âm đứng cuối âm tiết, khoá lại (v2). Phản hồi trích xuất giữ nguyên. Bước xét cặp và liên kết gọi lại vì khoá và ID thay đổi. Kết quả v1 lưu ở `v1-bug/`, phản hồi cũ ở `raw/judge-v1-bug/` và `raw/relate-v1-bug.json`.
- **Điều 51 thất bại.** Cả hai lượt trả JSON sai cú pháp (thiếu dấu nháy, lẫn ký tự lạ). Theo giao thức, không sửa tay và không gọi thêm.
- **Không mù hoàn toàn.** Người viết prompt (Claude) đã đọc kết quả exp12 và exp13. LLM không thấy concept tay, câu hỏi hay đáp án. 56 câu này đã dùng ở exp12, exp13.

## Tái lập

Chạy tại thư mục này. Cần requests, numpy, transformers, openpyxl, mô hình exp03 trong cache cục bộ và `questions.xlsx` của Agent-Graph-Rag. Các script bỏ qua lượt gọi đã có tệp phản hồi.

```sh
python3 merge.py && python3 relate.py && python3 graph.py && python3 score.py
```

Không chạy lại `prepare.py` (đã khoá). `extract.py` chỉ gọi API khi thiếu tệp trong `raw/extract/`.

## Gợi ý cho bước sau

1. Thêm đối chứng **LLM viết lại câu hỏi lúc truy vấn, không dùng lớp 2**. Nếu đạt gần 57–66%, lợi ích truy xuất của lớp 2 chủ yếu là cầu nối từ ngữ, và giá trị riêng của lớp 2 phải tìm ở lớp 3 hoặc ở khâu kiểm chứng.
2. Sửa ba điểm yếu đã thấy rồi kiểm thử trên **cụm điều và câu hỏi mới**:
   - Tách tên tội thành hành vi lõi ("trộm cắp") và tên tội.
   - Sinh cách nói đời thường ở bước riêng, có ví dụ.
   - Thay luật loại gợi ý trùng bằng gán gợi ý cho concept gần nhất.
3. Đảm bảo JSON hợp lệ bằng structured output hoặc gọi lại đến khi hợp lệ. Điều 51 cho thấy chỉ một lần gọi lại là không đủ.
