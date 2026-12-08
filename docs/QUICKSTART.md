# Quickstart

## 1. Install

GapState's public scorer has no third-party runtime dependencies.

```bash
git clone https://github.com/Vita-Knowledge-Base/gapstate-benchmark.git
cd gapstate-benchmark
python -m pip install -e .
```

Preferred Python import:

```python
from gapstate_benchmark import score_rows
```

`vita_benchmark` and the `vita-*` commands remain deprecated compatibility
aliases for the original working name.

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

The answer-free official task package is `tasks/v1.0/`; verify it first:

```bash
python -m json.tool tasks/v1.0/MANIFEST.json
wc -l tasks/v1.0/episodes.jsonl tasks/v1.0/queries.jsonl
```

Expected counts are 50 episodes and 100 queries. Use `gapstate-materialize` with
authorized upstream media as described in [Evaluation](EVALUATION.md).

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

For raw outputs, normalize missing or malformed results into explicit failures:

```bash
gapstate-normalize raw-submission.jsonl \
  --queries tasks/v1.0/queries.jsonl \
  --output submission.jsonl
```

Duplicate/extra IDs still fail closed; missing IDs become `protocol_failure`.

## 4. Validate a submission without Gold

```bash
gapstate-validate examples/submission.example.jsonl
```

This validates schema, labels, outcomes, duplicate IDs, and usage events. It cannot
compute canonical quality without an authorized Gold file.

## 5. Run the scorer on synthetic examples

The repository includes a clearly synthetic Gold file only for testing:

```bash
gapstate-score \
  --gold examples/gold.synthetic.jsonl \
  --submission examples/submission.example.jsonl
```

The expected joint score is `1/2`: the second row is a physical failure and therefore
scores zero on the two-query denominator.

## 6. Score the real hidden test

Canonical GapState Gold is private. If you are an authorized evaluator:

```bash
gapstate-score \
  --gold /secure/operator/location/gapstate-1.0-gold.jsonl \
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

Then open the **Evaluation request** issue template with only this metadata and the
submission SHA-256. The operator supplies a private transfer channel and returns
fixed-denominator aggregates. Never post media or the submission publicly.

## 7. Report results correctly

Always report three separate axes:

1. **Quality:** A, B, pair, past-state, and joint exact score on all 100 queries.
2. **Coverage:** delivered count and all outcome counts.
3. **Cost:** deduplicated requests, known tokens, and unknown-usage events.

Do not substitute delivered-only accuracy or answerable-only accuracy for canonical
fixed-denominator quality.

