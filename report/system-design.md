# Thiết kế hệ thống – Ứng dụng mô phỏng Round Robin

| Tài liệu liên quan | `requirements.md` |

## 1. Nguyên tắc kiến trúc

- Tách ba phần: giao diện (`gui`), lõi mô phỏng (`algorithms`), đọc ghi tệp (`data`).
- `algorithms` và `data` không import PySide6.
- Các module trao đổi qua dataclass trong `models.py`, không truyền widget hoặc dict tự do.
- Lõi mô phỏng là hàm thuần: không sửa dữ liệu đầu vào, không đọc ghi tệp. Nhờ vậy so sánh nhiều TQ dùng lại được cùng một danh sách.


## 2. Cấu trúc mã nguồn

```
round-robin-simulator/
├── src/
│   ├── main.py
│   ├── models.py          # bổ sung: kiểu dữ liệu dùng chung (1)
│   ├── validation.py      # bổ sung: luật kiểm tra dùng chung (1)
│   ├── algorithms/        # round_robin.py (6), metrics.py (6)
│   ├── data/              # csv_handler.py (6)
│   └── ui/                # main_window, process_table, result_panel, gantt_chart (3)
├── input/   output/   tests/   report/
├── README.md
└── CONTRIBUTION.md
```

`models.py` và `validation.py` không có trong cây thư mục của kế hoạch gốc. Chúng được thêm để GUI, CSV và thuật toán không tự định nghĩa lại dữ liệu và luật kiểm tra. Hai tài liệu `requirements.md` và `system-design.md` đặt trong `report/`.

## 3. Mô hình dữ liệu (`src/models.py`)

```python
from dataclasses import dataclass
from enum import Enum

@dataclass(frozen=True)
class Process:
    pid: str
    arrival_time: int
    burst_time: int

@dataclass(frozen=True)
class SimulationConfig:
    time_quantum: int
    context_switch_overhead: int = 0

class SegmentKind(Enum):
    PROCESS = "PROCESS"
    IDLE = "IDLE"
    CONTEXT_SWITCH = "CONTEXT_SWITCH"

@dataclass(frozen=True)
class GanttEntry:
    kind: SegmentKind
    pid: str | None          # chỉ có khi kind = PROCESS
    start_time: int
    end_time: int

class EventType(Enum):
    ARRIVAL = "ARRIVAL"
    IDLE = "IDLE"
    CONTEXT_SWITCH = "CONTEXT_SWITCH"
    DISPATCH = "DISPATCH"
    PREEMPT = "PREEMPT"
    COMPLETE = "COMPLETE"

@dataclass(frozen=True)
class QueueTrace:
    timestamp: int
    event_type: EventType
    running_process: str | None
    ready_queue: tuple[str, ...]   # trạng thái SAU sự kiện

@dataclass(frozen=True)
class ProcessResult:
    pid: str
    arrival_time: int
    burst_time: int
    first_start_time: int
    completion_time: int
    turnaround_time: int
    waiting_time: int
    response_time: int

@dataclass(frozen=True)
class Summary:
    avg_turnaround: float
    avg_waiting: float
    avg_response: float
    context_switches: int
    total_overhead: int
    busy_time: int
    idle_time: int
    makespan: int
    cpu_utilization: float     # phần trăm, 0–100

@dataclass(frozen=True)
class SimulationResult:
    config: SimulationConfig
    gantt: tuple[GanttEntry, ...]
    trace: tuple[QueueTrace, ...]
    processes: tuple[ProcessResult, ...]   # theo thứ tự đầu vào
    summary: Summary
```

`remaining_time`, `first_start_time` và `completion_time` thay đổi khi chạy nên được giữ trong biến nội bộ của `round_robin.py`, không nằm trong `Process` (khác đề xuất mục 5.3 của kế hoạch).

## 4. Giao diện giữa các module

| Hàm | Phụ trách | Hợp đồng |
|---|---|---|
| `validate_processes(list[Process]) -> None` | TV1 | Ném `ValidationError` nếu rỗng, trùng PID hoặc sai miền giá trị |
| `validate_config(SimulationConfig) -> None` | TV1 | Ném `ValidationError` nếu TQ < 1 hoặc CS < 0 |
| `simulate(processes, config) -> SimulationResult` | TV2 | Gọi validation trước khi chạy |
| `compare(processes, quanta, overhead) -> list[SimulationResult]` | TV2 | Giữ thứ tự `quanta`, bỏ giá trị trùng |
| `build_process_results(processes, first_start, completion)` | VT6 | Trả về các `ProcessResult` |
| `build_summary(results, gantt, context_switches)` | TV6 | Trả về `Summary` |
| `load_processes(path) -> list[Process]` | TV5 | Ném `CsvError(line, message)`; không trả về dữ liệu dở dang |
| `export_results(result, path)` | VT5 | Ghi `results.csv` |
| `export_trace(result, path)` | VT5 | Ghi `trace.csv` |

`ValidationError` và `CsvError` chỉ được bắt ở tầng `ui`, rồi hiển thị bằng hộp thoại.

## 5. Luồng thuật toán

Bản dưới đây sửa hai điểm của pseudocode trong kế hoạch:

