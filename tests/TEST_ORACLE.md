# Test Oracle tính tay — OS_SCH_04 (Round Robin)

## Case 1: Ca thường (`sample_normal.csv`, q = 2, cs = 0)
- **Gantt:** `[0-2] P1 → [2-4] P2 → [4-5] P3 → [5-7] P1 → [7-9] P4 → [9-10] P2 → [10-11] P1`
- **CS:** 6 | **Makespan:** 11 | **CPU Util:** 100.00%

| Process | Arrival | Burst | First Run | Completion | Response | Waiting | Turnaround |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| P1 | 0 | 5 | 0 | 11 | 0 | 6 | 11 |
| P2 | 1 | 3 | 2 | 10 | 1 | 6 | 9 |
| P3 | 2 | 1 | 4 | 5 | 2 | 2 | 3 |
| P4 | 4 | 2 | 7 | 9 | 3 | 3 | 5 |
| **Avg** | — | — | — | — | **1.50** | **4.25** | **7.00** |

## Case 2: Ca có Context Switch (`sample_normal.csv`, q = 2, cs = 1)
- **Gantt:** `[0-2] P1 → [2-3] CS → [3-5] P2 → [5-6] CS → [6-7] P3 → [7-8] CS → [8-10] P1 → [10-11] CS → [11-13] P4 → [13-14] CS → [14-15] P2 → [15-16] CS → [16-17] P1`
- **CS:** 6 | **Total CS Time:** 6 | **Makespan:** 17 | **Overhead:** 35.29% | **CPU Util:** 64.71%

| Process | Arrival | Burst | First Run | Completion | Response | Waiting | Turnaround |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| P1 | 0 | 5 | 0 | 17 | 0 | 12 | 17 |
| P2 | 1 | 3 | 3 | 15 | 2 | 11 | 14 |
| P3 | 2 | 1 | 6 | 7 | 4 | 4 | 5 |
| P4 | 4 | 2 | 11 | 13 | 7 | 7 | 9 |
| **Avg** | — | — | — | — | **3.25** | **8.50** | **11.25** |

## Case 3: Ca Tie-breaking (`sample_tie.csv`, q = 2, cs = 0)
- **Thứ tự sắp xếp:** P1(0,3), P2(0,4), P3(2,2)
- **Gantt:** `[0-2] P1 → [2-4] P2 → [4-6] P3 → [6-7] P1 → [7-9] P2`
- **CS:** 4 | **Makespan:** 9 | **CPU Util:** 100.00%

| Process | Arrival | Burst | First Run | Completion | Response | Waiting | Turnaround |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| P1 | 0 | 3 | 0 | 7 | 0 | 4 | 7 |
| P2 | 0 | 4 | 2 | 9 | 2 | 5 | 9 |
| P3 | 2 | 2 | 4 | 6 | 2 | 2 | 4 |
| **Avg** | — | — | — | — | **1.33** | **3.67** | **6.67** |

## Case 4: Ca CPU Idle & không tự CS (`sample_idle.csv`, q = 2, cs = 0)
- **Gantt:** `[0-2] P1 → [2-3] P1 → [3-7] IDLE → [7-9] P2 → [9-11] P2`
- **CS:** 0 | **Idle Time:** 4 | **Makespan:** 11 | **CPU Util:** 63.64%

| Process | Arrival | Burst | First Run | Completion | Response | Waiting | Turnaround |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| P1 | 0 | 3 | 0 | 3 | 0 | 0 | 3 |
| P2 | 7 | 4 | 7 | 11 | 0 | 0 | 4 |
| **Avg** | — | — | — | — | **0.00** | **0.00** | **3.50** |

## Case 5: Ca biên q ≥ max(burst) — thoái hóa về FCFS (`sample_normal.csv`, q = 10, cs = 0)
- **Gantt:** `[0-5] P1 → [5-8] P2 → [8-9] P3 → [9-11] P4`
- **CS:** 3 | **Makespan:** 11 | **CPU Util:** 100.00%

| Process | Arrival | Burst | First Run | Completion | Response | Waiting | Turnaround |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| P1 | 0 | 5 | 0 | 5 | 0 | 0 | 5 |
| P2 | 1 | 3 | 5 | 8 | 4 | 4 | 7 |
| P3 | 2 | 1 | 8 | 9 | 6 | 6 | 7 |
| P4 | 4 | 2 | 9 | 11 | 5 | 5 | 7 |
| **Avg** | — | — | — | — | **3.75** | **3.75** | **6.50** |

## Case 6: Ca dữ liệu lỗi (`sample_invalid.csv`)
- **Expected:** Ném lỗi kiểm tra dữ liệu (`CSVValidationError`) và hiển thị thông báo rõ từng dòng lỗi (không crash ứng dụng).