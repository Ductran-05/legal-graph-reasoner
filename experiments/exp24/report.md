# Exp24 · Kết quả

## deepseek-v4-1-flash

| Tập | Hợp lệ | Lượt đầu | Nhánh đúng (hỏng tính U) | Nhánh đúng trên phiếu hợp lệ | Khẳng định quá | Bỏ ngỏ | Đảo T/F | Số lần xảy ra | theft | take | deceit | value | approx | owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| synthetic | 20/20 | 20/20 | 40/40 | 38/38 | 0 | 0 | 0 | 20/20 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 |
| real | 12/15 | 11/15 | 26/28 | 18/20 | 0 | 2 | 0 | 2/9 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 0/1 |

| Câu | Nhánh 173 (nhãn→máy) | Nhánh 174 (nhãn→máy) | Lượt | Ô sai |
|---|---|---|---|---|
| s01 | T→T | U→U | 1 |  |
| s02 | F→F | F→F | 1 |  |
| s03 | F→F | F→F | 1 |  |
| s04 | U→U | T→T | 1 |  |
| s05 | U→U | F→F | 1 |  |
| s06 | U→U | U→U | 1 |  |
| s07 | U→U | U→U | 1 |  |
| s08 | U→U | U→U | 1 |  |
| s09 | F→F | F→F | 1 |  |
| s10 | T→T | U→U | 1 |  |
| s11 | U→U | U→U | 1 |  |
| s12 | U→U | U→U | 1 |  |
| s13 | T→T | U→U | 1 |  |
| s14 | U→U | T→T | 1 |  |
| s15 | U→U | U→U | 1 |  |
| s16 | T→T | U→U | 1 |  |
| s17 | U→U | U→U | 1 |  |
| s18 | F→F | U→U | 1 |  |
| s19 | U→U | T→T | 1 |  |
| s20 | U→U | U→U | 1 |  |
| q12861 | F→U ✗ | F→U ✗ | 2 |  |
| q12167 | U→U | U→U | 3 FAIL |  |
| q11950 | U→U | U→U | 1 |  |
| q11902 | U→U | U→U | 1 |  |
| q11896 | U→U | U→U | 1 |  |
| q6703 | ?→U | ?→U | 3 FAIL |  |
| q6503 | U→U | U→U | 3 FAIL |  |
| q6213 | F→F | F→F | 1 |  |
| q6393 | U→U | U→U | 1 |  |
| q6396 | F→F | F→F | 1 |  |
| q6390 | F→F | F→F | 1 |  |
| q3697 | U→U | U→U | 1 | owner: T→U |
| q1298 | U→U | U→U | 1 |  |
| q727 | U→U | U→U | 1 |  |
| q138 | T→T | U→U | 1 |  |

## gpt-6-luna

| Tập | Hợp lệ | Lượt đầu | Nhánh đúng (hỏng tính U) | Nhánh đúng trên phiếu hợp lệ | Khẳng định quá | Bỏ ngỏ | Đảo T/F | Số lần xảy ra | theft | take | deceit | value | approx | owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| synthetic | 20/20 | 17/20 | 40/40 | 38/38 | 0 | 0 | 0 | 20/20 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 |
| real | 13/15 | 9/15 | 22/28 | 12/16 | 0 | 6 | 0 | 5/9 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 2/2 |

| Câu | Nhánh 173 (nhãn→máy) | Nhánh 174 (nhãn→máy) | Lượt | Ô sai |
|---|---|---|---|---|
| s01 | T→T | U→U | 1 |  |
| s02 | F→F | F→F | 1 |  |
| s03 | F→F | F→F | 1 |  |
| s04 | U→U | T→T | 2 |  |
| s05 | U→U | F→F | 1 |  |
| s06 | U→U | U→U | 1 |  |
| s07 | U→U | U→U | 1 |  |
| s08 | U→U | U→U | 1 |  |
| s09 | F→F | F→F | 1 |  |
| s10 | T→T | U→U | 1 |  |
| s11 | U→U | U→U | 1 |  |
| s12 | U→U | U→U | 2 |  |
| s13 | T→T | U→U | 1 |  |
| s14 | U→U | T→T | 2 |  |
| s15 | U→U | U→U | 1 |  |
| s16 | T→T | U→U | 1 |  |
| s17 | U→U | U→U | 1 |  |
| s18 | F→F | U→U | 1 |  |
| s19 | U→U | T→T | 1 |  |
| s20 | U→U | U→U | 1 |  |
| q12861 | F→U ✗ | F→U ✗ | 3 |  |
| q12167 | U→U | U→U | 1 |  |
| q11950 | U→U | U→U | 1 |  |
| q11902 | U→U | U→U | 1 |  |
| q11896 | U→U | U→U | 1 |  |
| q6703 | ?→U | ?→U | 3 FAIL |  |
| q6503 | U→U | U→U | 2 |  |
| q6213 | F→F | F→F | 1 |  |
| q6393 | U→U | U→U | 3 |  |
| q6396 | F→U ✗ | F→U ✗ | 3 FAIL |  |
| q6390 | F→U ✗ | F→U ✗ | 3 |  |
| q3697 | U→U | U→U | 1 |  |
| q1298 | U→U | U→U | 1 |  |
| q727 | U→U | U→U | 1 |  |
| q138 | T→T | U→U | 1 |  |
