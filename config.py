from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


Rect = Tuple[int, int, int, int]  # x1, y1, x2, y2


@dataclass(frozen=True)
class AppConfig:
    model_name: str = "yolov8n.pt"
    conf_thres: float = 0.35
    iou_thres_nms: float = 0.45

    vehicle_class_ids: Tuple[int, ...] = (2, 3, 5, 7)  # car, motorcycle, bus, truck (COCO)

    slot_overlap_ratio_thres: float = 0.18

    slot_thickness: int = 2
    text_scale: float = 0.7
    text_thickness: int = 2

    start_slot_id: str = "S1"

    slot_rects: Optional[Dict[str, Rect]] = None
    slot_adjacency: Optional[Dict[str, List[str]]] = None

    frame_resize_width: Optional[int] = 1280


def default_slot_rects() -> Dict[str, Rect]:
    rects: Dict[str, Rect] = {}
    start_x, start_y = 60, 80
    w, h = 95, 160
    gap_x, gap_y = 18, 18
    rows, cols = 3, 6

    idx = 1
    for r in range(rows):
        for c in range(cols):
            x1 = start_x + c * (w + gap_x)
            y1 = start_y + r * (h + gap_y)
            x2 = x1 + w
            y2 = y1 + h
            rects[f"S{idx}"] = (x1, y1, x2, y2)
            idx += 1
    return rects


def grid_adjacency_from_rects(rects: Dict[str, Rect]) -> Dict[str, List[str]]:
    items = sorted(rects.items(), key=lambda kv: int(kv[0][1:]) if kv[0][1:].isdigit() else kv[0])
    centers: Dict[str, Tuple[float, float]] = {}
    for sid, (x1, y1, x2, y2) in items:
        centers[sid] = ((x1 + x2) / 2.0, (y1 + y2) / 2.0)

    xs = sorted({round(cx, 1) for cx, _ in centers.values()})
    ys = sorted({round(cy, 1) for _, cy in centers.values()})

    def nearest_index(val: float, axis: List[float]) -> int:
        return min(range(len(axis)), key=lambda i: abs(axis[i] - val))

    grid_pos: Dict[str, Tuple[int, int]] = {}
    for sid, (cx, cy) in centers.items():
        grid_pos[sid] = (nearest_index(round(cx, 1), xs), nearest_index(round(cy, 1), ys))

    inv: Dict[Tuple[int, int], str] = {pos: sid for sid, pos in grid_pos.items()}

    adjacency: Dict[str, List[str]] = {sid: [] for sid in rects.keys()}
    for sid, (gx, gy) in grid_pos.items():
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = inv.get((gx + dx, gy + dy))
            if nb is not None:
                adjacency[sid].append(nb)
    return adjacency


def build_config() -> AppConfig:
    cfg = AppConfig()
    rects = cfg.slot_rects or default_slot_rects()
    adjacency = cfg.slot_adjacency or grid_adjacency_from_rects(rects)
    return AppConfig(
        model_name=cfg.model_name,
        conf_thres=cfg.conf_thres,
        iou_thres_nms=cfg.iou_thres_nms,
        vehicle_class_ids=cfg.vehicle_class_ids,
        slot_overlap_ratio_thres=cfg.slot_overlap_ratio_thres,
        slot_thickness=cfg.slot_thickness,
        text_scale=cfg.text_scale,
        text_thickness=cfg.text_thickness,
        start_slot_id=cfg.start_slot_id,
        slot_rects=rects,
        slot_adjacency=adjacency,
        frame_resize_width=cfg.frame_resize_width,
    )

