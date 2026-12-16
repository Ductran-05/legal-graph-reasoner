# Khảo sát Ontology v1 trên 10 văn bản trong assets

Ngày 16/12/2026. Giữ nguyên [D4](10-ontology-v1.md). Ưu tiên kiểm thử **thành viên danh mục có phạm vi** trước khi tự động gộp từ điển. Cùng một nhãn có thể xuất hiện ở nhiều danh mục. Một điều kiện có thể chỉ thuộc về một lần xuất hiện.

## Phạm vi và cách đọc

Quét phần điều khoản chính của 10 DOCX trong assets/drive-download-20261215T151859Z-1-001. Không đếm lại 10 bản DOC. [Chỉ mục CSV](11-chi-muc.csv) lưu một dòng cho mỗi đơn vị, kèm vị trí, đầu dòng và các nhãn gợi ý. [Mẫu đối chiếu](#mau) gồm hai đoạn mỗi tệp, chọn chủ đích để thử các kiểu biểu diễn. Chưa xác minh hiệu lực, chưa kết luận pháp lý. Các diễn giải pháp lý cần xác nhận.

| Tệp | Văn bản | Điều | Khoản | Điểm | Điều chưa khớp |
|---|---|---:|---:|---:|---:|
| 1 | BLHS · 135/VBHN-VPQH | 410 | 1323 | 2825 | 3 |
| 2 | BLTTHS · 172/2026/VBHN-LQ-VPQH | 493 | 1292 | 961 | 11 |
| 3 | BLDS · 91/2015/QH13 | 689 | 1418 | 312 | 39 |
| 4 | XLVPHC · 171/2026/VBHN-LQ-VPQH | 148 | 398 | 261 | 24 |
| 5 | NĐ 250/2025/NĐ-CP | 32 | 97 | 128 | 1 |
| 6 | NĐ 282/2025/NĐ-CP | 71 | 331 | 810 | 1 |
| 7 | NQ 04/2025/NQ-HĐTP | 6 | 53 | 38 | 0 |
| 8 | NQ 03/2020/NQ-HĐTP | 12 | 40 | 23 | 0 |
| 9 | NQ 02/2022/NQ-HĐTP | 13 | 38 | 31 | 0 |
| 10 | TTLT 01/2017/TTLT-BCA-BQP-BTC-BNN&PTNT-VKSNDTC | 18 | 43 | 8 | 0 |
| – | Tổng | 1892 | 5033 | 5397 | 79 |

Tách bằng textutil, chuẩn hóa NFC, đánh số dòng từ 1 theo LF. Bỏ phần trước Điều 1 và sau phần điều khoản chính, gồm chữ ký, ghi chú cuối và phụ lục biểu mẫu. Nhận cả Ðiều 317 ở tệp 1 và Điêu 12, 15, 17 ở tệp 5. Giữ tiêu đề có ghi bãi bỏ để truy vết. Tệp 1 nhảy 89 → 108, tệp 2 nhảy 412 → 431 tại các tiêu đề chương ghi bãi bỏ. Không bù số thiếu. Các số đo là số mốc văn bản, không phải số quy định đang áp dụng.

Nhận khoản dạng 1., 1a. và điểm dạng a), đ) ở đầu dòng. Gộp dòng tiếp diễn vào mục gần nhất. Đoạn bình luận hoặc ví dụ sau danh sách có thể bị gán vào điểm cuối. Vì vậy cần đối chiếu phần dẫn trước khi dùng làm nhãn chuẩn.

## Dấu hiệu ngôn ngữ theo cấp

Mỗi nhãn tính một lần trên mỗi đơn vị chứa mẫu, kể cả nội dung con. Các nhãn có thể chồng nhau. Không cộng các hàng để tính độ bao phủ. Ví dụ, từ “khi” có thể chỉ thời gian. Một điểm liệt kê có thể chỉ được nhận ra khi đọc phần dẫn. Bảng này dùng để chọn mẫu kiểm tra, không đo độ chính xác của ontology.

