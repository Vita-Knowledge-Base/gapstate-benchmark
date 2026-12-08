# GapState Benchmark

**Fixed-denominator evaluation of persistent visual state across observation gaps.**

GapState asks whether a system can resume a physical task after a gap without confusing an
earlier state with the state visible now. Each episode contains two queries: one at the
gap and one after return. A system must decide which of two mutually exclusive visible
states remains valid and recover the latest known prior state.

GapState Benchmark 1.0 is a release-final, independently audited benchmark:

- **50 episodes / 100 canonical queries / 3 domains**
- CaptainCook4D, VSTAT, and Assembly101 source material
- fixed-denominator scoring: failures stay in the denominator and score zero
- qualified human references with **0 unresolved queries**
- quality, coverage, and deduplicated cost reported separately
- six deployable context baselines plus a non-deployable human oracle
- paired episode bootstrap, answerability reporting, and a two-rater observed comparison
- frozen **21/21 release gate**

> This repository distributes code, documentation, schemas, aggregate results, and
> answer-free canonical tasks/source pointers. It does **not** redistribute third-party media, hidden Gold, raw
> human responses, annotator maps, provider receipts, or credentials.

Repository: <https://github.com/Vita-Knowledge-Base/gapstate-benchmark>
Releases: <https://github.com/Vita-Knowledge-Base/gapstate-benchmark/releases>

> **Naming note.** GapState Benchmark was originally released under the working
> name **Vita Benchmark**. This is a branding change only: tasks, evidence, Gold,
> IDs, schemas, denominator, scores, and audit bindings are unchanged. Legacy
> `vita-*` CLI commands and the `vita_benchmark` Python import remain compatible.

## Why GapState?

A model can describe the current frame while still failing a handoff: it may forget what
was true before the gap, assume an off-frame action happened, or repeat work already
completed. GapState separates:

1. the state visible now;
2. the latest state known before the gap; and
3. whether available evidence supports a definite answer or a legitimate abstention.

Every canonical query stays in the denominator. `UNKNOWN`, output-length failures,
protocol failures, and unobserved outputs are never silently filtered.

## Main results

Exact joint score on all 100 queries:

| Model family | Current only | Full history | Delivered with history |
|---|---:|---:|---:|
| DeepSeek (`deepseek/deepseek-flash`) | 4 | **52** | 99 |
| GLM (`glm-5.3-flashx`) | 11 | **48** | 99 |
| Tencent Hy4 (`hy4`) | 4 | **15** | 16 |

Paired episode-bootstrap history gains:

- DeepSeek: **+48 pp**, 95% CI `[+36, +60]`
- GLM: **+37 pp**, 95% CI `[+25, +49]`
- Hy4: **+11 pp**, 95% CI `[+3, +21]`

The frozen task-feature route matched GLM full history at **48/100**, used
**6,626 fewer known tokens**, and required **6 more requests**. This is a
quality-preserving token signal on this benchmark—not a universal routing claim.

Two additional raters reached 14/100 current-only, 85/100 full-history,
86/100 task-feature-route, and 95/100 with an oracle past-state fact. The oracle is
non-deployable. Their complete tuples were identical in all four profiles; this is a
two-rater observed comparison, not a population-level human upper bound. Human timing
telemetry does not support comparative wall-clock claims.

See [Results](docs/RESULTS.md) for quality, coverage, cost, confidence intervals, and
mandatory caveats.

## Quick start

Requires Python 3.10+ and no runtime dependencies.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
gapstate-score --help
```

Score a submission locally when an authorized Gold file is available:

```bash
gapstate-score \
  --gold /secure/path/gold.jsonl \
  --submission examples/submission.example.jsonl \
  --output score.json
```

The public repository intentionally contains no canonical Gold. Official hidden-test
evaluation is performed by the benchmark operator through the controlled evaluation
workflow. See [Quickstart](docs/QUICKSTART.md) and
[Evaluation](docs/EVALUATION.md).

The answer-free canonical execution package is in [`tasks/v1.0/`](tasks/v1.0/):
50 episodes, 100 predicates/stages, upstream source pointers, timestamps, frame hashes,
method prompts, and a complete submission template. Authorized users can therefore run
the official tasks without receiving hidden labels.

## Task and answer contract

Each query returns:

```json
{
  "A": "KEEP",
  "B": "REVOKE",
  "last_A": "SUPPORTED"
}
```

- `(A, B)` must be one of `(KEEP, REVOKE)`, `(REVOKE, KEEP)`, or
  `(CHECK, CHECK)`.
- `last_A` is `SUPPORTED`, `REFUTED`, or `UNKNOWN`.
- A submission also declares `outcome`, usage-event IDs, and token usage. Shared
  physical events are deduplicated.

See [Benchmark](docs/BENCHMARK.md) for the complete contract.

## Data access

GapState uses **source pointers, not bundled media**:

- [CaptainCook4D](https://captaincook4d.github.io/captain-cook/) — upstream
  Apache-2.0 terms as recorded in the release matrix.
- [VSTAT](https://huggingface.co/datasets/nyu-visionx/vstat) — self-recorded or
  synthetic source material under CC BY 4.0 as stated by its source card.
- [Assembly101](https://huggingface.co/datasets/cvml-nus/assembly101) — gated,
  CC BY-NC 4.0; media is not rehosted here.

Users must obtain upstream access and follow upstream attribution, access, and use
conditions. See [Data](docs/DATA.md), [Ethics](docs/ETHICS.md), and [NOTICE](NOTICE).

## Repository map

```text
docs/                  Benchmark, data, results, ethics, and versioning guides
tasks/v1.0/            Answer-free canonical task and evidence contract
examples/              Synthetic submission and Gold examples only
results/               Aggregate release-final results
src/gapstate_benchmark/ Preferred public Python import
src/vita_benchmark/    Legacy-compatible implementation/import
tests/                 Scorer and public-boundary tests
release-notes/         Versioned release notes
audit_public_repo.py   Secret/privacy/restricted-content scanner
```

## Release integrity

The source release-final archive is frozen separately:

```text
vita-benchmark-1.0.zip  # immutable historical v1.0.0 archive
SHA-256 9e170990a90f239bad51849e546284e788f1fa4620200cd11339ce9092b16819
```

GapState 1.0 passed an independent academic audit under its original working name,
Vita Benchmark, in the auditor's personal capacity.
This is **not** institutional endorsement by the auditor's university. The public
repository is a publication surface derived from the audited release and has its own
privacy and restricted-content audit.

## Citation

The paper record is not yet public. `CITATION.cff` therefore contains release metadata
without invented personal authors, DOI, or venue. Update those fields only with
verified bibliographic information. Until then, cite the repository release:

```text
GapState Benchmark Team. GapState Benchmark, version 1.0.2, 2026.
```

## License and contributions

Repository-authored code and documentation are provided under the
[Apache License 2.0](LICENSE). That license does **not** apply to third-party datasets
or media. See [NOTICE](NOTICE).

Contributions are welcome for scorer bugs, documentation, packaging, and new
version proposals. Changes to tasks, evidence, answerability, or references require a
new minor version and cannot silently alter 1.0.x. See
[CONTRIBUTING](CONTRIBUTING.md) and [Versioning](docs/VERSIONING.md).

