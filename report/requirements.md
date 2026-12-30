# Đặc tả yêu cầu – Ứng dụng mô phỏng lập lịch CPU Round Robin

| Mục | Nội dung |
|---|---|
| Người soạn | Thành viên 1 – Nhóm trưởng, Phân tích hệ thống |
| Phiên bản | 0.1 (chờ nhóm duyệt trong Tuần 1) |
| Công nghệ | Python, PySide6 |

## 1. Mục tiêu và phạm vi

Xây dựng ứng dụng desktop mô phỏng thuật toán Round Robin (RR): cho phép thay đổi Time Quantum (TQ) và Context Switch Overhead (CS), quan sát Ready Queue và Gantt Chart, xem chỉ số đánh giá và so sánh nhiều giá trị TQ.

**Trong phạm vi:** một CPU; mỗi tiến trình có một CPU burst; nhập tay hoặc từ CSV; xuất kết quả và trace ra CSV; chạy tối thiểu trên Windows.

**Ngoài phạm vi:** ứng dụng web hoặc chỉ chạy console; thuật toán lập lịch khác; đa lõi; I/O burst; độ ưu tiên; lập lịch tiến trình thật của hệ điều hành.

**Người dùng:** sinh viên và giảng viên học môn Hệ điều hành.

## 2. Thuật ngữ

| Thuật ngữ | Định nghĩa |
|---|---|
| Process | Đơn vị được lập lịch, gồm PID, Arrival Time, Burst Time |
| Arrival Time (AT) | Thời điểm tiến trình xuất hiện |
| Burst Time (BT) | Tổng thời gian CPU tiến trình cần |
| Time Quantum (TQ) | Thời gian CPU tối đa cho một lượt |
| Ready Queue | Hàng đợi tiến trình đã đến và đang chờ CPU |
| Context Switch | CPU chuyển trực tiếp từ tiến trình này sang tiến trình khác |
| Context Switch Overhead (CS) | Thời gian tốn cho một lần chuyển, không phải thời gian hữu ích |

## 3. Yêu cầu chức năng

| Mã | Yêu cầu | Phụ trách | Tiêu chí chấp nhận |
|---|---|---|---|
| FR-01 | Thêm, sửa, xóa tiến trình | TV3 | Bảng cập nhật ngay; dữ liệu sai hoặc PID trùng bị từ chối kèm thông báo |
| FR-02 | Nhập tiến trình từ CSV | TV5, TV3 | Tệp hợp lệ nạp đủ dòng, giữ thứ tự; tệp lỗi báo số dòng và lý do, không đổi dữ liệu đang có |
| FR-03 | Nhập TQ | TV3 | Chỉ nhận số nguyên ≥ 1 |
| FR-04 | Nhập CS | TV3 | Số nguyên ≥ 0, mặc định 0 |
| FR-05 | Chạy mô phỏng RR | TV2, TV6 | Đúng quy tắc mục 4 và ví dụ mục 8 |
| FR-06 | Đặt lại | TV3 | Xóa kết quả, đưa TQ và CS về mặc định; hỏi xác nhận trước khi xóa bảng tiến trình |
| FR-07 | Hiển thị Ready Queue | TV3, TV2 | Xem được thứ tự hàng đợi tại từng sự kiện |
| FR-08 | Hiển thị Gantt Chart | TV3 | Phân biệt tiến trình, IDLE, CONTEXT_SWITCH; có mốc thời gian; cuộn được khi dài |
| FR-09 | Kết quả từng tiến trình | TV6, TV3 | CT, TAT, WT, RT |
| FR-10 | Thống kê tổng hợp | TV6, TV3 | Trung bình TAT/WT/RT, số CS, tổng overhead, busy time, idle time, CPU utilization |
| FR-11 | So sánh nhiều TQ | TV2, TV3 | Cùng bộ tiến trình và cùng CS; bảng so sánh WT, TAT, RT, số CS, overhead, utilization |
| FR-12 | Xuất CSV | TV5 | Xuất được bảng kết quả và trace chi tiết |

## 4. Quy tắc mô phỏng

| Mã | Quy tắc |
|---|---|
| SR-01 | Tiến trình vào Ready Queue khi thời gian hiện tại ≥ AT |
| SR-02 | CPU lấy tiến trình ở đầu hàng đợi |
| SR-03 | Mỗi lượt chạy tối đa TQ hoặc đến khi hoàn thành |
| SR-04 | Chưa hoàn thành thì về cuối hàng đợi |
| SR-05 | Cùng AT thì giữ thứ tự trong dữ liệu đầu vào |
| SR-06 | Tiến trình đến đúng lúc hết quantum vào hàng đợi **trước** tiến trình vừa bị ngắt |
| SR-07 | Hàng đợi rỗng và còn tiến trình chưa đến thì CPU Idle đến AT kế tiếp |
| SR-08 | Lượt chạy đầu tiên không tính Context Switch |
| SR-09 | Chuyển từ Idle sang tiến trình không tính Context Switch, kể cả khi tiến trình này khác tiến trình chạy trước khoảng Idle |
| SR-10 | Chỉ tính Context Switch khi chuyển trực tiếp giữa hai tiến trình khác nhau |
| SR-11 | Cùng tiến trình chạy tiếp liền mạch thì không tính |
| SR-12 | CS > 0 thì overhead hiển thị thành đoạn riêng trên Gantt |
| SR-13 | Tiến trình đến trong lúc overhead vẫn được đưa vào hàng đợi |
| SR-14 | Tiến trình đã được chọn giữ lượt kế tiếp; tiến trình đến trong overhead không vượt lên trước |
| SR-15 | Số lần Context Switch được đếm cả khi CS = 0 |
| SR-16 | Tiến trình hoàn thành đúng lúc tiến trình khác đến thì không có Idle; việc chuyển này vẫn tính Context Switch |

