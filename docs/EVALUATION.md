# Canonical evaluation workflow

GapState 1.0 uses an **answer-free public task package** and a **private Gold**. Anyone with
authorized access to the three upstream source datasets can materialize the evidence, run a
system, and validate a complete 100-row submission. Official quality scores are returned by the
benchmark operator without distributing Gold.

## 1. Public task package

`tasks/v1.0/` contains:

- `episodes.jsonl`: 50 answer-free episodes with upstream source URL/revision, source hash,
  evidence timestamps, evidence hashes, quality metadata, and deterministic extraction recipe;
- `queries.jsonl`: 100 query IDs, gap/return stage, mutually exclusive A/B predicates, historical
  predicate, and required evidence IDs;
- `methods.json`: prompts, output contract, context profiles, frozen task-feature route, timeout,
  retry, and token settings;
- `submission-template.jsonl`: exactly the 100 required IDs, initialized as `not_attempted`;
- `MANIFEST.json`: task-package file hashes and the public/private boundary.

The package contains **no Gold label, answerability decision, human response, adjudication,
annotator identity, media, provider receipt, or credential**.

## 2. Obtain upstream media

Users must accept and follow each upstream dataset's terms. In particular, Assembly101 is gated
and non-commercial; GapState never downloads it automatically or redistributes it.

For each episode, save the exact source video as:

```text
sources/<episode_id>.mp4
```

The materializer verifies its byte size and SHA-256 before extracting evidence. For non-gated
sources, the helper may download the pinned public URL:

```bash
gapstate-materialize \
  --episodes tasks/v1.0/episodes.jsonl \
  --source-dir sources \
  --evidence-dir evidence \
  --download-public-sources \
  --output materialization-report.json
```

For gated Assembly101 episodes, first obtain authorized upstream access and place the exact
source file in `sources/`.

The materializer then extracts `past.jpg`, `gap.jpg`, and `return.jpg` under each episode ID and
verifies the published frame SHA-256. A hash mismatch fails closed rather than silently changing
the benchmark.

## 3. Run a system

Use `queries.jsonl`, `episodes.jsonl`, and `methods.json` as the complete answer-free execution
contract. A canonical submission has exactly one row for every ID:

```json
{
  "query_id": "r09-...",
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

If a model call fails, retain the row with `physical_failure`. If raw output is malformed, use the
normalizer so it becomes `protocol_failure`, not a deleted query:

```bash
gapstate-normalize raw-submission.jsonl \
  --queries tasks/v1.0/queries.jsonl \
  --output submission.jsonl

gapstate-validate submission.jsonl
```

Duplicate or extra IDs remain hard errors. Missing IDs are materialized as explicit
`protocol_failure` rows.

## 4. Bind the submission

Record:

- benchmark tag and `tasks/v1.0/MANIFEST.json` SHA-256;
- model/provider and API date;
- prompt and preprocessing version;
- timeout and retry policy;
- complete outcome, request, known-token, and unknown-usage accounting;
- submission file SHA-256.

Do not send restricted media, credentials, provider receipts, or human data.

## 5. Request official hidden-Gold scoring

Open a repository issue using the **Evaluation request** template. The public issue should contain
only the metadata and submission SHA-256. The benchmark operator will provide a private transfer
channel for the 100-row submission, verify the task-manifest binding, run the frozen scorer, and
return:

- aggregate A, B, pair, `past_A`, and joint scores on `/100`;
- delivered coverage and outcome counts;
- deduplicated requests, known tokens, and unknown-usage events;
- benchmark/scorer version and result SHA-256.

Private per-query labels and per-query scored rows are not returned. This can be performed
manually or in batch and does not require a public leaderboard.

## 6. Report the result

Always report quality, delivery, and cost separately. Do not substitute delivered-only accuracy,
answerable-only accuracy, or the secondary row-level abstention utility for canonical `/100`
quality.

