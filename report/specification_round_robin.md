# Đặc tả mô phỏng OS_SCH_04 — Round Robin (RR)

## 1. Dữ liệu đầu vào & tham số
Mỗi tiến trình gồm 3 trường bắt buộc đọc từ CSV:
- `process_id`: mã tiến trình duy nhất (chuỗi, không rỗng).
- `arrival_time`: thời điểm tiến trình đến hệ thống (số ≥ 0).
- `burst_time`: thời gian CPU cần thực thi (số > 0).

Tham số mô phỏng:
- `time_quantum` ($q > 0$): lát cắt thời gian tối đa cho mỗi lượt chạy.
- `context_switch_cost` ($cs \ge 0$): thời gian phụ trội cho mỗi lần chuyển ngữ cảnh.

## 2. Quy ước mô phỏng (cố định giữa code, CSV và tính tay)
1. **Thứ tự sắp xếp ban đầu:** sắp xếp theo `(arrival_time tăng dần, process_id tăng dần)`.
2. **Xử lý đồng thời (Tie-breaking):** tại thời điểm $t$, nếu tiến trình $P_a$ vừa hết $q$ cần quay lại cuối *hàng đợi sẵn sàng (ready queue)* cùng lúc tiến trình mới $P_b$ đến (`arrival_time == t`), **tiến trình mới đến vào hàng đợi trước, tiến trình bị thu hồi CPU (preempted) xếp sau**.
3. **Chuyển ngữ cảnh (Context Switch):**
   - Chỉ phát sinh 1 lần chuyển ngữ cảnh (tốn thời gian $cs$) khi CPU đổi trực tiếp từ tiến trình $P_i$ sang tiến trình $P_j$ khác nhau ($P_i \ne P_j$).
   - Không tính $cs$ cho tiến trình chạy đầu tiên, không tính khi cùng một tiến trình chạy liên tiếp (do hàng đợi rỗng), và không tính khi chuyển từ trạng thái rảnh (`IDLE`) sang tiến trình mới (`last_proc` được đặt lại `NULL` khi vào `IDLE`).
   - Tiến trình đến trong khoảng thời gian CPU đang chuyển ngữ cảnh vẫn được nạp vào cuối hàng đợi trước khi tiến trình kế tiếp bắt đầu thực thi.
4. **CPU rảnh (IDLE):** khi hàng đợi rỗng nhưng vẫn còn tiến trình chưa đến, ghi nhận đoạn `IDLE` và nhảy đồng hồ tới `arrival_time` gần nhất tiếp theo.

## 3. Công thức các chỉ số
Với $N$ tiến trình và mốc bắt đầu $t = 0$ (hoặc $\text{Makespan} = \max(t_{\text{completion}})$):
- $\text{Response Time}_i = t_{\text{first\_run}, i} - \text{Arrival}_i$
- $\text{Turnaround Time}_i = t_{\text{completion}, i} - \text{Arrival}_i$
- $\text{Waiting Time}_i = \text{Turnaround Time}_i - \text{Burst}_i$ *(khi $cs > 0$, thời gian chờ bao gồm cả khoảng chờ trong lúc CPU chuyển ngữ cảnh)*
- $\text{Total CS Time} = \text{Context Switch Count} \times cs$
- $\text{Overhead Ratio} = \frac{\text{Total CS Time}}{\text{Makespan}} \times 100\%$
- $\text{CPU Utilization} = \frac{\sum \text{Burst}_i}{\text{Makespan}} \times 100\%$
- $\text{Throughput} = \frac{N}{\text{Makespan}}$

## 4. Pseudocode chuẩn
```text
ALGORITHM RoundRobinSimulation(processes, q, cs_cost):
    Sort processes by (arrival_time ASC, process_id ASC)
    ready_queue ← empty FIFO queue
    trace ← empty list
    current_time ← 0, idx ← 0, n ← length(processes)
    last_proc ← NULL, cs_count ← 0, completed ← 0

    WHILE completed < n:
        WHILE idx < n AND processes[idx].arrival_time <= current_time:
            enqueue(ready_queue, processes[idx])
            idx ← idx + 1

        IF ready_queue is empty:
            next_arrival ← processes[idx].arrival_time
            record_trace(IDLE, current_time, next_arrival, NONE, 0, snapshot(ready_queue))
            current_time ← next_arrival
            last_proc ← NULL
            CONTINUE

        proc ← dequeue(ready_queue)

        IF last_proc != NULL AND last_proc != proc:
            cs_count ← cs_count + 1
            IF cs_cost > 0:
                record_trace(CS, current_time, current_time + cs_cost, proc.id, proc.remaining_burst, snapshot(ready_queue))
                current_time ← current_time + cs_cost
                WHILE idx < n AND processes[idx].arrival_time <= current_time:
                    enqueue(ready_queue, processes[idx])
                    idx ← idx + 1

        IF proc.first_run_time is NULL:
            proc.first_run_time ← current_time

        run_time ← min(q, proc.remaining_burst)
        start_t ← current_time
        current_time ← current_time + run_time
        proc.remaining_burst ← proc.remaining_burst - run_time
        last_proc ← proc

        // Quy ước tie-breaking: nạp tiến trình mới đến TRƯỚC khi xếp proc lại
        WHILE idx < n AND processes[idx].arrival_time <= current_time:
            enqueue(ready_queue, processes[idx])
            idx ← idx + 1

        IF proc.remaining_burst > 0:
            enqueue(ready_queue, proc)
        ELSE:
            proc.completion_time ← current_time
            completed ← completed + 1

        record_trace(RUN, start_t, current_time, proc.id, proc.remaining_burst, snapshot(ready_queue))

    Compute per-process metrics and summary statistics
    RETURN SimulationResult(trace, metrics, summary)
```

## 5. Đặc tả định dạng CSV Output
- `trace_*.csv`: `step,start_time,end_time,event_type,process_id,remaining_burst,ready_queue` (`event_type` gồm `RUN`, `CS`, `IDLE`; `ready_queue` phân cách bằng dấu `|`).
- `metrics_*.csv`: `process_id,arrival_time,burst_time,first_run_time,completion_time,response_time,waiting_time,turnaround_time`.
- `quantum_comparison.csv`: `quantum,cs_cost,avg_response_time,avg_waiting_time,avg_turnaround_time,context_switches,total_cs_time,overhead_ratio_pct,cpu_utilization_pct,makespan`.