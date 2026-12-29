# Claude Usage Analyzer

Count Claude Code tokens and tool calls locally with Python 3.9+. No dependencies or network calls.

## Run

Download or clone this repository and run from its directory.

    python3 usage.py .
    python3 usage.py --days 7
    python3 usage.py /path/to/logs > report.json

The included fictional example produces one turn, 80 input tokens, 21 output tokens, 400 cache-read tokens and one Read call. The default directory is ~/.claude/projects. Missing directories produce a warning on stderr and zero totals. The CLI JSON includes a boolean `directory_found` field so scripts can distinguish a missing directory from a valid empty one.

## Interpret the report

The script scans nested JSONL files. It counts the first valid assistant usage record for each message ID. Records without IDs count separately. Split or updated records may undercount tools or tokens. The rolling filter uses event timestamps. Invalid JSON and unusable assistant records increment skipped. Other event types are ignored.

Token fields are separate raw counts. They cannot tell you your subscription limit or bill. The report omits prompts, paths, session IDs and tool arguments. Tool names may still identify private integrations. Check before sharing.

Run python3 -m unittest to test with synthetic data. If reporting a parsing issue, include a fictional example and never attach private logs. MIT licensed.

[Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [MIT](LICENSE)
