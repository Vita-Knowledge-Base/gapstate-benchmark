# Security and sensitive-data reporting

## Supported versions

Security and privacy fixes are accepted for the latest `1.0.x` release.

## Report privately

Use the repository's
[private security advisory](https://github.com/Vita-Knowledge-Base/gapstate-benchmark/security/advisories/new).
If that feature is unavailable, contact the repository owners through the team's
verified private channel. Do not open a public issue for sensitive reports.

Report:

- hidden-reference leakage;
- raw human response or identity exposure;
- restricted-media inclusion;
- credentials, tokens, signed URLs, or provider payloads;
- absolute local paths that reveal private infrastructure;
- scorer vulnerabilities that expose Gold or permit denominator manipulation;
- license/access boundary violations.

Include the affected file, version/manifest hash, reproduction steps, and the minimum
necessary evidence. Do not attach private Gold or third-party media.

## Response

Maintainers should:

1. acknowledge the report;
2. preserve the affected release for provenance without continuing distribution;
3. assess private-data and score impact;
4. rotate credentials when applicable;
5. issue a patch or new minor version according to `docs/VERSIONING.md`;
6. publish an erratum without exposing the sensitive payload.

This policy is not a promise of a specific response time until the team publishes an
official security contact.

