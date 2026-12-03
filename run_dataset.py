"""Chạy model qua Ollama, chấm output và xuất dữ liệu JSONL."""

import argparse
from collections import Counter
from dataclasses import asdict
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from grid_tasks import GridTask, generate_task
from grid_verifier import verify


TWO_STEP_FORMAT = {
    "type": "object",
    "properties": {"moves": {"enum": ["RD", "DR"]}},
    "required": ["moves"],
    "additionalProperties": False,
}


def build_prompt(task: GridTask) -> str:
    if len(task.grid) == 2:
        return (
            "On this 2 by 2 grid, S is the start, G is the goal, # is a wall, and . is open. "
            "R means right and D means down. Choose RD or DR to reach G without hitting a wall. "
            'Return a JSON object with your choice in the "moves" field.\n\n'
            + "\n".join(task.grid)
        )
    return (
        "Find the shortest path from S to G on the grid below. "
        "# is a wall and . is open. Do not leave the grid or enter a wall. "
        "Use R for right, D for down, L for left, U for up. Each move costs one step. "
        'Return only one JSON object with a "moves" string.\n'
        'Worked example (a different board):\nS..\n##.\nG..\n'
        'The route goes right twice, down twice, then left twice: {"moves":"RRDDLL"}.\n\n'
        "Solve this board. Start at the top left and finish at the bottom right. "
        "Try going right or down when the next cell is open.\n"
        + "\n".join(task.grid)
    )


def request_output(args: argparse.Namespace, prompt: str, options: dict, output_format: str | dict) -> str:
    request = Request(
        f"{args.url.rstrip('/')}/api/generate",
        data=json.dumps({
            "model": args.model,
            "prompt": prompt,
            "stream": False,
            "format": output_format,
            "options": options,
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=args.timeout) as response:
        payload = json.load(response)
    if not isinstance(payload, dict) or not isinstance(payload.get("response"), str):
        raise ValueError("Ollama response is missing output text")
    return payload["response"]


def run_attempt(args: argparse.Namespace, task: GridTask, attempt: int) -> dict:
    prompt = build_prompt(task)
    options = {"seed": attempt, "temperature": args.temperature, "num_predict": 80}
    output_format = TWO_STEP_FORMAT if len(task.grid) == 2 else "json"
    record = {
        "task": asdict(task),
        "attempt": attempt,
        "model": args.model,
        "prompt": prompt,
        "format": output_format,
        "options": options,
    }
    try:
        output = request_output(args, prompt, options, output_format)
    except (HTTPError, URLError, OSError, ValueError) as error:
        return {**record, "status": "ERROR", "reason": str(error), "output": None}
    return {**record, "output": output, **asdict(verify(task, output))}


def generate(args: argparse.Namespace) -> None:
    args.out.mkdir(parents=True, exist_ok=False)
    counts = Counter()
    with (
        (args.out / "attempts.jsonl").open("x", encoding="utf-8") as attempts,
        (args.out / "accepted.jsonl").open("x", encoding="utf-8") as accepted,
    ):
        for seed in range(args.start_seed, args.start_seed + args.tasks):
            task = generate_task(seed, args.size)
            for attempt in range(1, args.attempts + 1):
                record = run_attempt(args, task, attempt)
                line = json.dumps(record, ensure_ascii=False) + "\n"
                attempts.write(line)
                attempts.flush()
                status = record["status"]
                counts[status] += 1
                if status == "PASS":
                    accepted.write(line)
                    accepted.flush()
                print(f"{task.task_id} / {attempt}: {status} ({record['reason']})", flush=True)
    print_summary(counts)


def print_summary(counts: Counter) -> None:
    graded = counts["PASS"] + counts["FAIL"]
    summary = {
        "attempts": counts.total(),
        "pass": counts["PASS"],
        "fail": counts["FAIL"],
        "error": counts["ERROR"],
        "pass_rate": counts["PASS"] / graded if graded else None,
    }
    print(json.dumps(summary))


def recheck(path: Path) -> None:
    counts = Counter()
    with path.open(encoding="utf-8") as attempts:
        for line_number, line in enumerate(attempts, start=1):
            record = json.loads(line)
            if record["status"] != "ERROR":
                task = GridTask(**record["task"])
                verdict = asdict(verify(task, record["output"]))
                if any(record[key] != value for key, value in verdict.items()):
                    raise SystemExit(f"Verdict mismatch at line {line_number}")
            counts[record["status"]] += 1
    print_summary(counts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="Chạy model và lưu kết quả")
    run.add_argument("--model", required=True)
    run.add_argument("--out", required=True, type=Path)
    run.add_argument("--url", default="http://127.0.0.1:11434")
    run.add_argument("--size", type=int, default=5)
    run.add_argument("--start-seed", type=int, default=0)
    run.add_argument("--tasks", type=int, default=5)
    run.add_argument("--attempts", type=int, default=2)
    run.add_argument("--temperature", type=float, default=0.7)
    run.add_argument("--timeout", type=float, default=90)
    check = commands.add_parser("recheck", help="Chấm lại output đã lưu")
    check.add_argument("path", type=Path)
    args = parser.parse_args()
    if args.command == "recheck":
        recheck(args.path)
        return
    if min(args.tasks, args.attempts, args.timeout) <= 0 or args.size < 2:
        parser.error("Cần ít nhất một task và một lượt, timeout dương, kích thước từ 2.")
    try:
        generate(args)
    except FileExistsError:
        parser.error("Thư mục output đã tồn tại. Hãy chọn đường dẫn mới.")


if __name__ == "__main__":
    main()
