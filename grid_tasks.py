"""Sinh bài toán tìm đường ngắn nhất trên lưới."""

import argparse
from collections import deque
from dataclasses import asdict, dataclass
import json
import random


DIRECTIONS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


@dataclass(frozen=True)
class GridTask:
    task_id: str
    seed: int
    grid: tuple[str, ...]


def shortest_distance(grid: tuple[str, ...]) -> int | None:
    """Trả về số bước ngắn nhất trên bản đồ hợp lệ, hoặc None nếu vô nghiệm."""
    start = next((row, line.index("S")) for row, line in enumerate(grid) if "S" in line)
    queue = deque([(start, 0)])
    visited = {start}
    while queue:
        (row, col), distance = queue.popleft()
        if grid[row][col] == "G":
            return distance
        for dr, dc in DIRECTIONS.values():
            nr, nc = row + dr, col + dc
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]):
                if grid[nr][nc] != "#" and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    queue.append(((nr, nc), distance + 1))
    return None


def generate_task(seed: int, size: int = 5) -> GridTask:
    """Sinh một bản đồ có lời giải từ seed và kích thước."""
    if size < 2:
        raise ValueError("Kích thước lưới phải từ 2 trở lên.")

    rng = random.Random(seed)
    for _ in range(100):
        cells = ["#" if rng.random() < 0.25 else "." for _ in range(size * size)]
        cells[0], cells[-1] = "S", "G"
        grid = tuple("".join(cells[i:i + size]) for i in range(0, len(cells), size))
        if shortest_distance(grid) is not None:
            return GridTask(f"grid-{size}-{seed}", seed, grid)
    raise RuntimeError(f"Không sinh được bản đồ có lời giải cho seed {seed}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, default=5)
    args = parser.parse_args()
    if args.size < 2:
        parser.error("--size phải từ 2 trở lên.")
    print(json.dumps(asdict(generate_task(args.seed, args.size))))


if __name__ == "__main__":
    main()
