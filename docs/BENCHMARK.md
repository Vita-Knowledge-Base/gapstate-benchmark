# Benchmark specification

## Scope

GapState evaluates persistent visual state across an observation gap. An episode includes:

1. earlier task evidence;
2. a gap query;
3. later or returned evidence;
4. a return query.

The two queries in an episode are statistically related. Bootstrap and other paired
comparisons therefore use the **episode**, not the query, as the resampling unit.

GapState 1.0 contains 50 episodes and 100 queries from three task-centered domains.
The complete answer-free execution contract is public in `tasks/v1.0/`; hidden labels
remain private.

## Query contract

Each query defines mutually exclusive visible-state predicates `A` and `B` and asks for
the latest known prior state of `A`.

The model returns:

| Field | Values | Meaning |
|---|---|---|
| `A` | `KEEP`, `REVOKE`, `CHECK` | retain, reject, or abstain on predicate A |
| `B` | `KEEP`, `REVOKE`, `CHECK` | retain, reject, or abstain on predicate B |
| `last_A` | `SUPPORTED`, `REFUTED`, `UNKNOWN` | latest prior-state evidence |

Only three action pairs are legal:

```text
KEEP / REVOKE
REVOKE / KEEP
CHECK / CHECK
```

`CHECK/CHECK` and `UNKNOWN` are semantic labels and may be correct. They are distinct
from a physical transport failure.

## Canonical metrics

For every query:

- `A`: exact match on A;
- `B`: exact match on B;
- `pair`: both A and B exact;
- `past_A`: exact match on `last_A`;
- `joint`: `pair` and `past_A` both exact.

All rates divide by the frozen 100-query denominator. A physical failure, protocol
failure, malformed delivered answer, or unobserved output contributes zero. The
benchmark does not filter failures after seeing results.

## Coverage

Each row declares one outcome:

- `delivered`
- `protocol_failure`
- `physical_failure`
- `not_attempted`

Coverage is the delivered count divided by planned queries. It is reported beside,
not blended into, canonical quality.

## Cost

Submissions attach usage to stable physical `usage_event_ids`. If one physical call is
shared by multiple logical rows, its event ID and usage must be identical everywhere.
The scorer deduplicates events before summing known tokens.

Unknown usage is represented by `null`; it is never imputed as zero. Known-token totals
must be accompanied by unknown-usage counts.

## Answerability

Reference rows belong to:

- `ANSWERABLE`
- `RESOLVED_ABSTENTION`
- `UNRESOLVED`

GapState 1.0 contains 81 answerable and 19 resolved-abstention queries, with 0 unresolved.
Answerability slices and abstention utility are diagnostic. They cannot replace
canonical fixed-denominator scores.

The current secondary utility is a **row-level neutral-abstention rule**: it does not
establish field-level calibration or a thresholded risk--coverage curve. Canonical
field exact and joint `/100` remain authoritative.

## Evaluation profiles

The release studies six deployable context baselines:

1. current-only;
2. full-history images;
3. compact-history text;
4. structured write-once state;
5. selective history escalation;
6. task-feature route.

Compact-history text was a post-main-sweep preregistered addition and must remain
identified as such. The oracle human past-state fact is a non-deployable upper bound.

## Statistics

Canonical paired comparisons use:

- episode as resampling unit;
- 10,000 paired bootstrap resamples;
- frozen release seed `20261210`;
- percentile 95% confidence intervals.

Do not treat the two queries from one episode as independent observations.

## Human reference

The reference protocol is hybrid and is disclosed by domain:

- VSTAT: independent general visual annotation, adjudication, and follow-up;
- CaptainCook4D: cooking-qualified annotation;
- Assembly101: assembly-qualified annotation.

Pre-adjudication agreement is frozen before adjudication and is not rewritten by later
expert decisions. The final release has 0 unresolved queries and 0 episode-level
`last_A` conflicts.

## Integrity requirements

- no result-dependent task deletion;
- repaired tasks receive new IDs;
- Gold never enters model prompts;
- retry and deadline semantics are reported;
- model and release artifacts bind to hashes;
- output failures and unknown usage remain visible;
- quality, coverage, and cost stay separate.

The hidden reference, raw responses, annotator maps, restricted media, and provider
receipts are outside the public repository.

