"""Summarize Claude Code JSONL logs locally without printing conversation text."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

FIELDS = ("input_tokens", "output_tokens", "cache_read_input_tokens",
          "cache_creation_input_tokens")


def summarize(root, since=None):
    totals = Counter(dict.fromkeys(FIELDS, 0))
    tools = Counter()
    seen = set()
    skipped = turns = 0
    for path in sorted(root.rglob("*.jsonl")):
        if path.is_symlink() or not path.is_file():
            continue
        with path.open("rb") as stream:
            for line in stream:
                try:
                    event = json.loads(line)
                    if not isinstance(event, dict):
                        raise ValueError
                    if event.get("type") != "assistant":
                        continue
                    if since is not None:
                        stamp = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
                        if stamp.timestamp() < since:
                            continue
                    message = event["message"]
                    key = message.get("id")
                    if key is not None and not isinstance(key, str):
                        raise ValueError
                    if key and key in seen:
                        continue
                    usage = message["usage"]
                    counts = [usage.get(name, 0) for name in FIELDS]
                    if any(type(n) is not int or n < 0 for n in counts):
                        raise ValueError
                    blocks = message.get("content")
                    if not isinstance(blocks, list):
                        blocks = []
                except (ValueError, KeyError, TypeError, AttributeError, OverflowError, OSError):
                    skipped += 1
                    continue
                if key:
                    seen.add(key)
                turns += 1
                totals.update(dict(zip(FIELDS, counts)))
                for block in blocks:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        name = block.get("name")
                        if isinstance(name, str):
                            tools[name] += 1
    return dict(turns=turns, skipped=skipped, tokens=dict(totals), tools=dict(tools))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path.home()/".claude"/"projects")
    parser.add_argument("--days", type=int, help="rolling window, default all history")
    args = parser.parse_args()
    if args.days is not None and args.days <= 0:
        parser.error("--days must be positive")
    directory_found = args.root.is_dir()
    if not directory_found:
        print("No log directory found", file=sys.stderr)
    cutoff = datetime.now(timezone.utc).timestamp() - 86400 * args.days if args.days else None
    result = summarize(args.root, cutoff)
    result["directory_found"] = directory_found
    print(json.dumps(result, indent=2, sort_keys=True))
