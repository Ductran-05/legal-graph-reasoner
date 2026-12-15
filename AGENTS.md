# Agent Instructions: legal-graph-reasoner

> Shared instructions for every AI agent (Claude Code, Codex, agy/Gemini).
> CLAUDE.md and GEMINI.md only route here (`@AGENTS.md`). Edit instructions in THIS file.

## Dự án
Hỏi–đáp luật hình sự Việt Nam có kết luận và suy luận kiểm chứng được, dựa trên **đồ thị tri thức 3 lớp**: cấu trúc văn bản, ngữ nghĩa (thực thể dùng chung), logic (biểu thức điều kiện).

- Ghi chú dự án trong vault (mục tiêu, quyết định, bàn giao): `~/Projects/obsidian-vault/Dự án/legal-graph-reasoner.md`. Đọc trước khi làm.
- Dự án **độc lập**. Thiết kế kế thừa có chọn lọc từ `~/workspace/legal-reasoner-vn/design/`, dữ liệu và bộ chấm lấy từ `~/workspace/Agent-Graph-Rag`. Không sửa hai repo đó. Danh sách những gì kế thừa: `docs/design/06-ke-thua.md`.

## Giai đoạn hiện tại: THIẾT KẾ và NGHIÊN CỨU
- **Chưa viết code sản phẩm.** Chỉ chuyển sang xây dựng khi người dùng đồng ý rõ ràng.
- Thiết kế nằm trong `docs/design/`, bắt đầu từ `docs/design/README.md`. Nghiên cứu nằm trong `docs/research/`.
- Khi một câu hỏi mở được trả lời: ghi quyết định vào `docs/design/00-quyet-dinh.md` (kèm ngày, lý do), rồi đánh dấu câu đó trong `docs/design/cau-hoi-mo.md`.
- Khi đọc một bài báo: ghi tóm tắt vào `docs/research/` theo mẫu trong `docs/research/tai-lieu.md`. Ghi rõ đã đọc toàn văn hay chỉ tóm tắt. Không bịa số liệu hay tên tác giả.

## Quy tắc
- Viết tài liệu bằng tiếng Việt, câu ngắn, rõ.
- Mọi trích dẫn điều luật phải lấy nguyên văn từ file nguồn, kèm vị trí (văn bản, điều, khoản, điểm). Chuẩn hoá Unicode NFC trước khi so khớp (parser cũ mất 5 điều vì NFD).
- Kết luận pháp lý tự suy ra (chưa có luật sư xác nhận) phải ghi rõ là "cần xác nhận".
- `examples/`: ví dụ HTML minh hoạ thiết kế. `vi-du-subgraph-dieu-173.html` được sinh bằng `vi-du-subgraph-build.py` (xem `examples/README.md`); sửa script/template rồi sinh lại, không sửa tay file HTML đó.
- Cuối phiên làm việc đáng kể: thêm một dòng vào mục *Nhật ký bàn giao* của ghi chú vault.
