"""Kiểu dữ liệu dùng chung giữa GUI, CSV và thuật toán. Sửa file này phải báo nhóm trưởng."""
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
    pid: str | None  # chỉ có khi kind = PROCESS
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
    ready_queue: tuple[str, ...]  # trạng thái SAU sự kiện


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
    cpu_utilization: float  # phần trăm, 0–100


@dataclass(frozen=True)
class SimulationResult:
    config: SimulationConfig
    gantt: tuple[GanttEntry, ...]
    trace: tuple[QueueTrace, ...]
    processes: tuple[ProcessResult, ...]  # theo thứ tự đầu vào
    summary: Summary