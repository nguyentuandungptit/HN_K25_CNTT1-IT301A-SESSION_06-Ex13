# Phân tích và thiết kế: khung giờ cao điểm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `busiest_window_v1(trips, k)` | `trips`: `list` (hoặc dãy) các số nguyên không âm `int` biểu diễn số chuyến từng giờ; `k`: `int` (độ dài khung giờ) | `tuple[int, int]` dạng `(giờ bắt đầu, tổng số chuyến)` của khung `k` giờ liên tiếp lớn nhất | - **Bẫy 1 (Tổng bằng nhau)**: dùng `>` nghiêm ngặt nên trả về khung **sớm hơn** (vd `[5, 9, 9, 5], k=2` -> `(1, 18)`).<br>- **Bẫy 2 (`k == len(trips)`)**: trả về `(0, tổng toàn mảng)`.<br>- **Bẫy 3 (`k <= 0`, `k > len(trips)`, `trips == []`)**: trả về `None`.<br>- **Bẫy 4**: không sửa `trips`.<br>- **Bẫy 5 (20 năm, `n=175.200, k=1.000`)**: đúng kết quả nhưng chậm (~9 giây, không đạt mốc 2 giây). |
| `busiest_window_v2(trips, k)` | Giống `busiest_window_v1(trips, k)` | Giống hệt `busiest_window_v1(trips, k)` | - **Bẫy 1–4**: giống hệt `busiest_window_v1`.<br>- **Bẫy 5 (`n=175.200, k=1.000`)**: cho cùng kết quả trong ~0.014 giây (đạt mốc dưới 2 giây). |
| `window_message(trips, k)` | `trips`: `list[int]`; `k`: `int` | `str`: `"Cao điểm {k} giờ: từ giờ thứ {start} đến giờ thứ {end}, {total} chuyến."` (với `end = start + k - 1`) | - **Bẫy 1**: chọn khung sớm hơn trong thông báo (vd `[5, 9, 9, 5], k=2` -> `"Cao điểm 2 giờ: từ giờ thứ 1 đến giờ thứ 2, 18 chuyến."`).<br>- **Bẫy 2 (`k == len(trips)`)**: `"Cao điểm {k} giờ: từ giờ thứ 0 đến giờ thứ {k-1}, {total} chuyến."`.<br>- **Bẫy 3 (`k <= 0`)**: `"Độ dài khung giờ phải lớn hơn 0."`.<br>- **Bẫy 3 (`k > len(trips)` hoặc `trips == []` khi `k > 0`)**: `"Chưa đủ dữ liệu: cần ít nhất {k} giờ."`.<br>- **Bẫy 4**: `trips` giữ nguyên.<br>- **Bẫy 5**: trả thông báo cho 175.200 giờ trong ~0.014 giây (< 2 giây). |

## 2. Giải pháp 1

**Ý tưởng:**
Với mỗi giờ bắt đầu hợp lệ `start` từ `0` đến `n - k`, duyệt lần lượt `k` phần tử liên tiếp từ `start` đến `start + k - 1` để cộng lại tổng số chuyến của khung đó. Theo dõi tổng lớn nhất `best_sum` và vị trí bắt đầu `best_start`; chỉ cập nhật khi tổng mới **lớn hơn hẳn** (`>`) `best_sum` để khi hai khung bằng nhau vẫn ưu tiên khung sớm hơn.

**Minh họa trên ví dụ ở mục 1:**
Với `trips = [12, 8, 5, 4, 6, 20, 45, 60, 38, 25, 30, 41, 50, 33, 28, 31, 47, 66, 58, 40, 27, 22, 18, 15]` (`n = 24`) và `k = 3`:
- `start = 0`: cộng `12 + 8 + 5 = 25` -> `best_start = 0, best_sum = 25`.
- `start = 1`: cộng `8 + 5 + 4 = 17` (`17 <= 25`, giữ nguyên).
- ...
- `start = 6`: cộng `45 + 60 + 38 = 143` -> `best_start = 6, best_sum = 143`.
- ...
- `start = 16`: cộng `47 + 66 + 58 = 171` -> `best_start = 16, best_sum = 171`.
- `start = 17..21`: cộng lại từng bộ 3 giờ (`164`, `125`, `89`, `67`, `55`), không vượt `171`.
- Kết quả: `(16, 171)`, tổng cộng đã thực hiện `(24 - 3 + 1) × 3 = 66` phép cộng.

