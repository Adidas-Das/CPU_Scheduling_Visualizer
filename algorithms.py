from typing import List, Dict, Tuple
from models import Process, Segment


def fcfs(procs: List[Process]) -> Tuple[List[Segment], Dict[int, dict]]:
  procs_sorted = sorted(procs, key=lambda p: (p.arrival, p.pid))
  time_now = 0
  timeline: List[Segment] = []
  stats: Dict[int, dict] = {}

  for p in procs_sorted:
    if time_now < p.arrival:
      time_now = p.arrival
    start = time_now
    end = start + p.burst
    timeline.append(Segment(p.pid, start, end))
    stats[p.pid] = {
      "arrival": p.arrival,
      "burst": p.burst,
      "completion": end,
      "priority": p.priority,
    }
    time_now = end

  for _, s in stats.items():
    s["turnaround"] = s["completion"] - s["arrival"]
    s["waiting"] = s["turnaround"] - s["burst"]

  return timeline, stats


def sjf(procs: List[Process]) -> Tuple[List[Segment], Dict[int, dict]]:
  procs_cp = [Process(p.pid, p.burst, p.arrival, p.priority) for p in procs]
  n = len(procs_cp)
  completed = set()
  timeline: List[Segment] = []
  stats: Dict[int, dict] = {}
  time_now = 0

  while len(completed) < n:
    available = [p for p in procs_cp if p.arrival <= time_now and p.pid not in completed]
    if not available:
      time_now = min(p.arrival for p in procs_cp if p.pid not in completed)
      continue

    # pick shortest burst, tie-break arrival then pid
    nextp = min(available, key=lambda x: (x.burst, x.arrival, x.pid))
    start = time_now
    end = start + nextp.burst
    timeline.append(Segment(nextp.pid, start, end))
    stats[nextp.pid] = {
      "arrival": nextp.arrival,
      "burst": nextp.burst,
      "completion": end,
      "priority": nextp.priority,
    }
    completed.add(nextp.pid)
    time_now = end

  for _, s in stats.items():
    s["turnaround"] = s["completion"] - s["arrival"]
    s["waiting"] = s["turnaround"] - s["burst"]

  return timeline, stats


def srtf(procs: List[Process]) -> Tuple[List[Segment], Dict[int, dict]]:
  procs_cp = [
    {
      "pid": p.pid,
      "arrival": p.arrival,
      "burst": p.burst,
      "rem": p.burst,
      "priority": p.priority,
    } for p in procs
  ]
  time_now = 0
  timeline: List[Segment] = []
  completed = 0
  last_pid = None
  n = len(procs_cp)

  while completed < n:
    available = [p for p in procs_cp if p["arrival"] <= time_now and p["rem"] > 0]
    if not available:
      future = [p["arrival"] for p in procs_cp if p["rem"] > 0]
      if not future:
        break
      time_now = min(future)
      last_pid = None
      continue

    cur = min(available, key=lambda x: (x["rem"], x["arrival"], x["pid"]))
    if last_pid != cur["pid"]:
      timeline.append(Segment(cur["pid"], time_now, time_now + 1))
    else:
      timeline[-1].end = time_now + 1

    cur["rem"] -= 1
    time_now += 1
    if cur["rem"] == 0:
      cur["completion"] = time_now
      completed += 1

    last_pid = cur["pid"]

  stats: Dict[int, dict] = {}
  for p in procs_cp:
    comp = p.get("completion", time_now)
    stats[p["pid"]] = {
      "arrival": p["arrival"],
      "burst": p["burst"],
      "completion": comp,
      "priority": p["priority"],
    }

  for _, s in stats.items():
    s["turnaround"] = s["completion"] - s["arrival"]
    s["waiting"] = s["turnaround"] - s["burst"]

  return timeline, stats


def priority_nonpreemptive(procs: List[Process]) -> Tuple[List[Segment], Dict[int, dict]]:
  procs_cp = [Process(p.pid, p.burst, p.arrival, p.priority) for p in procs]
  n = len(procs_cp)
  completed = set()
  timeline: List[Segment] = []
  stats: Dict[int, dict] = {}
  time_now = 0

  while len(completed) < n:
    available = [p for p in procs_cp if p.arrival <= time_now and p.pid not in completed]
    if not available:
      time_now = min(p.arrival for p in procs_cp if p.pid not in completed)
      continue

    # lower number = higher priority
    nextp = min(available, key=lambda x: (x.priority, x.arrival, x.pid))
    start = time_now
    end = start + nextp.burst
    timeline.append(Segment(nextp.pid, start, end))
    stats[nextp.pid] = {
      "arrival": nextp.arrival,
      "burst": nextp.burst,
      "completion": end,
      "priority": nextp.priority,
    }
    completed.add(nextp.pid)
    time_now = end

  for _, s in stats.items():
    s["turnaround"] = s["completion"] - s["arrival"]
    s["waiting"] = s["turnaround"] - s["burst"]

  return timeline, stats


