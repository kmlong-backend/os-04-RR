"""Luật kiểm tra đầu vào dùng chung. Thông báo lỗi được hiển thị thẳng lên GUI."""
from source.models import Process, SimulationConfig


class ValidationError(ValueError):
    """Dữ liệu tiến trình hoặc cấu hình không hợp lệ."""


class CsvError(ValueError):
    """Tệp CSV không hợp lệ. line là số dòng trong tệp (dòng tiêu đề là 1)."""

    def __init__(self, line: int, message: str):
        super().__init__(f"Dòng {line}: {message}")
        self.line = line
        self.message = message


def _require_int(value: object, name: str, minimum: int) -> None:
    # type() thay vì isinstance() để không nhận True/False
    if type(value) is not int or value < minimum:
        raise ValidationError(f"{name} phải là số nguyên >= {minimum}, nhận được {value!r}")


def validate_process(process: Process) -> None:
    """Kiểm tra một tiến trình (không kiểm tra trùng PID)."""
    pid = process.pid
    if not isinstance(pid, str) or not pid.strip():
        raise ValidationError("PID không được để trống")
    if ";" in pid:
        raise ValidationError(f"PID {pid!r} không được chứa dấu ';'")
    _require_int(process.arrival_time, f"Arrival Time của {pid}", 0)
    _require_int(process.burst_time, f"Burst Time của {pid}", 1)


def validate_processes(processes: list[Process]) -> None:
    """Kiểm tra cả danh sách, gồm danh sách rỗng và PID trùng."""
    if not processes:
        raise ValidationError("Cần ít nhất 1 tiến trình")
    seen: set[str] = set()
    for process in processes:
        validate_process(process)
        key = process.pid.strip()
        if key in seen:
            raise ValidationError(f"PID bị trùng: {key}")
        seen.add(key)


def validate_config(config: SimulationConfig) -> None:
    _require_int(config.time_quantum, "Time Quantum", 1)
    _require_int(config.context_switch_overhead, "Context Switch Overhead", 0)