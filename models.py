from dataclasses import dataclass


@dataclass
class Process:
  pid: int
  burst: int
  arrival: int = 0
  priority: int = 0


@dataclass
class Segment:
  pid: int
  start: int
  end: int
