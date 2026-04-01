from __future__ import annotations

from dataclasses import dataclass
from typing import List, Sequence, Tuple

import numpy as np


try:
    from ultralytics import YOLO
except Exception as e:  # pragma: no cover
    YOLO = None  # type: ignore


BBox = Tuple[int, int, int, int]


@dataclass(frozen=True)
class Detection:
    bbox: BBox
    conf: float
    cls_id: int


class VehicleDetector:
    def __init__(
        self,
        model_name: str,
        conf_thres: float,
        iou_thres: float,
        vehicle_class_ids: Sequence[int],
        device: str | None = None,
    ) -> None:
        if YOLO is None:
            raise RuntimeError(
                "Ultralytics is not available. Install dependencies with: pip install -r requirements.txt"
            )
        self.model = YOLO(model_name)
        self.conf_thres = conf_thres
        self.iou_thres = iou_thres
        self.vehicle_class_ids = set(int(x) for x in vehicle_class_ids)
        self.device = device

    def detect(self, frame_bgr: np.ndarray) -> List[Detection]:
        results = self.model.predict(
            source=frame_bgr,
            conf=self.conf_thres,
            iou=self.iou_thres,
            verbose=False,
            device=self.device,
        )
        if not results:
            return []

        r0 = results[0]
        if r0.boxes is None or len(r0.boxes) == 0:
            return []

        xyxy = r0.boxes.xyxy.detach().cpu().numpy()
        confs = r0.boxes.conf.detach().cpu().numpy()
        clss = r0.boxes.cls.detach().cpu().numpy().astype(int)

        dets: List[Detection] = []
        for (x1, y1, x2, y2), c, k in zip(xyxy, confs, clss):
            if int(k) not in self.vehicle_class_ids:
                continue
            dets.append(
                Detection(
                    bbox=(int(x1), int(y1), int(x2), int(y2)),
                    conf=float(c),
                    cls_id=int(k),
                )
            )
        return dets

