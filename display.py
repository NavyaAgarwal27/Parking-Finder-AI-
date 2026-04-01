from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import cv2

from slots import draw_all_slots


Rect = Tuple[int, int, int, int]


def draw_detections(
    frame,
    bboxes: List[Rect],
    color_bgr: Tuple[int, int, int] = (255, 200, 0),
    thickness: int = 2,
) -> None:
    for (x1, y1, x2, y2) in bboxes:
        cv2.rectangle(frame, (x1, y1), (x2, y2), color_bgr, thickness)


def overlay_hud(
    frame,
    available_count: int,
    total_slots: int,
    nearest_slot_id: Optional[str],
    fps: float,
) -> None:
    h, w = frame.shape[:2]
    text1 = f"Available: {available_count}/{total_slots}"
    text2 = f"Nearest: {nearest_slot_id if nearest_slot_id is not None else 'None'}"
    text3 = f"FPS: {fps:.1f}"

    pad = 10
    x, y = pad, pad + 25
    cv2.putText(frame, text1, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (240, 240, 240), 2, cv2.LINE_AA)
    cv2.putText(frame, text2, (x, y + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (240, 240, 240), 2, cv2.LINE_AA)
    cv2.putText(frame, text3, (x, y + 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (240, 240, 240), 2, cv2.LINE_AA)


def render_frame(
    frame,
    slot_rects: Dict[str, Rect],
    occupied_by_id: Dict[str, bool],
    nearest_slot_id: Optional[str],
    fps: float,
    slot_thickness: int,
    text_scale: float,
    text_thickness: int,
    draw_vehicle_boxes: bool = False,
    vehicle_bboxes: Optional[List[Rect]] = None,
) -> None:
    colors: Dict[str, Tuple[int, int, int]] = {}
    for sid, occ in occupied_by_id.items():
        colors[sid] = (0, 0, 255) if occ else (0, 255, 0)
    if nearest_slot_id is not None:
        colors[nearest_slot_id] = (0, 255, 255)

    draw_all_slots(
        frame=frame,
        slot_rects=slot_rects,
        colors_by_id=colors,
        thickness=slot_thickness,
        text_scale=text_scale,
        text_thickness=text_thickness,
    )

    if draw_vehicle_boxes and vehicle_bboxes is not None:
        draw_detections(frame, vehicle_bboxes)

    available = sum(1 for v in occupied_by_id.values() if not v)
    overlay_hud(
        frame=frame,
        available_count=available,
        total_slots=len(slot_rects),
        nearest_slot_id=nearest_slot_id,
        fps=fps,
    )

