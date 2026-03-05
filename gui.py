import tkinter as tk
from tkinter import ttk, messagebox
from typing import List

from models import Process
from algorithms import (
  fcfs,
  sjf,
  srtf,
  priority_nonpreemptive,
  priority_preemptive,
  round_robin,
)
from gantt_exporter import gantt_colors


ALGORITHMS = [
  ("FCFS", lambda p, q: fcfs(p)),
  ("SJF", lambda p, q: sjf(p)),
  ("SRTF", lambda p, q: srtf(p)),
  ("Priority (NP)", lambda p, q: priority_nonpreemptive(p)),
  ("Priority (P)", lambda p, q: priority_preemptive(p)),
  ("Round Robin", lambda p, q: round_robin(p, q)),
]


class CPUSchedulerApp(tk.Tk):

  def __init__(self):
    super().__init__()
    self.title("CPU Scheduling – Algorithm Comparison")
    self.geometry("1200x820")
    self.minsize(1200, 820)

    self.processes: List[Process] = []
    self.pid_counter = 1
    self._editing_pid = None

    self._build_ui()

  # -------------------------------------------------
  # UI
  # -------------------------------------------------
  def _build_ui(self):
    # -------- Inputs --------
    inputs = ttk.Frame(self)
    inputs.pack(fill="x", padx=8, pady=6)

    labels = ["Arrival", "Burst", "Priority"]
    for i, t in enumerate(labels):
      ttk.Label(inputs, text=t).grid(row=0, column=i * 2)

    self.arrival_var = tk.StringVar(value="0")
    self.burst_var = tk.StringVar(value="1")
    self.priority_var = tk.StringVar(value="0")
    self.quantum_var = tk.StringVar(value="2")

    ttk.Entry(inputs, textvariable=self.arrival_var, width=6).grid(row=0, column=1)
    ttk.Entry(inputs, textvariable=self.burst_var, width=6).grid(row=0, column=3)
    ttk.Entry(inputs, textvariable=self.priority_var, width=6).grid(row=0, column=5)
    # ttk.Entry(inputs, textvariable=self.quantum_var, width=6).grid(row=0, column=7)

    ttk.Button(inputs, text="Add Process", command=self.add_process).grid(row=0, column=8, padx=6)
    ttk.Button(inputs, text="Update Process", command=self.update_process).grid(row=0, column=9, padx=6)
    ttk.Button(inputs, text="Remove Selected", command=self.remove_selected).grid(row=0, column=10, padx=6)
    ttk.Button(inputs, text="Reset All", command=self.reset_all).grid(row=0, column=11, padx=6)
    # ttk.Button(inputs, text="Run Simulation", command=self.run_all).grid(row=0, column=12, padx=6)

    # -------- Middle --------
    middle = ttk.Frame(self)
    middle.pack(fill="x", padx=8)

    # Process list
    left = ttk.LabelFrame(middle, text="Process List")
    left.pack(side="left", fill="y", padx=(0, 8))

    self.tree = ttk.Treeview(
      left,
      columns=("pid", "arrival", "burst", "priority"),
      show="headings",
      height=10,
    )
    for c in ("pid", "arrival", "burst", "priority"):
      self.tree.heading(c, text=c.capitalize())
      self.tree.column(c, width=80, anchor="center")
    self.tree.pack()
    self.tree.bind("<Double-1>", self.on_double_click)

    # ---- Simulation Controls (below process list) ----
    control_frame = ttk.Frame(left)
    control_frame.pack(fill="x", pady=(10, 4))

    ttk.Label(control_frame, text="Time Quantum:").grid(row=0, column=0, sticky="w")
    ttk.Entry(
      control_frame,
      textvariable=self.quantum_var,
      width=6
    ).grid(row=0, column=1, sticky="w", padx=(4, 0))

    ttk.Button(
      control_frame,
      text="Run Simulation",
      command=self.run_all
    ).grid(row=1, column=0, columnspan=2, pady=(8, 0), sticky="ew")


    # Gantt area
    right = ttk.LabelFrame(middle, text="Gantt Charts")
    right.pack(side="left", fill="both", expand=True)

    self.gantt_canvases = []
    for name, _ in ALGORITHMS:
      row = ttk.Frame(right)
      row.pack(fill="x", pady=2)

      ttk.Label(row, text=name, width=18).pack(side="left")
      canvas = tk.Canvas(row, height=55, bg="white")
      canvas.pack(side="left", fill="x", expand=True)
      self.gantt_canvases.append(canvas)

    # -------- Bottom --------
    bottom = ttk.Frame(self)
    bottom.pack(fill="x", padx=8, pady=6)

    self.tat_canvas = tk.Canvas(bottom, height=240, bg="white")
    self.wt_canvas = tk.Canvas(bottom, height=240, bg="white")
    self.tat_canvas.pack(side="left", fill="x", expand=True, padx=4)
    self.wt_canvas.pack(side="left", fill="x", expand=True, padx=4)

    self.verdict = ttk.Label(self, text="Verdict: -", font=("Segoe UI", 10, "bold"))
    self.verdict.pack(anchor="w", padx=8)

  # -------------------------------------------------
  # Process management
  # -------------------------------------------------
  def add_process(self):
    try:
      arrival = int(self.arrival_var.get())
      burst = int(self.burst_var.get())
      priority = int(self.priority_var.get())
      if arrival < 0 or burst <= 0:
        raise ValueError
    except Exception:
      messagebox.showerror("Invalid Input", "Arrival ≥ 0, Burst > 0.")
      return

    p = Process(self.pid_counter, burst, arrival, priority)
    self.processes.append(p)
    self.tree.insert("", "end", iid=str(p.pid), values=(p.pid, arrival, burst, priority))
    self.pid_counter += 1

  def on_double_click(self, event):
    item = self.tree.identify_row(event.y)
    if not item:
      return
    pid, arr, bur, pri = self.tree.item(item, "values")
    self.arrival_var.set(arr)
    self.burst_var.set(bur)
    self.priority_var.set(pri)
    self._editing_pid = int(pid)

  def update_process(self):
    if self._editing_pid is None:
      return
    try:
      arrival = int(self.arrival_var.get())
      burst = int(self.burst_var.get())
      priority = int(self.priority_var.get())
      if arrival < 0 or burst <= 0:
        raise ValueError
    except Exception:
      messagebox.showerror("Invalid Input", "Arrival ≥ 0, Burst > 0.")
      return

    for p in self.processes:
      if p.pid == self._editing_pid:
        p.arrival = arrival
        p.burst = burst
        p.priority = priority

    self.tree.item(
      str(self._editing_pid),
      values=(self._editing_pid, arrival, burst, priority),
    )
    self._editing_pid = None

  def remove_selected(self):
    for iid in self.tree.selection():
      pid = int(iid)
      self.tree.delete(iid)
      self.processes = [p for p in self.processes if p.pid != pid]

  def reset_all(self):
    self.tree.delete(*self.tree.get_children())
    self.processes.clear()
    self.pid_counter = 1
    self.clear_outputs()

  # -------------------------------------------------
  # Simulation
  # -------------------------------------------------
  def run_all(self):
    if not self.processes:
      return

    try:
      quantum = max(1, int(self.quantum_var.get()))
    except Exception:
      quantum = 2

    results = []

    for c in self.gantt_canvases:
      c.delete("all")

    for i, (name, func) in enumerate(ALGORITHMS):
      procs = [Process(p.pid, p.burst, p.arrival, p.priority) for p in self.processes]
      timeline, stats = func(procs, quantum)

      avg_wt = sum(s["waiting"] for s in stats.values()) / len(stats)
      avg_tat = sum(s["turnaround"] for s in stats.values()) / len(stats)

      results.append((name, avg_wt, avg_tat))
      self.draw_gantt(self.gantt_canvases[i], timeline)

    self.draw_bar_chart(self.tat_canvas, results, 2, "Average Turnaround Time")
    self.draw_bar_chart(self.wt_canvas, results, 1, "Average Waiting Time")

    best = min(results, key=lambda x: (x[1], x[2]))
    self.verdict.config(
      text=f"Conclusion: {best[0]} is most efficient (Avg WT = {best[1]:.2f})"
    )

  # -------------------------------------------------
  # Drawing
  # -------------------------------------------------
  def clear_outputs(self):
    for c in self.gantt_canvases:
      c.delete("all")
    self.tat_canvas.delete("all")
    self.wt_canvas.delete("all")
    self.verdict.config(text="Conclusion: -")

  def draw_gantt(self, canvas, timeline):
    if not timeline:
      return

    w = canvas.winfo_width()
    if w <= 1:
      self.after(50, lambda: self.draw_gantt(canvas, timeline))
      return

    start = min(s.start for s in timeline)
    end = max(s.end for s in timeline)
    span = end - start or 1

    margin = 10
    usable = w - 2 * margin

    for seg in timeline:
      l = margin + ((seg.start - start) / span) * usable
      r = margin + ((seg.end - start) / span) * usable
      col = gantt_colors[(seg.pid - 1) % len(gantt_colors)]

      canvas.create_rectangle(l, 10, r, 30, fill=col, outline="black")
      canvas.create_text((l + r) / 2, 20, text=f"P{seg.pid}", fill="white")
      canvas.create_text(l, 36, text=str(seg.start), anchor="n")

    canvas.create_text(margin + usable, 36, text=str(end), anchor="n")

  def draw_bar_chart(self, canvas, results, idx, title):
    canvas.delete("all")

    w = canvas.winfo_width()
    h = canvas.winfo_height()

    # Layout constants
    top_margin = 50      # space for title
    bottom_margin = 40
    left_margin = 40
    right_margin = 180   # space for legend

    usable_h = h - top_margin - bottom_margin
    usable_w = w - left_margin - right_margin

    max_val = max(r[idx] for r in results)
    scale = usable_h / max_val if max_val else 1

    # ---- Title (shifted upward, no overlap) ----
    canvas.create_text(
      w // 2, 18,
      text=title,
      font=("Segoe UI", 10, "bold")
    )

    bar_w = 28
    gap = 22

    # ---- Bars with exact numeric labels ----
    for i, r in enumerate(results):
      x = left_margin + i * (bar_w + gap)
      bar_h = r[idx] * scale

      y_top = top_margin + (usable_h - bar_h)
      y_bottom = top_margin + usable_h

      canvas.create_rectangle(
        x, y_top,
        x + bar_w, y_bottom,
        fill=gantt_colors[i],
        outline="black"
      )

      # Numeric value on top of bar
      canvas.create_text(
        x + bar_w / 2,
        y_top - 6,
        text=f"{r[idx]:.2f}",
        anchor="s",
        font=("Segoe UI", 8)
      )

    # ---- Legend ----
    legend_x = w - right_margin + 20
    legend_y = top_margin

    for i, r in enumerate(results):
      canvas.create_rectangle(
        legend_x,
        legend_y + i * 18,
        legend_x + 14,
        legend_y + 14 + i * 18,
        fill=gantt_colors[i],
        outline="black"
      )
      canvas.create_text(
        legend_x + 20,
        legend_y + 7 + i * 18,
        text=r[0],
        anchor="w",
        font=("Segoe UI", 9)
      )

