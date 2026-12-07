"""Tìm khung giờ cao điểm của một quận cho đội tài xế GrabBike."""


def busiest_window_v1(trips, k):
    """Bộ (giờ bắt đầu, tổng số chuyến) của k giờ liên tiếp có nhiều chuyến nhất; bằng nhau lấy khung sớm nhất; k <= 0 hoặc k > len(trips) trả None."""
    # Giải pháp 1 (Vét cạn / Brute-force):
    # Với mỗi giờ bắt đầu hợp lệ, cộng dồn lại k phần tử liên tiếp và giữ lại khung có tổng lớn nhất.
    # Thời gian: O((n - k + 1) * k) = O(n * k); Bộ nhớ phụ: O(1).
    total_hours = len(trips)
    if k <= 0 or k > total_hours:
        return None

    best_start = 0
    best_sum = None

    for start in range(total_hours - k + 1):
        window_sum = 0
        for offset in range(k):
            window_sum += trips[start + offset]
        # Dùng '>' nghiêm ngặt để khi tổng bằng nhau vẫn giữ khung bắt đầu sớm hơn
        if best_sum is None or window_sum > best_sum:
            best_sum = window_sum
            best_start = start

    return (best_start, best_sum)


def busiest_window_v2(trips, k):
    """Cùng kết quả với busiest_window_v1, cài theo giải pháp thứ hai."""
    # Giải pháp 2 (Cửa sổ trượt / Sliding Window):
    # Tính tổng k giờ đầu tiên bằng vòng lặp, sau đó mỗi bước trượt sang phải 1 giờ
    # chỉ trừ phần tử vừa rời khỏi cửa sổ và cộng phần tử mới đi vào (không dùng sum() trên lát cắt).
    # Thời gian: O(n); Bộ nhớ phụ: O(1).
    total_hours = len(trips)
    if k <= 0 or k > total_hours:
        return None

    window_sum = 0
    for idx in range(k):
        window_sum += trips[idx]

    best_start = 0
    best_sum = window_sum

    for right in range(k, total_hours):
        window_sum = window_sum - trips[right - k] + trips[right]
        # Dùng '>' nghiêm ngặt để khi tổng bằng nhau vẫn giữ khung bắt đầu sớm hơn
        if window_sum > best_sum:
            best_sum = window_sum
            best_start = right - k + 1

    return (best_start, best_sum)


def window_message(trips, k):
    """Thông báo cho đội tài xế, dùng giải pháp đã chọn."""
    # Dùng giải pháp 2 (busiest_window_v2 - Cửa sổ trượt O(n)) để đảm bảo chạy dưới 2 giây với dữ liệu 20 năm.
    # Thời gian: O(n); Bộ nhớ phụ: O(1).
    if k <= 0:
        return "Độ dài khung giờ phải lớn hơn 0."

    best = busiest_window_v2(trips, k)
    if best is None:
        return f"Chưa đủ dữ liệu: cần ít nhất {k} giờ."

    start_hour, total_trips = best
    end_hour = start_hour + k - 1
    return f"Cao điểm {k} giờ: từ giờ thứ {start_hour} đến giờ thứ {end_hour}, {total_trips} chuyến."


if __name__ == "__main__":
    day = [12, 8, 5, 4, 6, 20, 45, 60, 38, 25, 30, 41, 50, 33, 28, 31, 47, 66, 58, 40, 27, 22, 18, 15]
    print(window_message(day, 3))
    print(window_message(day, 1))
    print(window_message([5, 9, 9, 5], 2))
    print(window_message(day[:2], 3))
    print(window_message(day, 0))
    year = [(h * 37) % 101 for h in range(24 * 365 * 20)]
    print(window_message(year, 1000))
