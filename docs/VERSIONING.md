# Versioning and errata

GapState uses semantic release versions with stricter dataset rules.

## Version classes

### Patch: `1.0.x`

Allowed:

- scorer bug fixes that do not change intended semantics;
- documentation corrections;
- packaging and CI fixes;
- clarification of already frozen facts.

Every patch must report whether any published score changes. The original archive and
manifest remain available.

### Minor: `1.x.0`

Required for any change to:

- task or source selection;
- evidence;
- query or episode IDs;
- answerability;
- human reference/Gold;
- human-reference protocol;
- benchmark denominator.

A repaired task never reuses its old query ID.

### Major: `x.0.0`

Required for incompatible task contracts, metrics, or evaluation semantics.

## Erratum record

Each erratum must include:

- publication date;
- affected IDs or files;
- before and after hashes;
- reason;
- score impact;
- migration instructions;
- whether a new audit is required.

## Leaderboard binding

Every result must bind to:

- semantic version;
- exact release manifest SHA-256;
- scorer version;
- model/provider/API date;
- timeout and retry contract.

Results from different manifests must not be silently merged.

## GapState 1.0.0

Release-final source archive:

```text
SHA-256 9e170990a90f239bad51849e546284e788f1fa4620200cd11339ce9092b16819
```

The public GitHub publication has a separate generated manifest because it contains
repository-specific documentation and tests. It does not replace the release-final
archive hash above.

## GapState 1.0.1

Patch publication; canonical tasks, evidence, Gold, denominator, labels, and all
published scores are unchanged.

Changes:

- publishes the complete answer-free 50-episode/100-query execution package;
- adds deterministic evidence materialization from authorized upstream media;
- documents and implements controlled hidden-Gold evaluation requests;
- adds raw-output normalization so missing/malformed model outputs become explicit
  failures while duplicate/extra IDs still fail closed;
- clarifies component-level history effects, the author-defined offline route,
  row-level abstention utility, and the two-rater observed comparison;
- fixes editable-install CI/public-audit compatibility.

Score impact: **none**. GapState 1.0.1 remains bound to the unchanged 1.0.0 Release-final
archive and Gold.

## GapState 1.0.2

Naming-only compatibility patch. The public name changes from the original
working name **Vita Benchmark** to **GapState Benchmark**.

The following legacy identifiers intentionally remain unchanged so existing results
and scripts continue to resolve:

- `r09-*` and `r09x14-*` task/evidence IDs;
- `vita-*` JSON schema identifiers;
- the `vita_benchmark` Python import path;
- deprecated `vita-*` CLI aliases;
- immutable `v1.0.0` and `v1.0.1` release assets.

Score impact: **none**.

