#!/usr/bin/env python3
"""Fixed-denominator scorer and submission validator for GapState Benchmark."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any, Iterable

LEGAL_PAIRS = {
    ("KEEP", "REVOKE"),
    ("REVOKE", "KEEP"),
    ("CHECK", "CHECK"),
}
LEGAL_LAST_A = {"SUPPORTED", "REFUTED", "UNKNOWN"}
LEGAL_OUTCOMES = {
    "delivered",
    "protocol_failure",
    "physical_failure",
    "not_attempted",
}
SUBMISSION_FIELDS = {
    "query_id",
    "outcome",
    "answer",
    "usage_event_ids",
    "usage",
}
GOLD_FIELDS = {"query_id", "A", "B", "last_A"}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{line_no}: expected JSON object")
        rows.append(value)
    return rows


def _validate_answer(answer: Any) -> bool:
    return (
        isinstance(answer, dict)
        and set(answer) == {"A", "B", "last_A"}
        and (answer["A"], answer["B"]) in LEGAL_PAIRS
        and answer["last_A"] in LEGAL_LAST_A
    )


def validate_submission_rows(
    submission_rows: Iterable[dict[str, Any]],
    expected_ids: set[str] | None = None,
) -> dict[str, Any]:
    """Validate rows without reading Gold labels."""
    rows = list(submission_rows)
    ids: list[str] = []
    usage: dict[str, dict[str, int] | None] = {}
    outcomes: Counter[str] = Counter()

    for index, row in enumerate(rows, 1):
        if set(row) != SUBMISSION_FIELDS:
            raise ValueError(f"row {index}: submission fields differ from contract")
        query_id = row["query_id"]
        if not isinstance(query_id, str) or not query_id:
            raise ValueError(f"row {index}: query_id must be a non-empty string")
        ids.append(query_id)

        outcome = row["outcome"]
        if outcome not in LEGAL_OUTCOMES:
            raise ValueError(f"{query_id}: illegal outcome")
        outcomes[outcome] += 1

        answer = row["answer"]
        valid_answer = _validate_answer(answer)
        if outcome == "delivered" and not valid_answer:
            raise ValueError(f"{query_id}: delivered answer is malformed")
        if outcome != "delivered" and answer not in ({}, None) and not valid_answer:
            raise ValueError(f"{query_id}: failed-row answer is malformed")

        event_ids = row["usage_event_ids"]
        usage_rows = row["usage"]
        if (
            not isinstance(event_ids, list)
            or not all(isinstance(item, str) and item for item in event_ids)
            or len(event_ids) != len(set(event_ids))
        ):
            raise ValueError(f"{query_id}: usage_event_ids must be unique strings")
        if not isinstance(usage_rows, list) or len(usage_rows) != len(event_ids):
            raise ValueError(f"{query_id}: usage rows do not match event IDs")

        for event_id, event in zip(event_ids, usage_rows):
            if event is not None and (
                not isinstance(event, dict)
                or set(event) != {"total_tokens"}
                or not isinstance(event["total_tokens"], int)
                or isinstance(event["total_tokens"], bool)
                or event["total_tokens"] < 0
            ):
                raise ValueError(f"{query_id}: invalid usage event {event_id}")
            if event_id in usage and usage[event_id] != event:
                raise ValueError(f"conflicting shared usage event: {event_id}")
            usage[event_id] = event

    if len(ids) != len(set(ids)):
        raise ValueError("submission contains duplicate query IDs")
    if expected_ids is not None and set(ids) != expected_ids:
        missing = sorted(expected_ids - set(ids))
        extra = sorted(set(ids) - expected_ids)
        raise ValueError(
            f"submission denominator/IDs differ from Gold; missing={missing}, extra={extra}"
        )

    return {
        "schema": "vita-submission-validation-v1",
        "valid": True,
        "queries": len(rows),
        "outcomes": dict(sorted(outcomes.items())),
        "usage": {
            "unique_events": len(usage),
            "known_tokens": sum(
                event["total_tokens"] for event in usage.values() if event is not None
            ),
            "unknown_usage_events": sum(event is None for event in usage.values()),
        },
    }


def normalize_submission_rows(
    raw_rows: Iterable[dict[str, Any]],
    expected_ids: Iterable[str],
) -> list[dict[str, Any]]:
    """Normalize raw system outputs into one fail-closed row per canonical ID.

    Missing rows, non-object rows, malformed delivered answers, and unsupported
    outcomes become explicit ``protocol_failure`` rows. Duplicate or extra IDs
    remain hard errors because silently choosing or dropping them could change
    the fixed denominator.
    """
    expected = list(expected_ids)
    if (
        len(expected) != len(set(expected))
        or not all(isinstance(item, str) and item for item in expected)
    ):
        raise ValueError("expected IDs must be unique non-empty strings")
    expected_set = set(expected)
    supplied: dict[str, dict[str, Any]] = {}

    for index, value in enumerate(raw_rows, 1):
        if not isinstance(value, dict):
            # A non-object cannot carry a trustworthy ID. It is ignored here;
            # every absent canonical ID is filled explicitly below.
            continue
        query_id = value.get("query_id")
        if not isinstance(query_id, str) or not query_id:
            continue
        if query_id not in expected_set:
            raise ValueError(f"row {index}: extra query ID: {query_id}")
        if query_id in supplied:
            raise ValueError(f"duplicate query ID: {query_id}")
        supplied[query_id] = value

    result: list[dict[str, Any]] = []
    for query_id in expected:
        raw = supplied.get(query_id)
        usage_event_ids: list[str] = []
        usage_rows: list[dict[str, int] | None] = []
        if raw is not None:
            ids = raw.get("usage_event_ids")
            values = raw.get("usage")
            if (
                isinstance(ids, list)
                and all(isinstance(item, str) and item for item in ids)
                and len(ids) == len(set(ids))
                and isinstance(values, list)
                and len(values) == len(ids)
                and all(
                    event is None
                    or (
                        isinstance(event, dict)
                        and set(event) == {"total_tokens"}
                        and isinstance(event["total_tokens"], int)
                        and not isinstance(event["total_tokens"], bool)
                        and event["total_tokens"] >= 0
                    )
                    for event in values
                )
            ):
                usage_event_ids = ids
                usage_rows = values

        valid = bool(
            raw is not None
            and raw.get("outcome") in LEGAL_OUTCOMES
            and (
                (
                    raw["outcome"] == "delivered"
                    and _validate_answer(raw.get("answer"))
                )
                or (
                    raw["outcome"] != "delivered"
                    and (
                        raw.get("answer") in ({}, None)
                        or _validate_answer(raw.get("answer"))
                    )
                )
            )
        )
        if valid:
            outcome = raw["outcome"]
            answer = raw.get("answer")
            if outcome != "delivered" and answer is None:
                answer = {}
        else:
            outcome = "protocol_failure"
            answer = {}
        result.append(
            {
                "query_id": query_id,
                "outcome": outcome,
                "answer": answer,
                "usage_event_ids": usage_event_ids,
                "usage": usage_rows,
            }
        )

    # This final strict pass preserves usage-event conflict checks and ensures
    # the normalized result remains exactly on the expected denominator.
    validate_submission_rows(result, expected_ids=expected_set)
    return result


def validate_gold_rows(gold_rows: Iterable[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    rows = list(gold_rows)
    gold: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(rows, 1):
        if set(row) != GOLD_FIELDS:
            raise ValueError(f"Gold row {index}: fields differ from contract")
        query_id = row["query_id"]
        if not isinstance(query_id, str) or not query_id:
            raise ValueError(f"Gold row {index}: invalid query_id")
        if query_id in gold:
            raise ValueError(f"Gold contains duplicate query ID: {query_id}")
        if (
            (row["A"], row["B"]) not in LEGAL_PAIRS
            or row["last_A"] not in LEGAL_LAST_A
        ):
            raise ValueError(f"Gold row {query_id}: illegal label")
        gold[query_id] = row
    if not gold:
        raise ValueError("Gold is empty")
    return gold


def score_rows(
    gold_rows: Iterable[dict[str, Any]],
    submission_rows: Iterable[dict[str, Any]],
) -> dict[str, Any]:
    gold = validate_gold_rows(gold_rows)
    submission = list(submission_rows)
    validation = validate_submission_rows(submission, expected_ids=set(gold))

    scored_rows: list[dict[str, Any]] = []
    for row in submission:
        expected = gold[row["query_id"]]
        delivered = row["outcome"] == "delivered"
        answer = row["answer"] if delivered else {}
        a = int(delivered and answer["A"] == expected["A"])
        b = int(delivered and answer["B"] == expected["B"])
        pair = int(a and b)
        past_a = int(delivered and answer["last_A"] == expected["last_A"])
        joint = int(pair and past_a)
        scored_rows.append(
            {
                "query_id": row["query_id"],
                "outcome": row["outcome"],
                "A": a,
                "B": b,
                "pair": pair,
                "past_A": past_a,
                "joint": joint,
            }
        )

    planned = len(scored_rows)
    metrics: dict[str, Any] = {}
    for metric in ("A", "B", "pair", "past_A", "joint"):
        hits = sum(row[metric] for row in scored_rows)
        metrics[metric] = {"hit": hits, "planned": planned, "rate": hits / planned}

    return {
        "schema": "vita-benchmark-score-v1",
        "queries": planned,
        "fixed_denominator": True,
        "failures_score_zero": True,
        "metrics": metrics,
        "coverage": {
            "delivered": sum(row["outcome"] == "delivered" for row in scored_rows),
            "planned": planned,
            "outcomes": validation["outcomes"],
        },
        "usage": validation["usage"],
        "rows": scored_rows,
    }


def score_files(gold_path: Path, submission_path: Path) -> dict[str, Any]:
    return score_rows(read_jsonl(gold_path), read_jsonl(submission_path))


def _write_result(result: dict[str, Any], output: Path | None) -> None:
    text = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if output is None:
        print(text, end="")
    else:
        output.write_text(text, encoding="utf-8")


def cli() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", type=Path, required=True)
    parser.add_argument("--submission", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    _write_result(score_files(args.gold, args.submission), args.output)


def validate_cli() -> None:
    parser = argparse.ArgumentParser(description="Validate a GapState submission without Gold.")
    parser.add_argument("submission", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = validate_submission_rows(read_jsonl(args.submission))
    _write_result(result, args.output)


def normalize_cli() -> None:
    parser = argparse.ArgumentParser(
        description="Normalize raw outputs into a complete fail-closed GapState submission."
    )
    parser.add_argument("raw_submission", type=Path)
    parser.add_argument(
        "--queries",
        type=Path,
        required=True,
        help="answer-free canonical queries.jsonl",
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    expected = [row["query_id"] for row in read_jsonl(args.queries)]
    rows = normalize_submission_rows(read_jsonl(args.raw_submission), expected)
    args.output.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "schema": "vita-normalization-report-v1",
                "queries": len(rows),
                "output": str(args.output),
                "outcomes": dict(Counter(row["outcome"] for row in rows)),
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    cli()