| Dấu hiệu | Điều | Khoản | Điểm |
|---|---:|---:|---:|
| Liệt kê | 715 | 1168 | 153 |
| Định nghĩa | 197 | 252 | 92 |
| Phân loại | 12 | 15 | 1 |
| Quyền | 428 | 491 | 38 |
| Nghĩa vụ | 331 | 397 | 58 |
| Thẩm quyền | 550 | 789 | 368 |
| Thủ tục | 374 | 522 | 170 |
| Thời hạn | 486 | 693 | 205 |
| Chế tài | 568 | 1648 | 447 |
| Điều kiện | 1507 | 2750 | 772 |
| Ngoại lệ | 382 | 433 | 90 |
| Nguyên tắc | 40 | 25 | 8 |
| Ví dụ | 14 | 58 | 21 |
| Phạm vi | 32 | 20 | 1 |
| Hành vi | 773 | 1202 | 542 |
| Dẫn chiếu | 633 | 977 | 513 |
| Chưa khớp | 79 | 724 | 3360 |

## Ma trận theo văn bản

Số điều có dấu hiệu, theo số tệp ở bảng đầu. Mẫu nhận diện ở cuối tài liệu.

| Nhãn | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Liệt kê | 306 | 99 | 164 | 55 | 20 | 41 | 5 | 10 | 9 | 6 |
| Định nghĩa | 16 | 43 | 106 | 7 | 7 | 3 | 4 | 4 | 6 | 1 |
| Phân loại | 2 | 0 | 4 | 0 | 4 | 0 | 0 | 0 | 0 | 2 |
| Quyền | 1 | 149 | 237 | 16 | 6 | 13 | 0 | 1 | 3 | 2 |
| Nghĩa vụ | 39 | 71 | 164 | 27 | 13 | 2 | 1 | 0 | 7 | 7 |
| Thẩm quyền | 112 | 242 | 52 | 60 | 26 | 35 | 4 | 5 | 1 | 13 |
| Thủ tục | 10 | 221 | 34 | 50 | 20 | 17 | 2 | 1 | 4 | 15 |
| Thời hạn | 66 | 153 | 162 | 60 | 7 | 19 | 3 | 4 | 2 | 10 |
| Chế tài | 366 | 55 | 1 | 66 | 0 | 70 | 4 | 5 | 0 | 1 |
| Điều kiện | 355 | 398 | 541 | 95 | 27 | 49 | 5 | 11 | 11 | 15 |
| Ngoại lệ | 39 | 48 | 226 | 32 | 2 | 23 | 2 | 4 | 4 | 2 |
| Nguyên tắc | 1 | 6 | 15 | 6 | 8 | 1 | 0 | 1 | 1 | 1 |
| Ví dụ | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 6 | 6 | 0 |
| Phạm vi | 3 | 3 | 4 | 5 | 4 | 4 | 2 | 2 | 2 | 3 |
| Hành vi | 363 | 150 | 100 | 57 | 19 | 64 | 4 | 9 | 4 | 3 |
| Dẫn chiếu | 149 | 150 | 155 | 68 | 18 | 60 | 5 | 8 | 12 | 8 |

<a id="mau"></a>

## Mẫu đối chiếu

Mỗi trích đoạn bên dưới là một dòng nguồn, có thể chỉ là phần đầu của khoản. Tên văn bản ở tiêu đề áp dụng cho cả hai đoạn.

### 1. BLHS · 135/VBHN-VPQH

Có thể tìm các điểm nhắc đến phạt tiền qua MENTIONS. Muốn biết vai trò chính hay bổ sung, cần nhận diện danh mục của khoản, quan hệ thành viên và điều kiện gắn riêng với thành viên thứ hai. HAS_SANCTION dùng một mình không tách hai vai trò.

Điều 32 khoản 1 điểm b · dòng 166

> b) Phạt tiền;

Điều 32 khoản 2 điểm e · dòng 178

> e) Phạt tiền, khi không áp dụng là hình phạt chính;

### 2. BLTTHS · 172/2026/VBHN-LQ-VPQH

DEFINED_IN dẫn về từng điểm. Cần phân biệt định nghĩa theo đặc trưng ở c với danh sách nguồn tin ở d. Giữ phạm vi Bộ luật từ phần dẫn. Không biến mọi cá nhân thành người tham gia tố tụng.

