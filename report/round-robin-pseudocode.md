ALGORITHM RoundRobin(
    processes,
    quantum,
    context_switch_cost = 1
)

INPUT:
    processes: List of Processes
    quantum: Time Quantum
    context_switch_cost: Context Switch Overhead

OUTPUT:
    Gantt Chart
    Process Results
    Ready Queue Trace
    Context Switch Count

BEGIN
    Sort processes by Arrival Time

    current_time = 0
    ready_queue = empty Queue
    completed = 0
    previous_process = NULL

    WHILE completed < number_of_processes:

        Add all processes that have arrived
        into ready_queue

        IF ready_queue is empty:
            Record CPU Idle
            Move current_time to next arrival time
            previous_process = NULL
            CONTINUE

        current_process = dequeue(ready_queue)

        IF previous_process != NULL
           AND previous_process != current_process:

            context_switch_count += 1

            Record Context Switch

            current_time += context_switch_cost

            Add all newly arrived processes
            into ready_queue

        IF current_process has never run:
            Record first_start_time = current_time

        execution_time = MIN(
            quantum,
            remaining_burst_time
        )

        start_time = current_time

        Run current_process for execution_time

        current_time += execution_time

        remaining_burst_time -= execution_time

        Record Gantt Chart

        Add all newly arrived processes
        into ready_queue

        IF remaining_burst_time == 0:

            Record completion_time = current_time

            completed += 1

        ELSE:

            enqueue current_process

        Record Ready Queue Trace

        previous_process = current_process

    END WHILE

    Calculate performance metrics

    RETURN results

END