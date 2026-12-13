# Beta server telemetry — December 13, 2026

Read-only pull from the public store service (`outloud-store` on VM `outloud-team07`) on December 13, 2026, 11:03 KST, through `az vm run-command`. No service was restarted or changed.

## Sources and window

| Source | Covers | Window used |
| --- | --- | --- |
| PostgreSQL rows (`created_at`, `queued_at`, `finished_at`) | Uploads, rehearsals, Live segments, AI jobs and their durations | December 7, 00:00 – December 11, 23:59 KST (beta week) |
| API request-timing log (`timing {...}` lines, PR #75) | Per-request server time, status and route template | December 13, 00:05 – 11:03 KST only |

The `api` container was recreated on December 13 at 00:05 KST for the Build 102 server (image `deletion-20261213-650fe3d`). Docker logs are kept per container, so request-timing lines from the beta week were removed with the old container. nginx and Caddy access logs are disabled by design. Request-level timing for December 7–11 is therefore unavailable; job-level durations for that week come from the database.

The database counts include every installation that used the public service, including team members' own phones. Rows deleted by users after the beta week are not counted.

## Feature usage, December 7–11 KST

| Feature | Count | Outcome |
| --- | ---: | --- |
| Installations seen since December 7 | 23 | of 65 enrolled in total |
| PDF decks uploaded | 27 | from 11 installations |
| Rehearsal recordings (attempts) | 64 | 63 completed, 1 pending; from 10 installations |
| Recordings per day | Dec 7: 8 · Dec 8: 1 · Dec 9: 0 · Dec 10: 27 · Dec 11: 28 | |
| Recorded audio | 65.1 min | median take 29.5 s, longest 10 min 51 s |
| Live capture sessions | 56 | |
| Live segment uploads | 143 | 143 transcribed (100%) |
| Whole-recording transcription requests (Scribe) | 7 | 7 received; median 1.1 s, p90 2.3 s |
| Live per-slide assessments | 74 | 74 completed |
| Feedback v3 runs | 20 | 20 completed, 0 failed |
| Feedback v3 model calls | 60 | 60 HTTP 200 |
| Q&A question generation | 20 | 19 completed, 1 waiting for slide profiles |
| Spoken Q&A answers | 6 | 4 answer-feedback jobs completed |
| Slide cue/profile jobs | 28 | 24 completed, 4 failed (`invalid_descriptions`) |
| Display translations prepared | 348 | |
| Transcript corrections saved | 0 | |

## AI response time, December 7–11 KST

| Measure | n | Median | p90 | p95 | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| Feedback v3 run, queued → finished | 20 | 11.2 s | 41.4 s | 56.0 s | 87.5 s |
| Feedback v3 model call, submitted → completed | 60 | 9.3 s | 22.9 s | 27.6 s | — |
| Q&A/feedback job, queued → completed | 22 | 10.0 s | 68.1 s | — | — |

`beta_feedback_timing --since 2026-12-07 --until 2026-12-13` reports 33 feedback runs, 0 failed, median 9.2 s and p90 24.8 s. All-time: 47 runs, 0 failed.

## API request timing, December 13, 00:05–11:03 KST

Health and readiness probes (2,564) are excluded.

| Measure | Value |
| --- | --- |
| Requests | 1,445 |
| 5xx responses | 0 |
| Median / p90 / p95 / max | 77 / 793 / 1,182 / 3,479 ms |
| Requests over 500 ms | 323 (22%) |

| Route (top 15 by count) | n | Median ms | p95 ms | 5xx |
| --- | ---: | ---: | ---: | ---: |
| `GET attempts/{id}/selected-feedback-run/{run_id}/` | 341 | 57 | 181 | 0 |
| `GET localization/prepared/{kind}/{resource_id}/` | 266 | 59 | 129 | 0 |
| `GET attempts/{id}/feedback-run/` | 206 | 69 | 117 | 0 |
| `GET decks/{id}/profiles/` | 200 | 681 | 1,644 | 0 |
| `GET attempts/{id}/audience-qa/` | 185 | 801 | 2,609 | 0 |
| `GET attempts/{id}/qa-answer/` | 63 | 33 | 90 | 0 |
| `GET attempts/{id}/capture/` | 59 | 31 | 96 | 0 |
| `POST localization/prepared/` | 30 | 90 | 222 | 0 |
| `POST attempts/` | 15 | 37 | 90 | 0 |
| `POST attempts/{id}/qa-answer/` | 15 | 59 | 136 | 0 |
| `POST attempts/{id}/capture/` | 10 | 81 | 133 | 0 |
| `GET attempts/{id}/` | 10 | 32 | 102 | 0 |
| `POST attempts/{id}/segments/{sequence}/` | 8 | 67 | 173 | 0 |
| `GET presentation-contexts/{id}/` | 7 | 27 | 71 | 0 |
| `GET incremental/capabilities/` | 5 | 13 | 20 | 0 |

13 of the top 15 routes meet the 500 ms target at p95. The two slower routes are `GET decks/{id}/profiles/` and `GET attempts/{id}/audience-qa/`, which the app polls for AI-generated slide cues and audience questions. The time spent inside these two handlers was not profiled. These requests come from post-beta team testing of the Build 102 candidate, not from beta testers.

## Commands

The pull script and its outputs are kept in the team's local evidence folder (`telemetry-test-evidence/api-timing/final-2026-12-13/`). The API timing section reuses `pull-api-timing.sh`; the database section runs a read-only `manage.py shell` aggregation over the models listed above.