Điều 4 khoản 1 điểm c · dòng 37

> c) Người tham gia tố tụng là cá nhân, cơ quan, tổ chức tham gia hoạt động tố tụng theo quy định của Bộ luật này.

Điều 4 khoản 1 điểm d · dòng 38

> d) Nguồn tin về tội phạm gồm tố giác, tin báo về tội phạm, kiến nghị khởi tố của cơ quan, tổ chức, cá nhân, lời khai của người phạm tội tự thú và thông tin về tội phạm do cơ quan có thẩm quyền tiến hành tố tụng trực tiếp phát hiện.

### 3. BLDS · 91/2015/QH13

Ở Điều 105, cần nối khái niệm với các loại tài sản. Ở Điều 158, ba quyền hợp thành nội dung của quyền sở hữu. Dùng IS_A cho tất cả sẽ lẫn thành phần với phân lớp. Kiểm tra bằng câu hỏi quyền sử dụng là thành phần của quyền nào.

Điều 105 khoản 1 · dòng 534

> 1. Tài sản là vật, tiền, giấy tờ có giá và quyền tài sản.

Điều 158 · dòng 812

> Quyền sở hữu bao gồm quyền chiếm hữu, quyền sử dụng và quyền định đoạt tài sản của chủ sở hữu theo quy định của luật.

### 4. XLVPHC · 171/2026/VBHN-LQ-VPQH

HAS_ACTOR và HAS_ACTION giữ được người thực hiện và hành vi. Tách điều kiện phủ định sang logic. Mẫu thứ hai cần phân biệt người có thẩm quyền, người bị áp dụng và biện pháp. Không suy ra thẩm quyền chỉ từ HAS_ACTOR.

Điều 2 khoản 1 · dòng 28

> 1. Vi phạm hành chính là hành vi có lỗi do cá nhân, tổ chức thực hiện, vi phạm quy định của pháp luật về quản lý nhà nước mà không phải là tội phạm và theo quy định của pháp luật phải bị xử phạt vi phạm hành chính.

Điều 2 khoản 2 · dòng 29

> 2. Xử phạt vi phạm hành chính là việc người có thẩm quyền xử phạt áp dụng hình thức xử phạt, biện pháp khắc phục hậu quả đối với cá nhân, tổ chức thực hiện hành vi vi phạm hành chính theo quy định của pháp luật về xử phạt vi phạm hành chính.

### 5. NĐ 250/2025/NĐ-CP

Điều 13 cần biểu diễn quyền yêu cầu của Hội đồng. Điều 18 cần bên gửi, bên nhận và hồ sơ. Biến sự kiện hiện có giữ được bên gửi nhưng thiếu vai người nhận. Kiểm tra truy vấn ai gửi cho ai và ai được quyền yêu cầu.

Điều 13 khoản 1 điểm a · dòng 108

> a) Yêu cầu cơ quan có thẩm quyền tiến hành tố tụng cung cấp đầy đủ thông tin, tài liệu, hàng mẫu (nếu có) cần thiết cho việc định giá trong quá trình thực hiện định giá tài sản;

Điều 18 khoản 1 · dòng 163

> 1. Cơ quan có thẩm quyền tiến hành tố tụng gửi văn bản yêu cầu định giá tài sản kèm theo các hồ sơ, tài liệu liên quan đến yêu cầu định giá tài sản đến Hội đồng định giá tài sản thường xuyên hoặc cơ quan được yêu cầu thành lập Hội đồng định giá tài sản cùng cấp hoặc cấp dưới để thực hiện định giá lần đầu tài sản. Trường hợp thực hiện định giá lại thì văn bản yêu cầu định giá tài sản kèm theo các hồ sơ, tài liệu liên quan đến yêu cầu định giá tài sản được gửi đến cơ quan được yêu cầu thành lập Hội đồng định giá tài sản theo quy định tại Điều 26 và Điều 27 Nghị định này.

### 6. NĐ 282/2025/NĐ-CP

