# Versioning and errata

Vita uses semantic release versions with stricter dataset rules.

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

## Vita 1.0.0

Release-final source archive:

```text
SHA-256 77a71c952a5774ee07c55fc424324d391fe94eb298ac4efc6bd956916399f9ca
```

The public GitHub publication has a separate generated manifest because it contains
repository-specific documentation and tests. It does not replace the release-final
archive hash above.