## 5. Công thức

- TAT = CT − AT
- WT = TAT − BT
- RT = thời điểm thực sự bắt đầu chạy lần đầu (sau overhead) − AT
- Busy time = tổng BT
- Total overhead = số Context Switch × CS
- Makespan T = CT lớn nhất, tính từ thời điểm 0
- Busy + Idle + Total overhead = T
- CPU utilization hữu ích = Busy / T × 100%

Khi CS > 0, WT bao gồm cả thời gian tiến trình bị chậm do overhead. Mẫu số T của utilization bao gồm Idle (kể cả trước tiến trình đầu tiên) và overhead. Báo cáo phải ghi rõ hai điều này.

## 6. Dữ liệu vào và ra

| Trường | Ràng buộc |
|---|---|
| PID | Chuỗi không rỗng, không trùng (sau khi bỏ khoảng trắng đầu và cuối) |
| AT | Số nguyên ≥ 0 |
| BT | Số nguyên ≥ 1 |
| TQ | Số nguyên ≥ 1 |
| CS | Số nguyên ≥ 0 |
| Danh sách tiến trình | Ít nhất 1 tiến trình |

CSV đầu vào (UTF-8, phân cách bằng dấu phẩy, TV5 xác nhận):

```csv
pid,arrival_time,burst_time
P1,0,5
P2,1,3
```

CSV đầu ra:

- `results.csv`: `pid,arrival_time,burst_time,completion_time,turnaround_time,waiting_time,response_time`
- `trace.csv`: `timestamp,event_type,running_process,ready_queue`; các PID trong `ready_queue` phân cách bằng `;` (vì vậy PID không được chứa `;`)

## 7. Yêu cầu phi chức năng

Các ngưỡng dưới đây là đề xuất của nhóm trưởng, chưa có trong kế hoạch gốc.

| Mã | Yêu cầu |
|---|---|
| NFR-01 | Chạy trên Windows 10/11, Python 3.10 trở lên |
| NFR-02 | 1.000 tiến trình, tổng BT ≤ 100.000, mô phỏng xong dưới 2 giây (không tính vẽ giao diện) |
| NFR-03 | Đầu vào sai không làm ứng dụng bị đóng đột ngột |
| NFR-04 | Cùng đầu vào luôn cho cùng kết quả |
| NFR-05 | Module thuật toán không phụ thuộc PySide6 và kiểm thử được độc lập |

## 8. Ví dụ nghiệm thu

Dữ liệu: P1(0,5), P2(1,3), P3(2,8), P4(3,2), ghi theo dạng (AT, BT).

### 8.1. TQ = 2, CS = 0

Gantt: P1[0–2] P2[2–4] P3[4–6] P1[6–8] P4[8–10] P2[10–11] P3[11–13] P1[13–14] P3[14–18]

| PID | CT | TAT | WT | RT |
|---|---|---|---|---|
| P1 | 14 | 14 | 9 | 0 |
| P2 | 11 | 10 | 7 | 1 |
| P3 | 18 | 16 | 8 | 2 |
| P4 | 10 | 7 | 5 | 5 |

Trung bình TAT 11,75; WT 7,25; RT 2,00. Context Switch 8; overhead 0; busy 18; idle 0; utilization 100%.

P3[14–18] là hai lượt liền nhau được gộp trên Gantt.

### 8.2. TQ = 2, CS = 1

Gantt: P1[0–2] CS[2–3] P2[3–5] CS[5–6] P3[6–8] CS[8–9] P1[9–11] CS[11–12] P4[12–14] CS[14–15] P2[15–16] CS[16–17] P3[17–19] CS[19–20] P1[20–21] CS[21–22] P3[22–26]

| PID | CT | TAT | WT | RT |
|---|---|---|---|---|
| P1 | 21 | 21 | 16 | 0 |
| P2 | 16 | 15 | 12 | 2 |
| P3 | 26 | 24 | 16 | 4 |
| P4 | 14 | 11 | 9 | 9 |

Trung bình TAT 17,75; WT 13,25; RT 3,75. Context Switch 8; overhead 8; busy 18; idle 0; utilization 69,23%.

### 8.3. Idle giữa mô phỏng: A(2,2), B(7,3), TQ = 2, CS = 1

Gantt: IDLE[0–2] A[2–4] IDLE[4–7] B[7–10]. Context Switch 0; overhead 0; busy 5; idle 5; utilization 50%.

## 9. Điểm cần nhóm xác nhận

1. Thời gian dùng số nguyên (kế hoạch gốc chỉ yêu cầu TQ > 0 và CS không âm).
2. Makespan tính từ 0, không phải từ AT đầu tiên.
3. Các ngưỡng ở mục 7.