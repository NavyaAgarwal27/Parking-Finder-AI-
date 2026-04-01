# Smart Parking Finder

Detect available parking slots in a parking-lot video/webcam feed using YOLOv8, mark each slot as **EMPTY** or **OCCUPIED**, and recommend the **nearest available** slot using **BFS** on a slot-graph.

## Features
- Video file or webcam input
- YOLOv8 (Ultralytics) vehicle detection (car/motorcycle/bus/truck)
- Predefined parking slot rectangles (dummy coordinates included)
- Slot occupancy via bounding-box overlap ratio
- BFS nearest-empty-slot recommendation
- Visual overlay:
  - Green slot = empty
  - Red slot = occupied
  - Yellow slot = nearest recommended empty slot
- On-screen HUD: available count, nearest slot ID, FPS
- Press `q` to quit

## Project Structure
```
smart_parking_finder/
│── main.py
│── detector.py
│── slots.py
│── occupancy.py
│── pathfinder.py
│── display.py
│── config.py
│── requirements.txt
│── README.md
```

## Setup (Python 3.9+)
From the `smart_parking_finder` folder:

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

The first run will download `yolov8n.pt` automatically (Ultralytics model weights).

## How to Run
Webcam (default camera):
```bash
python main.py --webcam
```

Video file:
```bash
python main.py --video "path/to/parking_lot.mp4"
```

Optional:
- Draw detected vehicle boxes:
```bash
python main.py --webcam --draw-vehicles
```
- Force CPU:
```bash
python main.py --webcam --device cpu
```

## Sample Output (What you’ll see)
- Rectangles over each parking slot:
  - **Green** = slot is empty
  - **Red** = slot is occupied (vehicle overlaps the slot enough)
  - **Yellow** = nearest recommended empty slot from the BFS start node
- Top-left HUD:
  - `Available: X/Y`
  - `Nearest: S<number>` (or `None`)
  - `FPS: <value>`

## How it Works (Architecture)
- `detector.py` loads YOLOv8 and returns vehicle bounding boxes.
- `config.py` defines:
  - model thresholds
  - dummy slot rectangles (`S1`, `S2`, ...)
  - a slot graph (adjacency list) derived from slot positions
  - BFS start node (`start_slot_id`)
- `occupancy.py` marks a slot as occupied if:
  - `intersection_area(slot, vehicle_bbox) / area(slot) >= threshold`
- `pathfinder.py` runs **BFS** from `start_slot_id` across the slot graph and returns the first empty slot encountered.
- `display.py` draws:
  - colored slot boxes
  - HUD (available count, nearest slot, FPS)
- `main.py` ties everything together and processes frames in a loop.

## Customizing Parking Slot Coordinates
Update the slot rectangles in `config.py`:
- Replace `default_slot_rects()` with your real camera’s parking-slot rectangles.
- Keep IDs like `S1`, `S2`, ... (or any strings), but ensure graph adjacency matches.

## Notes
- Dummy slot coordinates are included for a quick demo. For real lots, calibrate slot rectangles to your camera view.
- YOLOv8 runs best with a GPU, but CPU works for demos on smaller resolutions.

