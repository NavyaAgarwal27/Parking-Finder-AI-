from __future__ import annotations

import argparse
import time
from typing import List, Optional, Tuple

import cv2

from config import build_config
from detector import VehicleDetector
from occupancy import compute_occupancy
from pathfinder import bfs_nearest_empty_slot
from display import render_frame


Rect = Tuple[int, int, int, int]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="Smart Parking Finder")
    src = p.add_mutually_exclusive_group(required=False)
    src.add_argument("--webcam", action="store_true", help="Use default webcam (device 0)")
    src.add_argument("--video", type=str, default=None, help="Path to a video file")
    p.add_argument("--device", type=str, default=None, help="Ultralytics device, e.g. 'cpu', '0'")
    p.add_argument("--draw-vehicles", action="store_true", help="Draw detected vehicle boxes")
    return p.parse_args()


def open_capture(args: argparse.Namespace) -> cv2.VideoCapture:
    if args.video:
        cap = cv2.VideoCapture(args.video)
    else:
        cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Could not open video source.")
    return cap


def resize_frame_if_needed(frame, target_w: Optional[int]):
    if target_w is None:
        return frame
    h, w = frame.shape[:2]
    if w <= target_w:
        return frame
    scale = target_w / float(w)
    nh = int(h * scale)
    return cv2.resize(frame, (target_w, nh), interpolation=cv2.INTER_AREA)


def main() -> None:
    args = parse_args()
    cfg = build_config()

    cap = open_capture(args)
    detector = VehicleDetector(
        model_name=cfg.model_name,
        conf_thres=cfg.conf_thres,
        iou_thres=cfg.iou_thres_nms,
        vehicle_class_ids=cfg.vehicle_class_ids,
        device=args.device,
    )

    slot_rects = cfg.slot_rects or {}
    adjacency = cfg.slot_adjacency or {}
    start_id = cfg.start_slot_id

    prev_t = time.perf_counter()
    fps_smooth = 0.0

    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            break

        frame = resize_frame_if_needed(frame, cfg.frame_resize_width)

        t0 = time.perf_counter()
        dets = detector.detect(frame)
        vehicle_bboxes: List[Rect] = [d.bbox for d in dets]

        occupied_by_id = compute_occupancy(
            slot_rects=slot_rects,
            vehicle_bboxes=vehicle_bboxes,
            overlap_ratio_thres=cfg.slot_overlap_ratio_thres,
        )

        nearest = bfs_nearest_empty_slot(
            adjacency=adjacency,
            occupied_by_id=occupied_by_id,
            start_slot_id=start_id,
        )

        t1 = time.perf_counter()
        dt = max(1e-6, (t1 - prev_t))
        inst_fps = 1.0 / dt
        fps_smooth = inst_fps if fps_smooth <= 0 else (0.85 * fps_smooth + 0.15 * inst_fps)
        prev_t = t1

        render_frame(
            frame=frame,
            slot_rects=slot_rects,
            occupied_by_id=occupied_by_id,
            nearest_slot_id=nearest,
            fps=fps_smooth,
            slot_thickness=cfg.slot_thickness,
            text_scale=cfg.text_scale,
            text_thickness=cfg.text_thickness,
            draw_vehicle_boxes=bool(args.draw_vehicles),
            vehicle_bboxes=vehicle_bboxes,
        )

        cv2.imshow("Smart Parking Finder", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

