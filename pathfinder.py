from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, List, Optional, Set, Tuple


def bfs_nearest_empty_slot(
    adjacency: Dict[str, List[str]],
    occupied_by_id: Dict[str, bool],
    start_slot_id: str,
) -> Optional[str]:
    if start_slot_id not in adjacency:
        nodes = list(adjacency.keys())
        if not nodes:
            return None
        start_slot_id = nodes[0]

    visited: Set[str] = set()
    q: Deque[str] = deque([start_slot_id])
    visited.add(start_slot_id)

    while q:
        cur = q.popleft()
        if not occupied_by_id.get(cur, True):
            return cur
        for nb in adjacency.get(cur, []):
            if nb in visited:
                continue
            visited.add(nb)
            q.append(nb)
    return None