**Mã giả:**
```text
HÀM busiest_window_v1(trips, k):
    n <- độ dài(trips)
    NẾU k <= 0 HOẶC k > n THÌ TRẢ VỀ None

    best_start <- 0
    best_sum <- rỗng

    VỚI start TỪ 0 ĐẾN n - k:
        window_sum <- 0
        VỚI offset TỪ 0 ĐẾN k - 1:
            window_sum <- window_sum + trips[start + offset]
        NẾU best_sum LÀ rỗng HOẶC window_sum > best_sum THÌ:
            best_sum <- window_sum
            best_start <- start

    TRẢ VỀ (best_start, best_sum)
```

## 3. Giải pháp 2

**Ý tưởng:**
Áp dụng kỹ thuật **cửa sổ trượt (Sliding Window)**: đầu tiên dùng vòng lặp cộng `k` giờ đầu tiên để có `window_sum` ban đầu (không cắt lát và không dùng `sum()`). Sau đó ở mỗi bước dịch khung sang phải 1 giờ (từ chỉ số cuối `right = k` đến `n - 1`), thay vì cộng lại toàn bộ `k` giờ, ta chỉ lấy tổng cũ trừ đi giờ vừa ra khỏi cửa sổ (`trips[right - k]`) và cộng thêm giờ mới đi vào (`trips[right]`).

**Minh họa trên ví dụ ở mục 1:**
Với cùng mảng 24 giờ và `k = 3`:
- Khởi tạo cửa sổ đầu `[12, 8, 5]`: `window_sum = 12 + 8 + 5 = 25`, `best_start = 0, best_sum = 25`.
- Trượt `right = 3` (khung `1..3`): `window_sum = 25 - 12 + 4 = 17` (`17 <= 25`).
- Trượt `right = 4` (khung `2..4`): `window_sum = 17 - 8 + 6 = 15`.
- ...
- Trượt đến `right = 18` (khung `16..18`): từ tổng khung `15..17` là `31 + 47 + 66 = 144`, trượt tiếp `window_sum = 144 - 31 + 58 = 171 > 143` -> cập nhật `best_start = 16, best_sum = 171`.
- Trượt nốt `right = 19..23`: tổng giảm dần (`164, 125, 89, 67, 55`).
- Kết quả: `(16, 171)`, tổng số phép tính chỉ là `3` phép cộng đầu + `21 × 2 = 42` phép trừ/cộng (so với `66` phép cộng ở GP1; sự chênh lệch tăng gấp bội khi `k = 1.000`).

**Mã giả:**
```text
HÀM busiest_window_v2(trips, k):
    n <- độ dài(trips)
    NẾU k <= 0 HOẶC k > n THÌ TRẢ VỀ None

    window_sum <- 0
    VỚI idx TỪ 0 ĐẾN k - 1:
        window_sum <- window_sum + trips[idx]

    best_start <- 0
    best_sum <- window_sum

    VỚI right TỪ k ĐẾN n - 1:
        window_sum <- window_sum - trips[right - k] + trips[right]
        NẾU window_sum > best_sum THÌ:
            best_sum <- window_sum
            best_start <- right - k + 1

    TRẢ VỀ (best_start, best_sum)
```

## 4. Đo thời gian và số thao tác

Đo bằng `timeit.timeit(..., number=1)` trên dữ liệu sinh theo công thức `[(h * 37) % 101 for h in range(n)]` và đếm bằng biến đếm số phép cộng (cùng tổng phép cộng + trừ trên `window_sum` đối với Giải pháp 2):

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 (phép cộng) | Số thao tác GP2 (phép cộng / cộng+trừ) |
|---|---|---|---|---|
| `n = 20.000, k = 100` | `0.0854` | `0.001457` | `1.990.100` | `20.000` cộng / `39.900` cộng+trừ |
| `n = 20.000, k = 1.000` | `0.9580` | `0.002045` | `19.001.000` | `20.000` cộng / `39.000` cộng+trừ |
| `n = 40.000, k = 100` | `0.1713` | `0.002887` | `3.990.100` | `40.000` cộng / `79.900` cộng+trừ |
| `n = 40.000, k = 1.000` | `1.9575` | `0.002881` | `39.001.000` | `40.000` cộng / `79.000` cộng+trừ |
| `n = 80.000, k = 100` | `0.3512` | `0.005818` | `7.990.100` | `80.000` cộng / `159.900` cộng+trừ |
| `n = 80.000, k = 1.000` | `4.1530` | `0.006260` | `79.001.000` | `80.000` cộng / `159.000` cộng+trừ |

*(Đo thêm kịch bản 20 năm `n = 175.200, k = 1.000`: Giải pháp 2 mất `0.013930` giây; Giải pháp 1 chỉ riêng ở `n = 80.000, k = 1.000` đã mất `4.1530` giây nên với `175.200` giờ sẽ mất hơn 9 giây và không đạt ngưỡng 2 giây.)*

