# Data access and provenance

## Distribution model

GapState follows a **pointer-not-media** release model. This repository contains no video,
frame, audio, or other third-party evidence payload. Users obtain source data from the
upstream providers under upstream conditions.

The canonical answer-free task package is public in `tasks/v1.0/`. The reference and
media remain operator/upstream controlled because:

- Assembly101 access is gated and its media is not rehosted;
- hidden Gold must remain private for evaluation integrity;
- raw human responses and annotator mappings are private;
- a single repository license cannot replace three upstream licenses.

## Source datasets

### CaptainCook4D

- Project: <https://captaincook4d.github.io/captain-cook/>
- Official downloader metadata:
  <https://github.com/CaptainCook4D/downloader/blob/main/metadata/download_links.json>
- Upstream terms recorded for GapState 1.0: Apache-2.0
- GapState use: source pointers, hashes, task metadata, and aggregate statistics
- Media redistributed here: **no**

Verify the exact upstream release and attribution text when acquiring the data.

### VSTAT

- Dataset card: <https://huggingface.co/datasets/nyu-visionx/vstat>
- Revision used for source selection:
  `21b3198fb46627acea9770216a36651a407394b8`
- Upstream terms recorded for GapState 1.0: CC BY 4.0 for self-recorded or synthetic
  videos as stated by the source card
- GapState use: source pointers, hashes, task metadata, and aggregate statistics
- Media redistributed here: **no**

Users must preserve attribution and change notices required by the upstream source.

### Assembly101

- Dataset/access card: <https://huggingface.co/datasets/cvml-nus/assembly101>
- Annotations: <https://github.com/assembly-101/assembly101-annotations>
- Revision used for source selection:
  `bfc15ea5e3f0bc8f8c232af6c1b45aa137a9d967`
- Access: gated
- Upstream terms recorded for GapState 1.0: CC BY-NC 4.0
- GapState use: opaque task metadata, source pointers, hashes, and aggregate statistics
- Media redistributed here: **no**

Users must obtain authorized upstream access. The non-commercial condition applies;
this repository does not grant commercial rights.

## Counts

| Domain | Episodes | Queries |
|---|---:|---:|
| CaptainCook4D | 17 | 34 |
| VSTAT | 16 | 32 |
| Assembly101 | 17 | 34 |
| **Total** | **50** | **100** |

The total combines a 36-episode/72-query prospective base and a
14-episode/28-query extension. Source identity overlap with prior reservations was
audited as zero. Six extension tasks received same-source authoring repairs; no source
was replaced and repaired tasks received new IDs.

## What the public repository contains

- task and submission schemas;
- all 50 answer-free episode records and 100 query records;
- upstream source/version pointers, evidence timestamps, extraction rules, and evidence hashes;
- frozen prompts, profile definitions, and routing rules;
- scorer and validation code;
- aggregate benchmark and human-ceiling results;
- bootstrap summaries;
- license and access documentation;
- exact release hashes and versioning policy.

## What it intentionally excludes

- per-query hidden Gold;
- answerability decisions and canonical reference rows;
- raw human annotations;
- annotator identity or opaque-ID maps;
- per-query scored predictions and private slices;
- adjudication or follow-up receipts containing answers;
- raw provider requests/responses or service receipts;
- credentials, signed URLs, or local paths;
- restricted or third-party media.

## Evaluation requests

Authorized users can materialize official evidence from upstream media using
`tasks/v1.0/episodes.jsonl` and `gapstate-materialize`. Official hidden-Gold scoring is
requested with the repository's **Evaluation request** issue template; only metadata
and the submission SHA-256 belong in the public issue. The operator provides a private
transfer channel and returns versioned aggregate results. See
[`EVALUATION.md`](EVALUATION.md). Do not ask upstream dataset maintainers for GapState's
hidden Gold; it is maintained separately from upstream source data.

## Legal boundary

This document records release-engineering decisions, not legal advice. Users remain
responsible for checking current upstream terms, access rules, attribution, privacy,
and intended-use constraints.

