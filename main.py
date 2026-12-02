# بيانات العمليات المدمجة (الرقم الأصغر يمثل أولوية أعلى)
processes = [
    {"process_id": "P1", "arrival_time": 0, "burst_time": 1, "priority": 1},
    {"process_id": "P2", "arrival_time": 3, "burst_time": 7, "priority": 4},
    {"process_id": "P3", "arrival_time": 6, "burst_time": 1, "priority": 5},
    {"process_id": "P4", "arrival_time": 7, "burst_time": 1, "priority": 4},
    {"process_id": "P5", "arrival_time": 9, "burst_time": 9, "priority": 2},
    {"process_id": "P6", "arrival_time": 9, "burst_time": 3, "priority": 4},
]

total_processes = len(processes)

# ==========================================
# جدولة الوصول أولاً يُخدم أولاً (FCFS)
# ==========================================
fcfs_processes = sorted(
    [dict(proc) for proc in processes],
    key=lambda proc: proc["arrival_time"]
)

current_time = 0
fcfs_gantt_chart = []

for proc in fcfs_processes:
    # تقديم الساعة إذا كان المعالج خالياً حتى وصول العملية التالية
    if current_time < proc["arrival_time"]:
        fcfs_gantt_chart.append(("IDLE", current_time, proc["arrival_time"]))
        current_time = proc["arrival_time"]

    proc["start_time"] = current_time
    proc["completion_time"] = current_time + proc["burst_time"]
    proc["turnaround_time"] = proc["completion_time"] - proc["arrival_time"]
    proc["waiting_time"] = proc["start_time"] - proc["arrival_time"]
    proc["response_time"] = proc["waiting_time"]

    fcfs_gantt_chart.append((proc["process_id"], proc["start_time"], proc["completion_time"]))
    current_time = proc["completion_time"]

fcfs_avg_waiting = sum(proc["waiting_time"] for proc in fcfs_processes) / total_processes
fcfs_avg_turnaround = sum(proc["turnaround_time"] for proc in fcfs_processes) / total_processes
fcfs_avg_response = sum(proc["response_time"] for proc in fcfs_processes) / total_processes

print("\n=== FCFS ===")
print("Gantt:", " -> ".join([f"[{seg[0]}: {seg[1]}..{seg[2]}]" for seg in fcfs_gantt_chart]))
print(f"{'Proc':<6}{'Arr':<6}{'Burst':<7}{'Prio':<6}{'Start':<7}{'End':<6}{'Wait':<6}{'TAT':<6}{'Resp':<6}")
for proc in fcfs_processes:
    print(
        f"{proc['process_id']:<6}"
        f"{proc['arrival_time']:<6}"
        f"{proc['burst_time']:<7}"
        f"{proc['priority']:<6}"
        f"{proc['start_time']:<7}"
        f"{proc['completion_time']:<6}"
        f"{proc['waiting_time']:<6}"
        f"{proc['turnaround_time']:<6}"
        f"{proc['response_time']:<6}"
    )
print(f"Avg Wait = {fcfs_avg_waiting:.2f} | Avg TAT = {fcfs_avg_turnaround:.2f} | Avg Resp = {fcfs_avg_response:.2f}")

# ==========================================
# جدولة الأولوية غير المقاطعة (Non-Preemptive Priority)
# ==========================================
priority_processes = [dict(proc, completed=False) for proc in processes]
completed_count = 0
current_time = 0
priority_gantt_chart = []
execution_order = []

while completed_count < total_processes:
    # تجميع العمليات غير المكتملة التي وصلت حتى الزمن الحالي
    ready_queue = [
        proc for proc in priority_processes
        if not proc["completed"] and proc["arrival_time"] <= current_time
    ]

    if not ready_queue:
        # الانتقال إلى أقرب زمن وصول للعمليات المتبقية إذا كان المعالج خالياً
        next_arrival_time = min(
            proc["arrival_time"] for proc in priority_processes if not proc["completed"]
        )
        priority_gantt_chart.append(("IDLE", current_time, next_arrival_time))
        current_time = next_arrival_time
    else:
        # اختيار العملية الأعلى أولوية (أصغر رقم)، وعند التساوي يُفضَّل الأسبق وصولاً
        selected_proc = min(
            ready_queue,
            key=lambda proc: (proc["priority"], proc["arrival_time"])
        )
        selected_proc["start_time"] = current_time
        selected_proc["completion_time"] = current_time + selected_proc["burst_time"]
        selected_proc["turnaround_time"] = selected_proc["completion_time"] - selected_proc["arrival_time"]
        selected_proc["waiting_time"] = selected_proc["start_time"] - selected_proc["arrival_time"]
        selected_proc["response_time"] = selected_proc["waiting_time"]
        selected_proc["completed"] = True

        priority_gantt_chart.append((
            selected_proc["process_id"],
            selected_proc["start_time"],
            selected_proc["completion_time"]
        ))
        execution_order.append(selected_proc)
        current_time = selected_proc["completion_time"]
        completed_count += 1

priority_avg_waiting = sum(proc["waiting_time"] for proc in execution_order) / total_processes
priority_avg_turnaround = sum(proc["turnaround_time"] for proc in execution_order) / total_processes
priority_avg_response = sum(proc["response_time"] for proc in execution_order) / total_processes

print("\n=== Priority (Smaller = Higher) ===")
print("Gantt:", " -> ".join([f"[{seg[0]}: {seg[1]}..{seg[2]}]" for seg in priority_gantt_chart]))
print(f"{'Proc':<6}{'Arr':<6}{'Burst':<7}{'Prio':<6}{'Start':<7}{'End':<6}{'Wait':<6}{'TAT':<6}{'Resp':<6}")
for proc in execution_order:
    print(
        f"{proc['process_id']:<6}"
        f"{proc['arrival_time']:<6}"
        f"{proc['burst_time']:<7}"
        f"{proc['priority']:<6}"
        f"{proc['start_time']:<7}"
        f"{proc['completion_time']:<6}"
        f"{proc['waiting_time']:<6}"
        f"{proc['turnaround_time']:<6}"
        f"{proc['response_time']:<6}"
    )
print(f"Avg Wait = {priority_avg_waiting:.2f} | Avg TAT = {priority_avg_turnaround:.2f} | Avg Resp = {priority_avg_response:.2f}")

# ==========================================
# ملخص مقارنة الأداء
# ==========================================
print("\n=== Comparison ===")
print(f"{'Metric':<20}{'FCFS':<12}{'Priority':<12}")
print("-" * 44)
print(f"{'Avg Waiting':<20}{fcfs_avg_waiting:<12.2f}{priority_avg_waiting:<12.2f}")
print(f"{'Avg Turnaround':<20}{fcfs_avg_turnaround:<12.2f}{priority_avg_turnaround:<12.2f}")
print(f"{'Avg Response':<20}{fcfs_avg_response:<12.2f}{priority_avg_response:<12.2f}")