**Phiên bản Python và máy đo:** Python `3.14.10`, Linux `x86_64`, CPU `AMD Ryzen 5 7520U with Radeon Graphics`.

## 5. So sánh

| Tiêu chí | Giải pháp 1 (Vét cạn) | Giải pháp 2 (Cửa sổ trượt) |
|---|---|---|
| Thời gian (Big-O) | `O((n - k + 1) * k)` = `O(n * k)` (xấu nhất `O(n^2)` khi `k ≈ n/2`) | `O(n)` (tuyến tính, không phụ thuộc vào độ lớn `k`) |
| Bộ nhớ phụ (Big-O) | `O(1)` (chỉ dùng vài biến đếm/tích lũy) | `O(1)` (chỉ dùng vài biến đếm/tích lũy, không tạo lát cắt) |
| Kết quả đo | Tăng tỷ lệ thuận theo cả `n` và `k`: `4.1530` giây tại `n = 80.000, k = 1.000` (79 triệu phép cộng) | Gần như không đổi khi `k` tăng từ 100 lên 1.000: `0.006260` giây tại `n = 80.000, k = 1.000` (nhanh hơn **~663 lần**) và `0.013930` giây cho 20 năm (`175.200` giờ) |
| Dễ đọc, dễ bảo trì | Rất trực quan, sát với định nghĩa bài toán (hai vòng lặp lồng nhau) | Gọn, ngắn, chỉ một vòng lặp khởi tạo và một vòng lặp trượt; dễ hiểu khi nắm công thức trừ đầu cộng đuôi |
| Phù hợp với bối cảnh | Không phù hợp cho báo cáo 20 năm (`175.200` giờ, `k = 1.000`): tốn ~174 triệu phép cộng, vượt quá giới hạn 2 giây | Rất phù hợp: ổn định, chính xác, đạt dưới 2 giây dễ dàng (~14 ms) cho dữ liệu 20 năm và nhiều quận |

**Giải pháp được chọn và lý do:**
Chọn **Giải pháp 2 (`busiest_window_v2` — Cửa sổ trượt)** cho `window_message`. Lý do dựa trên bảng so sánh:
1. **Đáp ứng yêu cầu hiệu năng 2 giây cho dữ liệu 20 năm:** Độ phức tạp thời gian `O(n)` giúp xử lý `175.200` giờ với `k = 1.000` chỉ trong `~0.014` giây (nhanh gấp nhiều trăm lần Giải pháp 1 vốn tốn `4.1530` giây ngay từ `n = 80.000`).
2. **Tiết kiệm bộ nhớ tối đa:** Cả hai đều dùng `O(1)` bộ nhớ phụ và không sửa `trips`, nhưng Giải pháp 2 không phải lặp lại `k` phép cộng ở mỗi bước trượt và không dùng `sum()` trên lát cắt nên không tốn chi phí tạo list tạm.
3. **Chính xác và ổn định tuyệt đối:** Cho kết quả giống hệt Giải pháp 1 trên mọi đầu vào (kể cả Bẫy 1 bằng tổng lấy khung sớm hơn nhờ phép so sánh `>`).

## 6. Chạy tay

Dữ liệu chạy tay: `trips = [3, 1, 4, 1, 5, 9]`, `k = 3` (có `6 - 3 + 1 = 4` khung giờ):

| Khung | Giải pháp 1: tổng, số phép cộng | Giải pháp 2: tổng, số phép cộng |
|---|---|---|
| Khung 0 (`[3, 1, 4]`, `start = 0`) | Tổng = `0 + 3 + 1 + 4 = 8`; **3** phép cộng | Tổng = `0 + 3 + 1 + 4 = 8`; **3** phép cộng |
| Khung 1 (`[1, 4, 1]`, `start = 1`) | Tổng = `0 + 1 + 4 + 1 = 6`; **3** phép cộng | Tổng = `8 - 3 + 1 = 6`; **1** phép trừ + **1** phép cộng (= 2 phép tính) |
| Khung 2 (`[4, 1, 5]`, `start = 2`) | Tổng = `0 + 4 + 1 + 5 = 10`; **3** phép cộng | Tổng = `6 - 1 + 5 = 10`; **1** phép trừ + **1** phép cộng (= 2 phép tính) |
| Khung 3 (`[1, 5, 9]`, `start = 3`) | Tổng = `0 + 1 + 5 + 9 = 15`; **3** phép cộng | Tổng = `10 - 4 + 9 = 15`; **1** phép trừ + **1** phép cộng (= 2 phép tính) |
| **Tổng kết** | Kết quả: **`(3, 15)`**; tổng cộng **12** phép cộng | Kết quả: **`(3, 15)`**; tổng cộng **6** phép cộng (và **3** phép trừ, tổng **9** phép cộng/trừ) |
