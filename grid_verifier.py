"""Chấm output của model cho bài toán tìm đường ngắn nhất."""

import json
from dataclasses import dataclass

from grid_tasks import DIRECTIONS, GridTask, shortest_distance


@dataclass(frozen=True)
class Verdict:
    status: str
    reason: str
    step: int | None = None


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def verify(task: GridTask, output: str) -> Verdict:
    """Chấm output thô trên một task hợp lệ từ environment."""
    try:
        answer = json.loads(output, object_pairs_hook=_unique_object)
    except (ValueError, RecursionError):
        return Verdict("FAIL", "invalid_json")

    if not isinstance(answer, dict) or answer.keys() != {"moves"}:
        return Verdict("FAIL", "invalid_schema")
    moves = answer["moves"]
    if not isinstance(moves, str):
        return Verdict("FAIL", "invalid_schema")

    grid = task.grid
    row, col = next((i, line.index("S")) for i, line in enumerate(grid) if "S" in line)
    for step, move in enumerate(moves, start=1):
        if move not in DIRECTIONS:
            return Verdict("FAIL", "invalid_move", step)
        dr, dc = DIRECTIONS[move]
        row, col = row + dr, col + dc
        if not (0 <= row < len(grid) and 0 <= col < len(grid[0])):
            return Verdict("FAIL", "out_of_bounds", step)
        if grid[row][col] == "#":
            return Verdict("FAIL", "hit_wall", step)

    if grid[row][col] != "G":
        return Verdict("FAIL", "goal_not_reached")
    if len(moves) != shortest_distance(grid):
        return Verdict("FAIL", "not_shortest")
    return Verdict("PASS", "shortest_path")
