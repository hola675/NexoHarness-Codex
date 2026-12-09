#!/usr/bin/env python3
"""Summarize one explicitly supplied Codex exec --json stream, locally."""
import argparse
import json
import stat
import sys

MAX_LINE = 1024 * 1024
MAX_STREAM = 32 * 1024 * 1024
USAGE = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")
KNOWN = {"thread.started", "turn.started", "turn.completed", "turn.failed",
         "item.started", "item.updated", "item.completed", "error"}

def integer(value):
    return type(value) is int and 0 <= value <= 2**53 - 1

def reject_constant(_):
    raise ValueError("invalid numeric constant")

def summarize(stream):
    counts = dict.fromkeys(("events", "threadStarts", "turnStarts", "turnsCompleted",
                           "turnsFailed", "errors", "itemsCompleted", "commandsCompleted",
                           "nonzeroCommandExits", "failedItems", "unknownEvents",
                           "lifecycleAnomalies", "invalidUsageRecords"), 0)
    totals = dict.fromkeys(USAGE, 0)
    reported = dict.fromkeys(USAGE, 0)
    active = False
    consumed = 0
    while True:
        raw = stream.readline(MAX_LINE + 1)
        if not raw:
            break
        consumed += len(raw)
        if len(raw) > MAX_LINE or consumed > MAX_STREAM:
            raise ValueError("input size limit exceeded")
        if not raw.strip():
            continue
        event = json.loads(raw.decode("utf-8"), parse_constant=reject_constant)
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            raise ValueError("invalid event shape")
        counts["events"] += 1
        kind = event["type"]
        if kind == "thread.started":
            counts["threadStarts"] += 1
            if counts["events"] != 1:
                counts["lifecycleAnomalies"] += 1
        elif kind == "turn.started":
            counts["turnStarts"] += 1
            if active or counts["threadStarts"] != 1:
                counts["lifecycleAnomalies"] += 1
            active = True
        elif kind in ("turn.completed", "turn.failed"):
            if not active:
                counts["lifecycleAnomalies"] += 1
            active = False
            if kind == "turn.failed":
                counts["turnsFailed"] += 1
                continue
            counts["turnsCompleted"] += 1
            usage = event.get("usage")
            if not isinstance(usage, dict):
                counts["invalidUsageRecords"] += 1
                continue
            # Keep each field independent. Never infer missing usage as zero.
            # Do not add cached/reasoning counters to input/output totals.
            valid = {key: usage[key] for key in USAGE
                     if key in usage and integer(usage[key])}
            invalid = (not all(key in valid for key in ("input_tokens", "output_tokens"))
                       or any(key in usage and key not in valid for key in USAGE))
            if ("cached_input_tokens" in valid and "input_tokens" in valid
                    and valid["cached_input_tokens"] > valid["input_tokens"]):
                invalid = True
            if invalid:
                counts["invalidUsageRecords"] += 1
                continue
            for key, value in valid.items():
                totals[key] += value
                reported[key] += 1
        elif kind == "error":
            counts["errors"] += 1
        elif kind == "item.completed":
            counts["itemsCompleted"] += 1
            item = event.get("item")
            if isinstance(item, dict):
                if item.get("status") == "failed":
                    counts["failedItems"] += 1
                if item.get("type") == "command_execution":
                    counts["commandsCompleted"] += 1
                    code = item.get("exit_code")
                    if type(code) is int and code != 0:
                        counts["nonzeroCommandExits"] += 1
        elif kind not in KNOWN:
            counts["unknownEvents"] += 1
    complete = (counts["threadStarts"] == 1 and counts["turnStarts"] > 0
                and counts["turnStarts"] == counts["turnsCompleted"] + counts["turnsFailed"]
                and not active and not counts["lifecycleAnomalies"])
    status = ("FAILURE_OBSERVED" if counts["errors"] or counts["turnsFailed"] else
              "COMPLETE_TURN_EVENTS" if complete else "INCOMPLETE_OR_AMBIGUOUS")
    return {
        "schemaVersion": 1, "status": status, "counts": counts,
        "lifecycleComplete": complete,
        "completedTurnUsage": {
            key: {"reportedTurns": reported[key],
                  "reportedSum": totals[key] if reported[key] else None,
                  "allCompletedTurnsReported": bool(counts["turnsCompleted"]
                      and reported[key] == counts["turnsCompleted"])}
            for key in USAGE
        },
        "runtimeCertified": False,
        "limitations": "Counts only supplied events, not process exit, billed usage, "
                       "subagent coverage, test success or project acceptance. "
                       "Unknown events are counted without interpreting their contents."
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", help="explicit UTF-8 JSONL file; otherwise stdin")
    args = parser.parse_args()
    try:
        if args.file:
            with open(args.file, "rb") as stream:
                # Check the opened file, not just its pathname.
                import os
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_STREAM:
                    raise ValueError("not a supported regular file")
                result = summarize(stream)
        else:
            result = summarize(sys.stdin.buffer)
    except (OSError, ValueError, RecursionError, OverflowError):
        # Do not echo paths, event contents, parser excerpts or exception values.
        print(json.dumps({"schemaVersion": 1, "status": "INVALID_INPUT",
                          "runtimeCertified": False,
                          "reason": "Unreadable, malformed or oversized UTF-8 JSONL."}))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "COMPLETE_TURN_EVENTS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
