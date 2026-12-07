# Quickstart

## 1. Install

Vita's public scorer has no third-party runtime dependencies.

```bash
git clone https://github.com/Vita-Knowledge-Base/vita-benchmark.git
cd vita-benchmark
python -m pip install -e .
```

## 2. Run tests and the public audit

```bash
python -m unittest discover -s tests -v
python audit_public_repo.py .
```

Expected final lines:

```text
OK
PASS_PUBLIC_REPO_AUDIT
```

The audit checks for credentials, absolute user paths, private-reference artifacts,
raw responses, annotator mappings, provider receipts, restricted media, and common
archive/binary formats.

## 3. Understand a submission row

`examples/submission.example.jsonl` is synthetic and contains two rows. A canonical
submission row has exactly:

```json
{
  "query_id": "public-or-operator-supplied-id",
  "outcome": "delivered",
  "answer": {
    "A": "KEEP",
    "B": "REVOKE",
    "last_A": "SUPPORTED"
  },
  "usage_event_ids": ["call-001"],
  "usage": [{"total_tokens": 1234}]
}
```

Allowed outcomes:

- `delivered`
- `protocol_failure`
- `physical_failure`
- `not_attempted`

Allowed action pairs:

- `KEEP / REVOKE`
- `REVOKE / KEEP`
- `CHECK / CHECK`

Allowed past-state labels:

- `SUPPORTED`
- `REFUTED`
- `UNKNOWN`

For a failed row, `answer` may be `{}`. The row remains in the fixed denominator and
scores zero. Never remove a row because the system failed.

## 4. Validate a submission without Gold

```bash
vita-validate examples/submission.example.jsonl
```

This validates schema, labels, outcomes, duplicate IDs, and usage events. It cannot
compute canonical quality without an authorized Gold file.

## 5. Run the scorer on synthetic examples

The repository includes a clearly synthetic Gold file only for testing:

```bash
vita-score \
  --gold examples/gold.synthetic.jsonl \
  --submission examples/submission.example.jsonl
```

The expected joint score is `1/2`: the second row is a physical failure and therefore
scores zero on the two-query denominator.

## 6. Score the real hidden test

Canonical Vita Gold is private. If you are an authorized evaluator:

```bash
vita-score \
  --gold /secure/operator/location/vita-1.0-gold.jsonl \
  --submission submission.jsonl \
  --output score.json
```

The scorer requires the submission ID set to equal the Gold ID set exactly. Missing,
extra, or duplicate IDs cause a hard error. Public leaderboard output should remove
the scorer's private per-query `rows` field.

If you are not an authorized evaluator, retain your submission and bind it to:

- repository version/tag;
- release manifest hash;
- model/provider/API date;
- prompt and preprocessing;
- timeout and retry policy;
- complete physical outcome and usage accounting.

## 7. Report results correctly

Always report three separate axes:

1. **Quality:** A, B, pair, past-state, and joint exact score on all 100 queries.
2. **Coverage:** delivered count and all outcome counts.
3. **Cost:** deduplicated requests, known tokens, and unknown-usage events.

Do not substitute delivered-only accuracy or answerable-only accuracy for canonical
fixed-denominator quality.