Giữ riêng danh mục xử phạt chính và bổ sung. So với mẫu 01, cùng chữ phạt tiền chỉ cho phép đưa vào danh sách ứng viên. Đối chiếu định nghĩa và phạm vi trước khi gộp ID. Nếu dùng chung concept rộng, vẫn giữ riêng hai tư cách thành viên có nguồn.

Điều 3 khoản 1 điểm b · dòng 38

> b) Phạt tiền.

Điều 3 khoản 2 điểm a · dòng 40

> a) Tước quyền sử dụng giấy phép, chứng chỉ hành nghề có thời hạn;

### 7. NQ 04/2025/NQ-HĐTP

Phân biệt ngăn chặn trước khi tác hại xảy ra với giảm bớt khi tác hại đang xảy ra. EVENT, BEFORE và HAS_STATE giữ được một phần. Phần dẫn nối tới BLHS qua lớp 1. Đoạn ví dụ sau hai điểm phải có nhãn minh họa, tránh đưa tên người trong ví dụ vào điều kiện chung.

Điều 2 khoản 1 điểm a · dòng 16

> a) “Ngăn chặn tác hại của tội phạm” là khi tội phạm đã được thực hiện và người phạm tội tự mình hoặc có sự tác động khách quan nên đã bằng những khả năng có thể để ngăn chặn không cho tác hại của tội phạm xảy ra;

Điều 2 khoản 1 điểm b · dòng 17

> b) “Làm giảm bớt tác hại của tội phạm” là khi tội phạm đã được thực hiện, tác hại của tội phạm đang xảy ra và người phạm tội tự mình hoặc có sự tác động khách quan nên đã bằng những khả năng có thể để không cho tác hại của tội phạm tiếp tục xảy ra hoặc xảy ra lớn hơn.

### 8. NQ 03/2020/NQ-HĐTP

Phạm vi giải thích phụ thuộc điều được dẫn. Điểm cần kiểm tra là khi truy vấn một điều ngoài phạm vi, không tự mở rộng định nghĩa. Giữ tham chiếu cục bộ tới khoản 2 trong điều kiện loại trừ ở khoản 3.

Điều 2 khoản 1 · dòng 16

> 1. “Cơ quan, tổ chức” quy định tại khoản 1 Điều 352 của Bộ luật Hình sự bao gồm cơ quan, tổ chức, đơn vị nhà nước và doanh nghiệp, tổ chức ngoài nhà nước.

Điều 2 khoản 3 · dòng 18

> 3. “Doanh nghiệp, tổ chức ngoài nhà nước” quy định tại các điều 353, 354, 364 và 365 của Bộ luật Hình sự là doanh nghiệp, tổ chức không thuộc trường hợp hướng dẫn tại khoản 2 Điều này.

### 9. NQ 02/2022/NQ-HĐTP

Điểm a mô tả hành vi, điểm c nêu quan hệ nhân quả. CAUSES phù hợp cho cạnh từ hành vi tới thiệt hại. Giữ yêu cầu kết hợp ở phần dẫn trong lớp 3 và lấy cả điểm b khi dựng đầy đủ. Không thay CAUSES bằng BEFORE.

Điều 2 khoản 1 điểm a · dòng 17

> a) Có hành vi xâm phạm tính mạng, sức khỏe, danh dự, nhân phẩm, uy tín, tài sản, quyền, lợi ích hợp pháp khác của người khác;

Điều 2 khoản 1 điểm c · dòng 21

> c) Có mối quan hệ nhân quả giữa thiệt hại xảy ra và hành vi xâm phạm. Thiệt hại xảy ra phải là kết quả tất yếu của hành vi xâm phạm và ngược lại hành vi xâm phạm là nguyên nhân gây ra thiệt hại.

### 10. TTLT 01/2017/TTLT-BCA-BQP-BTC-BNN&PTNT-VKSNDTC

Tách trách nhiệm tiếp nhận khỏi thẩm quyền giải quyết. HAS_OBLIGATION giữ được trách nhiệm nhưng cần nối tới nội dung. Khoản 2 dẫn lại danh sách khoản 1 kèm ngoại lệ, nên kiểm tra rằng loại trừ ở nhánh giải quyết không xóa vai tiếp nhận.

Điều 5 khoản 1 điểm a · dòng 29

