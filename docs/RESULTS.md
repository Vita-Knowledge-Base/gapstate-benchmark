# Release-final results

All quality numbers use the fixed 100-query denominator. Failures score zero.
Coverage and deduplicated cost remain separate.

## Canonical model results

| Family | Method | Joint /100 | Delivered /100 | Requests | Known tokens | Unknown usage |
|---|---|---:|---:|---:|---:|---:|
| DeepSeek | current-only | 4 | 98 | 100 | 122,152 | 0 |
| DeepSeek | full-history images | **52** | 99 | 100 | 221,146 | 0 |
| DeepSeek | structured write-once | 47 | 96 | 150 | 172,630 | 0 |
| DeepSeek | selective escalation | 50 | 100 | 168 | 236,557 | 0 |
| GLM | current-only | 11 | 100 | 100 | 100,081 | 0 |
| GLM | full-history images | **48** | 99 | 100 | 178,645 | 0 |
| GLM | structured write-once | 43 | 100 | 150 | 146,732 | 0 |
| GLM | selective escalation | 46 | 100 | 181 | 201,867 | 0 |
| Tencent Hy4 | current-only | 4 | 33 | 100 | 69,061 | 67 |
| Tencent Hy4 | full-history images | **15** | 16 | 100 | 35,910 | 84 |
| Tencent Hy4 | structured write-once | 12 | 12 | 150 | 76,998 | 109 |
| Tencent Hy4 | selective escalation | **18** | 19 | 238 | 92,821 | 190 |
| Task-feature router | routed GLM context | **48** | 99 | 106 | 172,019 | 0 |

Hy4 known-token totals are not clean efficiency evidence: most calls have unknown
usage because they did not complete under the frozen 60-second, zero-retry contract.

## History versus current-only

The bootstrap artifact stores `current - history`; the table below reverses the sign
for readability.

| Family | Pair current→history | Past A current→history | Joint current→history | Delivered current→history | Joint gain 95% CI |
|---|---:|---:|---:|---:|---:|
| DeepSeek | 62→74 | 14→63 | **4→52** | 98→99 | `[+36,+60]` pp |
| GLM | 58→60 | 19→65 | **11→48** | 100→99 | `[+25,+49]` pp |
| Tencent Hy4 | 27→15 | 6→16 | **4→15** | 33→16 | `[+3,+21]` pp |

Providing historical evidence improves exact joint recovery under GapState's contract,
primarily by improving the historical `past_A` field. Current-only is intentionally
not permitted to infer unseen history from task order or common sense; it should report
`UNKNOWN` when no earlier visual observation is supplied. These results therefore do
**not** show that history universally improves current-frame A/B recognition, or that
the tested services autonomously maintain persistent memory.

## Task-feature route

Compared with GLM full-history images:

| Item | Full history | Task-feature route | Route delta |
|---|---:|---:|---:|
| Joint | 48/100 | 48/100 | 0 |
| Delivered | 99/100 | 99/100 | 0 |
| Known tokens | 178,645 | 172,019 | **−6,626** |
| Requests | 100 | 106 | **+6** |
| Corrections / regressions | — | 0 / 0 | — |

This supports a benchmark-specific token/request trade-off under an
**author-defined frozen task-feature route**. It is an offline recombination of the
measured GLM paths, not a learned online routing-accuracy, latency, or monetary-cost
result.

## Compact-history text

Compact-history text is a completed **post-main-sweep preregistered addition** on the
72-query base:

| Family | Compact joint | Delivered | Full-history joint | Compact end-to-end known tokens |
|---|---:|---:|---:|---:|
| DeepSeek | 39/72 | 71/72 | 39/72 | 118,234 |
| GLM | 38/72 | 72/72 | 36/72 | 110,121 |
| Tencent Hy4 | 14/72 | 34/72 | 10/72 | 65,417 |

It was not part of the original main-sweep contract and must be marked accordingly.

## Two-rater observed comparison

Two additional humans completed all four profiles over the same 100 queries:

| Profile | C1 joint | C2 joint | C1/C2 exact agreement |
|---|---:|---:|---:|
| current-only | 14 | 14 | 100/100 |
| full-history images | 85 | 85 | 100/100 |
| task-feature route | **86** | **86** | 100/100 |
| oracle human past fact | **95** | **95** | 100/100 |

The two raters produced identical complete tuples in all four profiles. This is an
observed two-rater comparison, not a population-level human upper bound or proof of
independent causal effects. The profiles were completed in a fixed order, and
current-only instructed `last_A=UNKNOWN`. The oracle is non-deployable. Human quality,
coverage, and agreement are valid, but
comparative wall-clock claims are prohibited: Base C1 and Extension C2 contain
near-zero non-route active-time telemetry.

## Reference quality

- 81 `ANSWERABLE`
- 19 `RESOLVED_ABSTENTION`
- 0 `UNRESOLVED`
- 0 episode-level `last_A` conflicts

Combined domain-qualified pre-adjudication pair agreement:

- CaptainCook4D: 34/34
- VSTAT: 27/32
- Assembly101: 33/34

The extension-only VSTAT agreement was 6/8 and remains disclosed. Adjudication never
rewrites pre-adjudication agreement.

## Model identity boundary

Experiments used Tencent Cloud TokenHub on 2026-12-06:

- `deepseek/deepseek-flash`
- `glm-5.3-flashx`
- `hy4`

`deepseek/deepseek-flash` is a moving alias; the underlying provider snapshot was not
frozen. Report the API model ID and run date rather than inventing a finer snapshot.

## Machine-readable aggregates

See:

- `results/combined-summary.json`
- `results/combined-bootstrap.json`
- `results/combined-route-analysis.json`
- `results/human-ceiling-summary.json`
- `results/human-ceiling-agreement.json`
- `results/human-ceiling-timing-audit.json`

