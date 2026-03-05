from typing import List
from models import Segment

gantt_colors = [
    "#4c72b0",
    "#55a868",
    "#c44e52",
    "#8172b2",
    "#ccb974",
    "#64b5cd",
    "#e377c2",
    "#7f7f7f",
    "#8c564b",
    "#2ca02c",
  ]

def export_gantt_to_png(
  timeline: List[Segment],
  filepath: str,
  img_w: int = 1200,
  img_h: int = 300,
) -> None:
  """
  Create a PNG Gantt chart from the given timeline and save it to filepath.

  Raises RuntimeError if Pillow (PIL) is not installed.
  """
  try:
    from PIL import Image, ImageDraw
  except ImportError as e:
    raise RuntimeError(
      "Pillow (PIL) is required to export the Gantt chart. "
      "Install it via: pip install pillow"
    ) from e

  if not timeline:
    raise ValueError("Timeline is empty; nothing to export.")

  start = min(seg.start for seg in timeline)
  end = max(seg.end for seg in timeline)
  span = max(1, end - start)

  margin = 32
  usable_w = img_w - 2 * margin
  y = 40
  bar_h = 80

  img = Image.new("RGB", (img_w, img_h), "white")
  draw = ImageDraw.Draw(img)

  for seg in timeline:
    left = margin + ((seg.start - start) / span) * usable_w
    right = margin + ((seg.end - start) / span) * usable_w
    color = gantt_colors[(seg.pid - 1) % len(gantt_colors)]
    draw.rectangle([left, y, right, y + bar_h], fill=color, outline="black")
    mid = (left + right) / 2
    draw.text((mid - 10, y + bar_h / 2 - 8), f"P{seg.pid}", fill="white")

  for t in range(start, end + 1):
    x = margin + ((t - start) / span) * usable_w
    draw.text((x - 6, y + bar_h + 6), str(t), fill="black")

  img.save(filepath)
