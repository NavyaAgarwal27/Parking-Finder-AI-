from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple


Rect = Tuple[int, int, int, int]


def rect_area(r: Rect) -> int:
    x1, y1, x2, y2 = r
    return max(0, x2 - x1) * max(0, y2 - y1)


def intersection_area(a: Rect, b: Rect) -> int:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    x1 = max(ax1, bx1)
    y1 = max(ay1, by1)
    x2 = min(ax2, bx2)
    y2 = min(ay2, by2)
    return max(0, x2 - x1) * max(0, y2 - y1)


def overlap_ratio(slot_rect: Rect, obj_rect: Rect) -> float:
    sa = rect_area(slot_rect)
    if sa <= 0:
        return 0.0
    ia = intersection_area(slot_rect, obj_rect)
    return float(ia) / float(sa)


def slot_is_occupied(
    slot_rect: Rect,
    vehicle_bboxes: Iterable[Rect],
    overlap_ratio_thres: float,
) -> bool:
    for vb in vehicle_bboxes:
        if overlap_ratio(slot_rect, vb) >= overlap_ratio_thres:
            return True
    return False


def compute_occupancy(
    slot_rects: Dict[str, Rect],
    vehicle_bboxes: List[Rect],
    overlap_ratio_thres: float,
) -> Dict[str, bool]:
    status: Dict[str, bool] = {}
    for slot_id, rect in slot_rects.items():
        status[slot_id] = slot_is_occupied(rect, vehicle_bboxes, overlap_ratio_thres)
    return status