def priority_preemptive(procs: List[Process]) -> Tuple[List[Segment], Dict[int, dict]]:
  procs_cp = [
    {
      "pid": p.pid,
      "arrival": p.arrival,
      "burst": p.burst,
      "rem": p.burst,
      "priority": p.priority,
    } 
    for p in procs
  ]
  time_now = 0
  timeline: List[Segment] = []
  completed = 0
  last_pid = None
  n = len(procs_cp)

  while completed < n:
    available = [p for p in procs_cp if p["arrival"] <= time_now and p["rem"] > 0]
    if not available:
      future = [p["arrival"] for p in procs_cp if p["rem"] > 0]
      if not future:
        break
      time_now = min(future)
      last_pid = None
      continue

    cur = min(available, key=lambda x: (x["priority"], x["arrival"], x["pid"]))
    if last_pid != cur["pid"]:
      timeline.append(Segment(cur["pid"], time_now, time_now + 1))
    else:
      timeline[-1].end = time_now + 1

    cur["rem"] -= 1
    time_now += 1
    if cur["rem"] == 0:
      cur["completion"] = time_now
      completed += 1

    last_pid = cur["pid"]

  stats: Dict[int, dict] = {}
  for p in procs_cp:
    comp = p.get("completion", time_now)
    stats[p["pid"]] = {
      "arrival": p["arrival"],
      "burst": p["burst"],
      "completion": comp,
      "priority": p["priority"],
    }

  for _, s in stats.items():
    s["turnaround"] = s["completion"] - s["arrival"]
    s["waiting"] = s["turnaround"] - s["burst"]

  return timeline, stats


def round_robin(procs: List[Process], quantum: int) -> Tuple[List[Segment], Dict[int, dict]]:
  procs_cp = [
    {
      "pid": p.pid,
      "arrival": p.arrival,
      "burst": p.burst,
      "rem": p.burst,
      "priority": p.priority,
    }
    for p in procs
  ]
  timeline: List[Segment] = []
  time_now = 0
  queue: List[int] = []
  n = len(procs_cp)
  pid_map = {p["pid"]: p for p in procs_cp}

  # enqueue those arrived at 0
  for p in procs_cp:
    if p["arrival"] <= time_now:
      queue.append(p["pid"])

  # if none arrived at 0, jump to first arrival
  if not queue:
    next_arr = min(procs_cp, key=lambda x: x["arrival"])
    time_now = next_arr["arrival"]
    for p in procs_cp:
      if p["arrival"] <= time_now:
        queue.append(p["pid"])

  while any(p["rem"] > 0 for p in procs_cp):
    if not queue:
      future = [p["arrival"] for p in procs_cp if p["rem"] > 0]
      if not future:
        break
      time_now = min(future)
      for p in procs_cp:
        if (
          p["arrival"] <= time_now
          and p["rem"] > 0
          and p["pid"] not in queue
        ):
          queue.append(p["pid"])
      continue

    cur_pid = queue.pop(0)
    cur = pid_map[cur_pid]
    if cur["rem"] <= 0:
      continue

    exec_time = min(quantum, cur["rem"])

    if timeline and timeline[-1].pid == cur_pid and timeline[-1].end == time_now:
      timeline[-1].end = time_now + exec_time
    else:
      timeline.append(Segment(cur_pid, time_now, time_now + exec_time))

    cur["rem"] -= exec_time
    time_now += exec_time

    # enqueue newly arrived processes
    for p in procs_cp:
      if (
        p["arrival"] <= time_now
        and p["rem"] > 0
        and p["pid"] not in queue
        and p["pid"] != cur_pid
      ):
        queue.append(p["pid"])

    # if current still needs CPU, add to back
    if cur["rem"] > 0:
      queue.append(cur_pid)

  stats: Dict[int, dict] = {}
  for p in procs_cp:
    comp = 0
    for seg in timeline:
      if seg.pid == p["pid"]:
        comp = max(comp, seg.end)
    stats[p["pid"]] = {
      "arrival": p["arrival"],
      "burst": p["burst"],
      "completion": comp,
      "priority": p["priority"],
    }

  for _, s in stats.items():
    s["turnaround"] = s["completion"] - s["arrival"]
    s["waiting"] = s["turnaround"] - s["burst"]

  return timeline, stats
