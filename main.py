"""Chương trình menu dòng lệnh lịch suất chiếu CGV. Chạy: python main.py"""
from suat_chieu import make_shows, sort_shows, book, still_open


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== CGV - LỊCH SUẤT CHIẾU =====")
    print("1. Xem lịch theo tiêu chí")
    print("2. Đặt vé")
    print("3. Xem suất còn vé")
    print("4. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. S02 | 09:15 | P1 | Doraemon | 120 ghế"."""
    for k, (code, film, time, room, seats) in enumerate(rows, 1):
        print("%d. %s | %s | P%d | %s | %d ghế" % (k, code, time, room, film, seats))


def main():
    """Vòng lặp menu: đọc lựa chọn 1-4; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    shows = make_shows()  # tạo một lần để vé đã đặt được giữ lại
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            if choice == "1":
                print("1. Theo giờ chiếu")
                print("2. Nhiều ghế trống nhất")
                print("3. Theo tên phim")
                criterion = input("Chọn tiêu chí (1-3): ")
                show_rows(sort_shows(shows, criterion))
            elif choice == "2":
                code = input("Mã suất: ")
                seats_text = input("Số vé: ")
                booked_code, seats_left = book(shows, code, seats_text)
                print(f"Đã đặt vé suất {booked_code}, còn {seats_left} ghế")
            elif choice == "3":
                show_rows(still_open(shows))
            elif choice == "4":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):  # Ctrl+D / Ctrl+C: thoát êm
            print("\nTạm biệt!")
            break


if __name__ == "__main__":
    main()
