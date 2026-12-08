# Contributing

Thank you for helping improve GapState.

## Good contributions

- scorer tests and bug reports;
- documentation and accessibility improvements;
- packaging and CI fixes;
- reproducibility checks;
- proposals for new domains, methods, or benchmark versions;
- responsible reports of leakage or restricted-content exposure.

## Before opening a pull request

```bash
python -m unittest discover -s tests -v
python audit_public_repo.py .
```

Both commands must pass.

## Public-boundary rules

Never commit:

- hidden Gold or canonical reference rows;
- raw human responses;
- annotator identity/opaque-ID maps;
- restricted media or extracted frames;
- per-query private scored predictions;
- provider request/response receipts;
- API keys, tokens, signed URLs, or credentials;
- machine-specific absolute paths.

Use synthetic examples in tests.

Evaluation access requests should use the dedicated issue form. Do not place
submissions, restricted media, credentials, provider receipts, or suspected hidden
labels in public issues.

## Dataset changes

Do not submit a “fix” that silently changes a 1.0 task, reference, answerability class,
or denominator. Such changes require:

1. a proposal explaining motivation and expected score impact;
2. new IDs for repaired tasks;
3. a new minor version;
4. renewed human validation and relevant audits.

## Pull-request checklist

- [ ] Scope is described.
- [ ] Tests pass.
- [ ] Public audit passes.
- [ ] No private/restricted artifact is included.
- [ ] Documentation and release notes are updated.
- [ ] Score or manifest impact is stated.
- [ ] Third-party attribution is preserved.

## Style

- Python 3.10+;
- standard library preferred;
- deterministic output;
- explicit fixed denominators;
- fail closed on malformed submissions;
- no network access in tests.

## Conduct

Be respectful of contributors, annotators, upstream dataset teams, and users. Do not
publish suspected private data in an issue. Use the security process for sensitive
reports.

