# Ethics, privacy, and responsible use

## Human contributors

The release used independent human annotation, domain-qualified review, adjudication,
and two additional human-ceiling evaluators. Contributors were recruited from
university doctoral students in relevant areas, participated voluntarily without
compensation, could refuse or withdraw, gave oral consent, and were told outputs would
be aggregated anonymously. No real names are stored in the release artifacts and roles
did not overlap.

No institutional IRB or ethics consultation was obtained. The withdrawal procedure did
not separately formalize deletion of historical submissions. These are limitations,
not evidence of institutional approval or exemption.

## Independent audit

GapState 1.0 passed a technical and process audit by an independent academic auditor. The
auditor acted in a personal academic capacity. The audit does not constitute
institutional endorsement, legal advice, or ethics-board approval.

## Privacy

The upstream task videos may depict hands, body portions, voices, or task performance.
GapState does not require identity inference and must not be used for:

- biometric identification;
- employee or student surveillance;
- covert monitoring;
- high-stakes automated decisions about people;
- unsupported inference of actions that occurred outside the observed evidence.

This repository excludes media, raw annotations, annotator mappings, and credentials.

## Ambiguity and abstention

Occlusion, off-frame action, and insufficient evidence are central to the task.
`CHECK/CHECK` and `UNKNOWN` are valid semantic outputs. Deployments should preserve
abstention instead of forcing an unsupported state.

## Source and license constraints

CaptainCook4D, VSTAT, and Assembly101 retain their own terms. In particular,
Assembly101 is gated and recorded as CC BY-NC 4.0. No third-party media is distributed
in this repository, and the repository's Apache-2.0 license does not grant rights to
upstream content.

The source/license matrix is release documentation, not a legal opinion. Users must
evaluate their own access, redistribution, attribution, and commercial-use status.

## Model/service caveats

The benchmark evaluates systems under a frozen operational contract that includes
timeouts and zero retry. Canonical scores therefore reflect both reasoning and
deployability under that contract. Low coverage cannot be interpreted as pure
reasoning inability, and low known-token totals with unknown usage cannot establish
efficiency.

## Human-ceiling timing

Human quality, coverage, and agreement are reportable. Comparative wall-clock claims
are not authorized because two evaluator/partition blocks have unreliable near-zero
non-route active-time telemetry.

## Generalization

GapState 1.0 has 50 episodes across three task-centered domains. It does not establish
performance for arbitrary long videos, all physical tasks, all languages, all sensors,
robot control, fairness across demographic groups, or safety in deployment.

## Reporting concerns

Report privacy, licensing, participant-welfare, data-leakage, or benchmark-integrity
concerns through the team's repository security channel as described in
`SECURITY.md`. Avoid opening public issues that expose private references, identities,
or restricted source locations.

