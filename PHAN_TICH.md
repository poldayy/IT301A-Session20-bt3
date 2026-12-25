# Phân tích và thiết kế: lịch suất chiếu CGV

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch theo tiêu chí | Tiêu chí (chuỗi "1", "2", "3") | 6 dòng dạng `1. S02 \| 09:15 \| P1 \| Doraemon \| 120 ghế` | Khác 1, 2, 3 (kể cả rỗng): `Lỗi: Tiêu chí phải là 1, 2 hoặc 3` |
| 2. Đặt vé | Mã suất (chuỗi), số vé (chuỗi, đổi sang int) | `Đã đặt vé suất <mã>, còn <n> ghế` | `Lỗi: Không có suất <mã>`; `Lỗi: Suất <mã> đã hết vé`; `Lỗi: Số vé phải từ 1 đến <ghế trống>` |
| 3. Xem suất còn vé | Không có | Các suất còn ghế, xếp theo tiêu chí 1 | Suất 0 ghế không xuất hiện |
| 4. Thoát | Không có | `Tạm biệt!` | |

Kết quả của từng bẫy:

| Bẫy | Trường hợp | Kết quả |
|---|---|---|
| 1. Cùng ghế trống | S03, S06, S01 cùng 42 ghế (tiêu chí 2) | S03 (09:15), S06 (19:30, P1), S01 (19:30, P3) |
| 2. Cùng giờ | S02, S03 cùng 09:15; S06, S01 cùng 19:30 (tiêu chí 1) | Phòng nhỏ trước: S02, S03 và S06, S01 |
| 3. Không sửa lịch gốc | Xem lịch theo tiêu chí bất kỳ | `shows` giữ nguyên thứ tự S01 đến S06 |
| 4. Hết vé | Đặt S04; đặt quá số ghế; suất vừa về 0 ghế | Báo hết vé; báo giới hạn số vé; suất biến mất khỏi chức năng 3 |
| 5. Cụm rạp lớn | 20.000 suất | Mỗi tiêu chí gọi `sorted` một lần, xong trong 2 giây |

Menu chính nhập sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`

## 2. Luồng chương trình

```
shows = make_shows()                  # chỉ tạo một lần
lặp:
    in menu, đọc lựa chọn
    nếu "1": in menu phụ, đọc tiêu chí, in sort_shows(shows, tiêu chí)
    nếu "2": đọc mã, đọc số vé, gọi book, in kết quả
    nếu "3": in still_open(shows)
    nếu "4": in "Tạm biệt!", dừng
    khác:    in thông báo lựa chọn không hợp lệ
    nếu có ValueError: in "Lỗi: <thông báo>", quay lại menu
```

Thứ tự kiểm tra khi đặt vé: tìm suất, kiểm tra hết vé, kiểm tra số vé, rồi mới trừ ghế. Nếu có lỗi thì dữ liệu không đổi.

## 3. Khóa tuple của ba tiêu chí, chạy tay tiêu chí 2

| Tiêu chí | Khóa |
|---|---|
| 1 | `(giờ, phòng)` |
| 2 | `(-ghế trống, giờ, phòng)` |
| 3 | `(tên phim, giờ)` |

Python so sánh hai tuple lần lượt từ phần tử đầu tiên. Cặp phần tử đầu tiên khác nhau quyết định kết quả; chỉ khi bằng nhau mới xét phần tử kế tiếp. Ví dụ `(-42, "09:15", 2) < (-42, "19:30", 1)` vì ghế bằng nhau và `"09:15" < "19:30"`, phòng không cần xét.

Giờ viết đủ dạng `HH:MM` nên so sánh chuỗi cho đúng thứ tự thời gian. Ghế là số nên đổi dấu được: 120 thành -120, nhỏ nhất nên đứng đầu.

Khóa của 6 suất mẫu (theo thứ tự lên lịch):

| Suất | Khóa |
|---|---|
| S01 | `(-42, "19:30", 3)` |
| S02 | `(-120, "09:15", 1)` |
| S03 | `(-42, "09:15", 2)` |
| S04 | `(0, "21:50", 1)` |
| S05 | `(-80, "14:00", 2)` |
| S06 | `(-42, "19:30", 1)` |

Xếp khóa tăng dần: **S02, S05, S03, S06, S01, S04**.

## 4. Vì sao reverse=True sai

`reverse=True` đảo chiều của **cả khóa**, không chỉ phần ghế. Với khóa `(ghế, giờ, phòng)`, giờ và phòng cũng thành giảm dần.

- Kết quả sai: S02, S05, **S01, S06, S03**, S04
- Kết quả đúng: S02, S05, **S03, S06, S01**, S04

Ở nhóm 42 ghế, bản sai hiện S01 (19:30, P3), S06 (19:30, P1), S03 (09:15, P2): giờ muộn đứng trước giờ sớm. Đổi dấu riêng số ghế chỉ làm phần ghế giảm dần, còn giờ và phòng vẫn tăng.

## 5. Big-O, sorted và list.sort()

`sort_shows` tốn **O(n log n)** thời gian: tạo n khóa mất O(n), sắp xếp mất O(n log n). Bộ nhớ thêm là **O(n)** cho list mới và các khóa.

- `sorted(shows, key=...)` tạo một list mới, xếp list đó rồi trả về. `shows` giữ nguyên.
- `shows.sort()` xếp ngay trên list gốc và trả `None`. Theo quy ước của Python, hàm sửa đối tượng tại chỗ trả `None` để người dùng không nhầm là có list mới. Vì vậy `rows = shows.sort()` làm `rows` là `None`, còn lịch gốc đã mất thứ tự lên lịch.

List mới của `sorted` là bản sao nông: các suất bên trong vẫn là cùng đối tượng với lịch gốc. Sắp xếp không sửa suất nào nên không ảnh hưởng.
