from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

import cv2


Rect = Tuple[int, int, int, int]


@dataclass(frozen=True)
class ParkingSlot:
    slot_id: str
    rect: Rect


def slots_from_rects(slot_rects: Dict[str, Rect]) -> List[ParkingSlot]:
    return [ParkingSlot(slot_id=k, rect=v) for k, v in slot_rects.items()]


def draw_slot_box(
    frame,
    rect: Rect,
    color_bgr: Tuple[int, int, int],
    thickness: int,
    slot_id: str | None = None,
    text_scale: float = 0.6,
    text_thickness: int = 2,
) -> None:
    x1, y1, x2, y2 = rect
    cv2.rectangle(frame, (x1, y1), (x2, y2), color_bgr, thickness)
    if slot_id is not None:
        cv2.putText(
            frame,
            slot_id,
            (x1 + 5, y1 + 22),
            cv2.FONT_HERSHEY_SIMPLEX,
            text_scale,
            color_bgr,
            text_thickness,
            cv2.LINE_AA,
        )


def draw_all_slots(
    frame,
    slot_rects: Dict[str, Rect],
    colors_by_id: Dict[str, Tuple[int, int, int]],
    thickness: int,
    text_scale: float,
    text_thickness: int,
) -> None:
    for slot_id, rect in slot_rects.items():
        color = colors_by_id.get(slot_id, (255, 255, 255))
        draw_slot_box(
            frame=frame,
            rect=rect,
            color_bgr=color,
            thickness=thickness,
            slot_id=slot_id,
            text_scale=text_scale,
            text_thickness=text_thickness,
        )