1. Đặt `last_process = None` khi CPU Idle. Nếu không, lần chạy sau Idle bị tính thừa Context Switch (trái SR-09). Với ví dụ 8.3, lỗi này cho 1 lần chuyển và CT của B là 11 thay vì 10.
2. Gộp các đoạn Gantt liền kề của cùng tiến trình (ví dụ P3[14–18]). Trace vẫn ghi từng lượt.

```
kiểm tra đầu vào
pending = sắp xếp ổn định theo arrival_time
t = 0; queue = rỗng; last = None; switches = 0

admit():   đưa mọi tiến trình trong pending có AT <= t vào cuối queue,
           mỗi tiến trình đúng một lần, ghi ARRIVAL tại timestamp = AT

WHILE còn tiến trình chưa hoàn thành:
    admit()
    IF queue rỗng:
        thêm đoạn IDLE [t, AT kế tiếp]; t = AT kế tiếp
        last = None
        CONTINUE
    p = queue.popleft()
    IF last != None AND last != p:
        switches += 1
        IF CS > 0:
            thêm đoạn CONTEXT_SWITCH [t, t + CS]; t += CS
            admit()            # p đã rời queue nên giữ lượt (SR-14)
    ghi first_start[p] nếu chưa có
    run = min(TQ, remaining[p])
    thêm hoặc nối đoạn PROCESS p [t, t + run]
    t += run; remaining[p] -= run
    admit()                    # trước khi trả p về queue (SR-06)
    IF remaining[p] == 0: completion[p] = t
    ELSE: queue.append(p)
    last = p

tính kết quả từng tiến trình và Summary
```

**Ghi trace:** IDLE và CONTEXT_SWITCH ghi tại lúc bắt đầu đoạn; DISPATCH ghi lúc p bắt đầu chạy; PREEMPT ghi sau khi p đã về cuối queue; COMPLETE ghi lúc p kết thúc. `admit()` thêm và ghi từng tiến trình một theo thứ tự AT, nên trace luôn theo thứ tự thời gian và `ready_queue` đúng với từng thời điểm. `running_process` là `None` trong lúc IDLE và CONTEXT_SWITCH.

**Độ phức tạp:** với n tiến trình và K = tổng ⌈BT/TQ⌉ lượt chạy, thời gian O(n log n + K) cho lịch và Gantt. Trace chụp toàn bộ hàng đợi nên thời gian và bộ nhớ có thể tới O((n + K) · n). Đây là rủi ro cho NFR-02: TV2 cần đo sớm và cân nhắc tùy chọn tắt trace khi so sánh TQ hoặc chạy stress test.

## 6. Luồng xử lý chính

```mermaid
sequenceDiagram
    actor U as Người dùng
    participant W as MainWindow
    participant C as csv_handler
    participant R as round_robin
    participant M as metrics
    U->>W: Chọn tệp CSV
    W->>C: load_processes(path)
    C-->>W: list Process hoặc CsvError
    U->>W: Nhập TQ, CS và bấm Chạy
    W->>R: simulate(processes, config)
    R->>M: build_process_results, build_summary
    M-->>R: kết quả và Summary
    R-->>W: SimulationResult
    W-->>U: Gantt, Ready Queue, bảng chỉ số
    U->>W: Xuất CSV
    W->>C: export_results, export_trace
```

## 7. Thiết kế giao diện

| Vùng | Nội dung | Tệp |
|---|---|---|
| Trên | Nhập CSV, TQ, CS, danh sách TQ so sánh; nút Chạy, So sánh, Đặt lại, Xuất | `main_window.py` |
| Trái | Bảng PID, AT, BT; nút Thêm, Sửa, Xóa | `process_table.py` |
| Giữa | Gantt Chart cuộn ngang | `gantt_chart.py` |
| Dưới | Các tab: Kết quả, Thống kê, Ready Queue, So sánh TQ | `result_panel.py` |

Khi dữ liệu đầu vào thay đổi, kết quả cũ được xóa để tránh hiển thị lệch với bảng tiến trình.

## 8. Kiểm thử và truy vết

| Yêu cầu | Module | Tệp kiểm thử |
|---|---|---|
| FR-05, SR-01 đến SR-16 | `round_robin.py` | `test_round_robin.py`, `test_edge_cases.py` |
| FR-09, FR-10 | `metrics.py` | `test_metrics.py` |
| FR-02, FR-12 | `csv_handler.py` | `test_integration.py` |
| FR-01, 03, 04, 06, 07, 08, 11 | `ui`, `compare` | `test_integration.py` và kiểm thử tay |

Bất biến nên kiểm tra trên mọi bộ dữ liệu:

- Các đoạn Gantt liên tục, bắt đầu từ 0, không chồng nhau.
- Tổng thời gian chạy của mỗi PID bằng BT.
- Busy + Idle + Total overhead = Makespan.
- WT ≥ 0 và RT ≥ 0.

## 9. Quyết định thiết kế cần duyệt

| Mã | Quyết định | Người duyệt |
|---|---|---|
| D-01 | Thêm `models.py`, `validation.py` | Cả nhóm |
| D-02 | `Process` bất biến, trạng thái chạy để trong thuật toán | TV2, TV6 |
| D-03 | Reset `last` sau Idle | TV2, TV6 |
| D-04 | Gộp đoạn Gantt, không gộp trace | TV2, TV3 |
| D-05 | Định dạng CSV ở `requirements.md` mục 6 | TV5 |