> a) Cơ quan điều tra;

Điều 5 khoản 2 điểm a · dòng 34

> a) Các cơ quan quy định tại điểm a, điểm b khoản 1 Điều này, trừ Đội An ninh ở Công an huyện, quận, thị xã, thành phố thuộc tỉnh, thành phố thuộc thành phố trực thuộc Trung ương (sau đây viết gọn là Đội An ninh Công an cấp huyện) có thẩm quyền giải quyết tố giác, tin báo về tội phạm theo thẩm quyền điều tra của mình.

## Khoảng trống và cách thử trước khi đổi schema

| Ưu tiên | Đề xuất thử, chưa thêm vào v1 | Phép thử phân biệt |
|---|---|---|
| 1 | MEMBER_OF từ concept đến danh mục có ID, giữ nguồn, vai trò và tham chiếu rule trên từng mệnh đề. INCLUDES là truy vấn chiều ngược. | Mẫu 1 và 6. Từ khóa giống nhau phải trả đúng danh mục theo văn bản. Điều kiện của một mục không lan sang mục khác. |
| 2 | PART_OF từ thành phần tới khái niệm tổng thể. Dùng DEFINED_IN kèm phạm vi văn bản và đơn vị được hướng dẫn. | Mẫu 2, 3, 8. Không suy ra mọi thành phần là một loại của tổng thể. |
| 3 | Phân biệt quyền, trách nhiệm và thẩm quyền. Thử HAS_RIGHT và HAS_AUTHORITY từ chủ thể tới mẫu hành vi, HAS_RECIPIENT từ sự kiện tới bên nhận. | Mẫu 4, 5, 10. Từ bên nhận không suy ra người có quyền quyết định. |
| 4 | Dùng vai trò đoạn ở lớp 1 cho ví dụ và phần dẫn. Kiểm tra CAUSES và quy tắc kết hợp sẵn có trước khi thêm cạnh. | Mẫu 7, 9. Ví dụ không tạo điều kiện bắt buộc. Quan hệ thời gian không đủ để suy nhân quả. |

**Hệ quả với từ điển.** Lưu riêng cách viết, nghĩa ứng viên, nguồn định nghĩa và các lần xuất hiện. Cho phép cùng cách viết trỏ tới nhiều ứng viên. Nếu chỉ trùng tên và chưa rõ phạm vi, trả AMBIGUOUS. Vẫn có thể khởi tạo từ điển hạt giống trong khi thử các đề xuất trên.

## Mẫu dò

Biểu thức Python re.I trên nội dung nối bằng dấu cách. Chỉ dùng làm dấu hiệu sơ bộ.

```text
Liệt kê  bao gồm|\bgồm\b|sau đây|một trong các|như sau
Định nghĩa  giải thích từ ngữ|được hiểu| là (?:việc|hành vi|người|cá nhân|tổ chức|những|trường hợp|vật|sự |khi |cơ quan)|” là 
Phân loại  phân loại|phân thành|chia thành
Quyền  có quyền|được quyền|quyền và nghĩa vụ
Nghĩa vụ  có trách nhiệm|có nghĩa vụ|phải thực hiện|có bổn phận|phải bồi thường
Thẩm quyền  thẩm quyền|quyền hạn
Thủ tục  thủ tục|trình tự|hồ sơ|tiếp nhận|biên bản
Thời hạn  thời hạn|thời hiệu|kể từ|trong vòng|chậm nhất
Chế tài  phạt tiền|phạt tù|xử phạt|hình phạt|phạt cảnh cáo|phạt cải tạo
Điều kiện  \bnếu\b|trường hợp|điều kiện|\bkhi\b
Ngoại lệ  trừ |ngoại trừ|không áp dụng|loại trừ
Nguyên tắc  nguyên tắc
Ví dụ  ví dụ
Phạm vi  phạm vi điều chỉnh|đối tượng áp dụng|hiệu lực thi hành|điều khoản chuyển tiếp
Hành vi  hành vi|người nào|thực hiện tội phạm
Dẫn chiếu  (?<!^)\bđiều\s+\d+|\bkhoản\s+\d+|\bđiểm\s+[a-zđ]\b
```
