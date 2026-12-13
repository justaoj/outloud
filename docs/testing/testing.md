# Testing Documentation

Team 07 · OutLoud · Final · December 13, 2026

**Contents.** [Final evidence update](#final-evidence-update--december-13-2026) (builds, final tests and coverage, beta testing, beta fixes) · [Iteration 5: UAT Cycle 2 and alpha testing](#iteration-5-evidence-update--december-4-2026) · [Coverage commands](#coverage-on-main) · [Iteration 3](#iteration-3-evidence-update--november-5-2026) and [Iteration 4](#iteration-4-evidence-update--november-20-2026) updates · [1. Responsibility and schedule](#1-test-responsibility--schedule-iteration-2) · [2. Unit and integration testing](#2-unit-testing--integration-testing-starting-from-iteration-2) · [3. AI module testing](#3-ai-module-testing-starting-from-iteration-3) · [4. Acceptance testing](#4-acceptance-testing-starting-from-iteration-3) · [5. Alpha and beta testing](#5-alpha--beta-testing-iteration-5)

## Final evidence update — December 13, 2026

This update closes Iteration 5 with the beta week (December 7–11), the final automated test and coverage results, and the fixes made from beta feedback.

### Builds under test

| Build | Source | Status |
| --- | --- | --- |
| Build 99 | [`dd20a7e`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/dd20a7e023bc26ce7debbc01180de7b240d0fcf9), PR #73 | Approved by ONE Store and released in South Korea on December 4, 16:53 KST. |
| Beta build | Build 100 line with Slide Review preloading | Posted in `#testing-team07` on December 6, 23:11 KST as `OutLoud-Android-Beta-2026-12-07-arm64.apk`; used for the December 7–11 beta. |
| Build 101 | [`6eac59e`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/6eac59e1578eb96e35d0b03e3a022cd35b563366), tag `outloud-onestore-v101-20261210`, on `main` at [`9d99edf`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/9d99edf) | Submitted to ONE Store review on December 7 with automatic release on approval. |
| Build 102 candidate | Branch `claude/project-thread-1wga51`, latest CI-verified commit [`53af5be`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/53af5be) | Beta fixes listed below. Its server part (`650fe3d`) runs on the public service since December 13, 00:05 KST. |

### Automated tests and coverage

GitHub Actions runs the full suites, type checking, lint, migration checks, the Android JavaScript export and the coverage gates on every push.

| Build | CI run | Mobile tests | Backend tests (PostgreSQL) |
| --- | --- | --- | --- |
| `main` `9d99edf` (Build 101) | [48753899813](https://github.com/snuhcs-course/swpp-2026-project-team-07/actions/runs/48753899813), Dec 11 | 918 passed, 0 failed, 0 skipped | 850 passed, 0 failed, 1 skipped |
| Build 102 candidate `53af5be` | [49053320773](https://github.com/snuhcs-course/swpp-2026-project-team-07/actions/runs/49053320773), Dec 13 | 934 passed, 0 failed, 0 skipped | 867 passed, 0 failed, 1 skipped |

Coverage on `main` `9d99edf`, December 11, 2026 (line / branch):

| Component | Target | October 22 | December 11 | Result |
| --- | --- | --- | --- | --- |
| Mobile logic and storage | 85% / 75% | 80.73% / 86.26% | **91.67% / 86.93%** | Pass |
| Mobile screens and components | 70% / 60% | 61.78% / 70.89% | **85.91% / 81.57%** | Pass |
| Backend logic and services | 85% / 75% | 94.67% / 87.84% | **93.88% / 87.59%** | Pass |
| Backend API and runtime | 80% / 70% | 87.62% / 78.00% | **91.15% / 84.25%** | Pass |

All four groups now meet their targets. The two mobile groups, which missed their line targets in October, gained 10.9 and 24.1 points of line coverage. The Build 102 candidate also passes all four gates (mobile 91.68% / 87.01% and 85.94% / 81.63%; backend 93.98% / 87.73% and 91.50% / 84.81%). Type checking, collector validation, Django system and migration checks, and the Android export passed; lint reports one unused-variable warning.

![Mobile coverage groups, December 11](evidence/coverage-2026-12-11/mobile-groups.png)

![Backend coverage groups, December 11](evidence/coverage-2026-12-11/backend-groups.png)

Native reports: [mobile c8](evidence/coverage-2026-12-11/mobile-native.png) · [backend coverage.py](evidence/coverage-2026-12-11/backend-native.png) · group data: [mobile](evidence/coverage-2026-12-11/mobile-groups.json), [backend](evidence/coverage-2026-12-11/backend-groups.json). Reproduce with the [coverage commands](#coverage-on-main).

### Beta testing — December 7–11, 2026

**Setup.** The course assigned the same three testers as the alpha test. Testers installed the beta APK on their own Android phones beside the ONE Store app and used it during the week. Testers reported problems in the channel or through **Report a problem** (prefilled with the current screen from Build 101). Diagnostics (Firebase Analytics and Crashlytics: crashes, app-not-responding events, feature use, task outcomes and timing) are off by default and run only for testers who opt in. Events carry fixed names and outcomes, never recordings, slides, text or names.

**Server telemetry.** The public service's database records what was actually used during the beta week. The counts include team members' own phones. [Full tables and method](evidence/beta-server-telemetry-2026-12-13.md)

| Feature, December 7–11 | Count | Outcome |
| --- | ---: | --- |
| PDF decks uploaded | 27 | from 11 installations |
| Rehearsal recordings | 64 | 63 completed (98%), 65 minutes of audio |
| Live segment uploads | 143 | 143 transcribed (100%) |
| Feedback v3 runs | 20 | 20 completed, 0 failed |
| Feedback v3 model calls | 60 | 60 succeeded |
| Q&A question sets generated | 20 | 19 completed, 1 waiting for slide profiles |
| Spoken Q&A answers | 6 | 4 answer-feedback jobs completed |
| Slide cue/profile jobs | 28 | 24 completed, 4 rejected by output validation |

Use rose at the end of the week: 27 recordings on December 10 and 28 on December 11, the days before the poster deadline.

**Response time.** AI feedback for a whole rehearsal finished in a median **11.2 s** (p90 41.4 s, n = 20); a single model call took a median 9.3 s (p95 27.6 s, n = 60). Request-level timing is logged per API container. The container was replaced on December 13 for Build 102, so request timing is available only for December 13, 00:05–11:03 KST: 1,445 requests, **0 server errors**, median 77 ms. 13 of the 15 most frequent routes meet the 500 ms target at p95. Overall p95 is 1,182 ms because two polling routes for AI cues and audience questions take a median 681 ms and 801 ms; these are the next performance target.

**Tester feedback.** Two testers posted written beta reports in `#testing-team07`. Tester A used OutLoud to rehearse their own poster talk during the week.

> “말한 내용의 전사 능력, 설명이 빠진 파트가 있을 때 해당 부분을 찾아주는 피드백은 실제로 크게 유용했습니다.” — Tester A
>
> “발표 자료에 대해 주어지는 질문도 실제로 나올만한 질문이어서 대비하는 데에 도움이 되었습니다.” — Tester A
>
> “내 발표를 문장 별로 다시 들을 수 있고, 슬라이드와 함께 보며 검토할 수 있다는 점에서 굉장히 유용했습니다.” — Tester B

Both described the app as useful for real preparation. Strengths named: transcription accuracy, feedback that finds missing explanations, “try saying it like this” examples, realistic audience questions, and sentence-by-sentence playback beside the slide.

### Beta findings and fixes

| # | Finding (tester) | Change in the Build 102 candidate | Verification |
| --- | --- | --- | --- |
| BT1 | Overall Review could not scroll to its last lines (B). | Review pages 2+ scroll on Android ([`3444cf9`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/3444cf9)); a drag that reaches the end of a scrolling box continues into the page swipe ([`be4fda5`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/be4fda5)); feedback steps never cut mid-line ([`9b8f69a`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/9b8f69a)). | Screen tests in CI; device retest by the team. |
| BT2 | Slide feedback swipes became slow after many recordings (A). | Feedback is rebuilt only when its inputs change, cached reads survive unrelated writes, and finished results are not refetched on open ([`b0347c5`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/b0347c5), [`4119646`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/4119646)); slide thumbnails decode up front ([`750328f`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/750328f)). | Unit and screen tests in CI. |
| BT3 | Audience Q&A was hard to find (B). | Hint bars on the review pages name where each swipe goes, including Q&A ([`b4a9d19`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/b4a9d19), [`abb3336`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/abb3336), [`6b0d614`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/6b0d614)). | Screen tests in CI. |
| BT4 | Questions quoted one point and asked about another (B). | Questions stay on the point they quote ([`c294a5d`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/c294a5d)). | Backend tests in CI; question quality not re-rated by testers. |
| BT5 | Some gestures gave no immediate visual response (B). | Review pages and Listen back follow the finger and settle on a flick; swipe thresholds and transitions are consistent app-wide ([`4ae4bb5`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/4ae4bb5), [`bcf5eba`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/bcf5eba), [`83b61b2`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/83b61b2), [`6b0d614`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/6b0d614)). | Screen tests in CI. |
| BT6 | Scores felt strict; after fixing one issue, new issues appeared (A). | Title and closing slides now have their own rubric ([`c294a5d`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/c294a5d)). The content-slide rubric is unchanged. | Open: rubric calibration needs the human–AI score comparison (§3). |

The candidate also closes three earlier design limitations: Back while recording now asks to save, discard or keep recording; deleting a presentation removes its server data ([`635abd5`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/635abd5), [`650fe3d`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/650fe3d)); and each phone is limited to two hours of transcribed audio per day ([`84a0ffa`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/84a0ffa)).

### Limits

- Two of the three assigned beta testers posted written feedback. No formal post-beta interviews were held.
- Crash, ANR and task-completion events exist only in the opt-in Firebase project; they are reported with the release decision in the Release Readiness Report.
- Request-level timing for December 7–11 was lost with the replaced container; AI job durations for that week come from the database.
- Beta fixes are verified by automated tests; no tester has rerun them on the candidate.

## Iteration 5 evidence update — December 4, 2026

### Cycle 2 UAT results and feedback

The Cycle 2 summary reports 63/76 accepted steps for Tester 1 and 68/76 for Tester 2. 

| Tester | Accepted (reported) | Rejected (worksheet) | Not tested (worksheet) | Main finding |
| --- | ---: | ---: | ---: | --- |
| Tester 1 | 63/76 | 2 | 9 | Old/New take switching lagged and did not transition reliably; transcript and review content could overlap while scrolling; update controls were unclear; changing the audience did not produce noticeably different Q&A. |
| Tester 2 | 68/76 | 1 | 5 | The supplied summary reports that feedback did not update. The tester worksheet’s rejected Q&A row says the result remained “emerging” and did not appear. |


The UAT feedback groups the remaining issues into bugs, audience behavior and UI clarity. The reported bugs were lag while replacing an old take and transcript/review layers overlapping during scroll. Testers asked for custom audience descriptions and Q&A that reflects an audience change. They also found the Cue and Record icons, Q&A entry point, “Tap to update” action, feedback/question update controls and generation status unclear.

Representative comments (Korean, verbatim):

> “이전 녹음과 새 녹음 사이를 옮겨갈 때 화면이 버벅거리고 제대로 전환이 되지 않는 문제가 있습니다.”
> “스크롤을 하다가 transcript 화면과 전체 피드백 화면이 겹쳐 보이는 버그가 있습니다.”
> “다른 청중들을 입력할 수 있으면 좋겠습니다.”
> “기존 청중의 Q&A과 별로 다르지 않은 질문이 나옵니다. (새로운 청중이 고려되었다는 느낌을 받지 못했습니다)”


Source: [Cycle 2 user stories](https://docs.google.com/spreadsheets/d/1Cgv01ChQ8Kkxf2cPh_sQf2blVMMV2QJ7aUWwFB3nPM8/edit?gid=447169285#gid=447169285) 

### Alpha testing results — November 30, 2026

Three first-time testers completed the five scenarios in the Alpha Testing workbook: transcription/recording, AI feedback, AI scoring, speech habit analysis, and Q&A with target audience. The recorded System Usability Scale scores were 67.5, 77.5, and 85.0; the sample is three testers and is not treated as a general usability measure.

| Tester | Scenario outcomes | SUS score |
| --- | --- | ---: |
| Tester 1 | 4 unaided; 1 with difficulty | 67.5 |
| Tester 2 | 3 unaided; 2 with difficulty | 77.5 |
| Tester 3 | 4 unaided; 1 with difficulty | 85.0 |

Feedback was positive about speech-linked advice, transcripts and usefulness of Q&A answer feedback. Reported friction included a hard-to-find Q&A entry point, similar questions after changing the audience, unclear slide-score criteria and a missing first-slide score that confused the next task. One tester observed review statistics marked pending while the transcript was available in Listen back; the speech metrics appeared the following morning. Another reported that screen lock seemed to stop recording. Testers also asked for clearer consent timing, less repetitive slide-by-slide feedback navigation, and more explanation of how slide scores are calculated. These are tester observations, not independently reproduced defects.

Source: [Alpha Testing workbook](https://docs.google.com/spreadsheets/d/1fELj5HecpkmochjR30NteAFvyFtfPWZFtb-Ic091qFw/edit?gid=1744863394#gid=1744863394) 

### Key findings

- **Recording and review flows had friction.** UAT reported lag when replacing takes and overlapping Transcript/Review screens while scrolling. Alpha testers also reported a missing first-slide score and speech metrics that appeared later; these reports need reproduction.
- **Audience Q&A and its controls need clearer behavior.** UAT and Alpha feedback both said questions did not noticeably change with the audience. Testers also had difficulty finding Q&A and understanding update controls and progress.
- **Alpha scenarios were completed with varied effort.** Three first-time testers completed five scenarios each; recorded SUS scores were 67.5, 77.5, and 85.0. Some scenarios required difficulty, and testers asked for clearer slide-score criteria, consent timing, and less repetitive navigation.

### Follow-up actions

| Follow-up action | Verification to record |
| --- | --- |
| Reproduce and address old/New take switching lag and Transcript/Review overlap while scrolling. | Retest take replacement and scroll through Transcript and Review on the target build; attach steps and results. |
| Verify feedback refresh and make feedback/Q&A update controls and generation progress clear. | Confirm feedback refreshes after an update and show an understandable in-progress/completed state in a first-use retest. |
| Check audience editing and audience-specific Q&A behavior. | Compare generated questions for different audience descriptions using the same presentation; record whether the questions reflect the change. |
| Verify slide-score availability and explain the scoring criteria. | Confirm every slide, including the first, displays its score and explain how the score is derived before practice. |
| Complete the matched-audio AI/human score comparison required by the Cycle 2 story. | Have a human independently score the same saved audio with the same rubric; record the score difference against the ±10-point criterion. |



### Build 99 release testing

The `release/outloud-onestore-v99` source includes a new ONE Store app package and version code 99, transcript-preview playback/browsing behavior, and changes to slide rotation, Home loading, score presentation, and Review states. The v99 source adds automated screen tests for several of these interactions, but this testing record has no device results for the signed AAB or ONE Store-delivered build. Use the [ONE Store release checklist](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/dd20a7e023bc26ce7debbc01180de7b240d0fcf9/docs/one-store-release.md#verify-the-signed-file-and-submit) and record build, device, result, and evidence for these checks:

| Check | Expected result and evidence | Status |
| --- | --- | --- |
| Install the signed AAB through the intended ONE Store route. | Confirm package `com.team07.outloud.store`, version `0.1.0` / version code `99`, successful launch, and the upload/store signing certificate details. Retain install and listing evidence. | No device/store result recorded. |
| Check coexistence with the original app. | Install both packages; confirm each opens its own local presentation library and the new package starts with a fresh library. | No device result recorded. |
| Verify first launch and privacy choices. | Decline coaching uploads and confirm local recording/playback still works; then explicitly enable coaching and verify the online workflow and its provider receipt/lifetime ledger. | No device result recorded. |
| Exercise the bundled and imported rehearsal flows. | Open the bundled seven-slide Seoul deck at the title, a middle slide, and the last slide; check grounded cues on content slides. Import a different multi-slide PDF, record a short rehearsal, verify transcript and score, then generate and answer Q&A; retain provider-receipt and lifetime-ledger evidence. | No device result recorded. |
| Exercise transcript preview playback on-device. | Tap a dimmed preview and confirm playback starts at that passage; swipe to browse without starting playback; check the message when the slide's audio is unavailable and test across takes. | Automated source tests exist; no device result recorded. |
| Exercise portrait/landscape transitions and Settings return. | Rotate with a slow or failed slide-image load; confirm the correct slide and controls remain visible through the transition, then return from Settings with the footer available. | Automated source tests exist; no device result recorded. |
| Check cold start and score/review states. | Confirm the empty-library view does not flash before saved presentations load, Home metrics remain aligned as scores change, and Review clearly says “Not recorded” when that slide has no audio. | Automated source tests exist; no device result recorded. |

Outcome: ONE Store approved Build 99 and released it in South Korea on December 4, 16:53 KST. On December 6, the Build 100 test APK from ONEconsole was installed on a USB-connected Galaxy S25 and its checksum verified. The rows above were not run as a separate checklist; the beta week and the [final update](#final-evidence-update--december-13-2026) supersede them.

## Coverage on main

GitHub Actions measures line and branch coverage and enforces the [four group targets](../../tools/coverage-policy.json). The mobile and backend jobs upload their coverage reports after the checks run.

The public AI budget and charge models count toward backend logic coverage. Its ledger initialization migration counts toward backend API and runtime coverage.

From `mobile/` with Node 24 and Python 3 available:

```sh
npm ci
node tools/validate-coverage.mjs
npm run test:coverage
```

From `backend/` with the test dependencies and a disposable PostgreSQL database as described in the [environment setup](#environment-and-commands):

```sh
python -m pip install -r requirements-test.txt
python -m coverage run manage.py test --noinput
python -m coverage json
python -m coverage html
python ../tools/coverage_report.py backend --check
```

Open `coverage/groups.html` in either directory for the targets and results. The latest results (December 11, all four groups passing) are in the [final update](#automated-tests-and-coverage). The archived Iteration 2 instructions and results below describe the October snapshot.

## Iteration 3 evidence update — November 5, 2026

The [dated reconciliation](evidence/iteration-3-reconciliation-2026-11-05.md) separates main/PR31, published v8, the release-reported backend v2.4 repair and unreleased local candidates. The published demo includes first-Redo repair, selected PR34 UI, combined v7 fixes and targeted v8 recovery. Earlier statements below that B09 remains unmerged describe main administration, not absence from the demo.

The October coverage percentages and teammate reports below remain unchanged historical evidence. V8 release checks and the later English/Korean phone smoke cover bounded operational cases; no current coverage measurement, full UAT, calibrated scoring or human usefulness acceptance is claimed. This documentation task ran documentation checks only.

## Iteration 4 evidence update — November 20, 2026

This update combines the classic automated and manual checks with the new checks recorded during Iteration 4. The [Iteration 4 testing notes](https://docs.google.com/document/d/1N6EU8jcLnEaCquKc7DqqpKhecuA4EqrPyNQKjgrHNDk/edit) and the [dated Android phone record](evidence/incremental-phone-test-2026-11-15.md) are the sources. Results below retain the test type and limits: an executed test is not evidence of unmeasured accuracy or human acceptance.

### Classic regression tests and Android checks

The v10 source regression run reported **669 mobile tests** and **710 backend tests on PostgreSQL**, all passing with zero skips. Type checking, lint, Django checks and migration consistency also passed. This is a test-count result, not a new coverage measurement; the Iteration 2 coverage percentages above remain historical. The separate Azure image check records 710 backend tests with 27 expected SQLite skips, so that SQLite result is not combined with the PostgreSQL run.

Agent-operated phone checks on a Samsung SM-S918N running Android 16 covered both the original After Stop path and Live feedback. The v10 After Stop take retained a playable 41,814 ms M4A and 107 transcript words, with one whole-audio Scribe request and three completed feedback calls. The Live take retained 45,900 ms across two segments and 108 words; feedback appeared before Stop while the server still reported `stopped:false`. The full playback PCM matched segment audio. Two segment transcription calls and three feedback calls completed, with no whole-audio Scribe request. Q&A tap controls and cue offline/retry states were also checked. The detailed [phone record](evidence/incremental-phone-test-2026-11-15.md) includes earlier outage recovery, revisits and nine-segment continuity checks.

These were agent-operated checks using generated speech and real provider calls. They verify specific flows and audio handling, not human usability, Korean performance, scoring quality or broad production reliability. The playback-end event was not observed in the final v10 player check; PCM completeness was checked separately.

### Scoring repeatability and output handling — November 12

Injoon ran three attempts with the current and proposed rubric on ten presentations. The exploratory results show score variation and several non-score outcomes:

| Presentation | Current rubric | Proposed rubric |
| --- | --- | --- |
| Library return point | 80 / 76 / 80 | No grade / No grade / No grade |
| Gym refill station | 67 / 64 / 67 | 59 / No grade / 64 |
| Duplicate photo | 77 / 83 / 81 | 61 / 64 / 67 |
| Campus shuttle | 74 / No grade / 80 | 76 / 78 / 76 |
| Courtyard garden | 67 / 75 / 75 | 68 / 65 / 66 |
| Dataset Exchange | 68 / 66 / 69 | 62 / 64 / 66 |
| CSS architecture | Output cap / Output cap / Output cap | Output cap / Output cap / Output cap |
| Media synchronization | 70 / 68 / 65 | 65 / 65 / 63 |
| Sports broadcasting | 72 / 72 / 70 | 66 / 62 / 61 |
| OpenEXR for machine learning | 77 / 79 / 81 | 68 / 69 / Evidence rejected |

The notes describe the scores as appearing “consistent,” but no repeatability threshold, reference grades, blinded human ratings or statistical analysis was supplied. “No grade,” “Output cap” and “Evidence rejected” are outcomes, not zero scores. This is an exploratory comparison and does not establish rubric validity or that the proposed rubric is better.

### AI processing-time benchmark — November 17

Seoyeon compared the old sequential pipeline with the new concurrent slide-feedback pipeline using four fixed synthetic English workloads and the same model (`openai/gpt-6-luna`). There were 32 server-side trials and 292 real model calls. Each pair used identical synthetic input; run order alternated. Prompt/output caps and reasoning settings differed between pipeline versions, which limits a direct speed comparison.

| Slides / words | Attempts | Old median | New median | Reported ratio | Validation complete, old / new |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 / 116 | 5 | 39.1 s | 8.1 s | 4.8× | 4/5 / 5/5 |
| 6 / 355 | 5 | 75.8 s | 8.7 s | 8.7× | 3/5 / 5/5 |
| 10 / 1,456 | 3 | 103.7 s | 10.3 s | 10.1× | 0/3 / 3/3 |
| 20 / 2,927 | 3 | 183.7 s | 16.1 s | 11.4× | 0/3 / 3/3 |

Across these trials, validation completed in 7/16 old attempts and 16/16 new attempts. The reported ratios include old attempts that failed validation, so they describe processing time per attempt, not time to a valid result. First feedback was not uniformly faster: in the two-slide workload its median was 3.4 seconds old versus 6.9 seconds new; other workloads were about 3.5–3.7 seconds. All 90 individual old slide reviews succeeded in the larger workloads, while all six old whole-presentation scores failed evidence validation; HTTP responses were 200. The new pipeline also changed validation rules, so completion is not a comparative accuracy measure.

The benchmark did not include recording, upload, transcription, audio analysis, workers, database persistence or phone display. It does not establish production latency, Korean performance, score accuracy or usefulness. A separate earlier synthetic audio smoke reported feedback 7.3–10.7 seconds after segment upload and final feedback 15.0–16.4 seconds after Stop; that smoke was not repeated as part of this benchmark.

### Heuristic evaluation and UAT practice

The Iteration 3 heuristic evaluation on v8, performed by three evaluators on November 4, is the historical baseline, not a new Iteration 4 test. It identified analysis progress and wait time, text size/clutter, icon clarity, audience-field placement, replay/jump controls, Must Cover purpose, zero-score messaging, onboarding and deletion/recovery. Some observations informed the v10 UI. Swipe-back convention and folders were left unchanged. The notes do not provide a new scored heuristic evaluation of v10.

On November 16, a TA and 김승민 (Group 5) performed **UAT practice on v10**. Every executed step was marked Accepted; no step was marked failed. The notes do not provide a complete case count, and human-grader comparison, repeated scripted consistency and some Q&A cases were not tested. Feedback included convenient UI after adjustment, a 5/5 rating for choosing between Redo and existing takes, and 5/5 for transcription accuracy exceeding expectations. Reported concerns were shaky sentence highlighting (4/5), scores that felt hard to earn without seeing criteria beforehand, fast slide swiping (3/5), and unclear UAT steps/preconditions. The session was practice, not full acceptance testing.

#### UAT analysis and Cycle 2 follow-up

The [UAT sheet](https://docs.google.com/spreadsheets/d/1msuddEecIikY6-PvD1mlmtFlIzOmrz8frR-_GfDpQ7U/edit?gid=1402259234#gid=1402259234) records the Cycle 1 practice results and supporting notes. Upload slides and practice, and transcription and recording, met their acceptance criteria. Speech habit analysis passed for one tester who practiced a spontaneous presentation. AI grading mostly passed, but the tester steps were confusing and the independent human-score comparison was not completed. AI feedback consistency was not tested because the planned repeated Good/Bad presentations were time-consuming and difficult to assess. Q&A was tried briefly; whether changing the target audience changes the generated questions was not established. Fine-grained steps without recorded evidence remain Not Tested.

The original AI grading plan asked a member to score the tester's presentation with the same rubric and compare it with the AI score. A random, unprepared topic made presentation quality difficult to judge and the comparison too time-consuming. Cycle 2 will use several prewritten scripts with matching AI feedback. Testers will rate and comment on evidence relevance, score validity, and usefulness of improvement advice. For the numeric comparison, a human score must be recorded independently for the same saved audio using the same rubric; the case passes only when the absolute AI–human score difference is 10 points or less. The original AI feedback consistency plan repeated Good and Bad presentations twice; replace it with this prepared-script review, which focuses on feedback quality and validity.

For Q&A, provide a completed practice session and have the tester change only the target audience, then assess whether the generated questions reflect that change. Rewrite the test steps from the tester's perspective before Cycle 2, with clear prerequisites, screen-by-screen actions, and scoring criteria. UAT feedback also called for slower slide swiping (“발표자료 swipe할 때 너무 빨리 넘어가요”), a clearer effect on the sentence currently being spoken, and scoring criteria that are explained before practice or can be adjusted. Testers described the UI as convenient after a short adjustment period, transcription recognition as better than expected, and choosing between a new and prior recording as convenient. One tester questioned whether TTS accuracy belongs in UAT; confirm whether it is an explicit product acceptance requirement before retaining that test item.

The project schedule lists the Cycle 2 instruction rewrite, prepared-script AI feedback survey and review, same-audio human-score comparison, Q&A audience comparison, and usability improvements. See [P10–P14 in the project schedule](https://docs.google.com/spreadsheets/d/1UdtKHe8mqMDaoj7WWcHZbLKiX0N7DfYbuhVIsp6yKIQ/edit#gid=1650926073).

No completed Iteration 4 Korean-patch test is recorded. Do not infer Korean support from the earlier phone evidence.

Team 07 · Iteration 2 · October 23, 2026

[Test Inventory](test-inventory.md) lists test files. [Story-to-Test Matrix](story-test-matrix.md) maps tests to acceptance criteria.

## 1. Test Responsibility & Schedule (Iteration 2)

### Plan

| Component | Test maintainer |
| --- | --- |
| Mobile logic and storage | Jooyoung |
| Mobile screens and components | Jaewon |
| Backend logic and services | Seoyeon |
| Backend API and runtime | Injoon |
| Manual Android testing | All four members |

Maintainers write and maintain tests for new or changed behavior and regression fixes. Coordinate integration tests that span components.

Run CI on each push and pull request. Before merge, require mobile type/lint checks, collector validation, tests, coverage thresholds and Android JavaScript export; require backend system/migration checks, coverage-tool tests, application tests and coverage thresholds. Retain reports on failure. Rerun affected suites after changes and update results before each iteration submission.

### Results

Main CI passed on October 20. [October 22 coverage CI](https://github.com/snuhcs-course/swpp-2026-project-team-07/actions/runs/39718480282) passed the backend job; the mobile job failed its line-coverage targets. GitHub merge enforcement remains unverified.

Final: [main CI on December 11](https://github.com/snuhcs-course/swpp-2026-project-team-07/actions/runs/48753899813) passed both jobs, including all four coverage gates.

## 2. Unit Testing & Integration Testing (starting from Iteration 2)

### Plan

Test recording timelines, speech-to-slide alignment, PDF/audio storage, evidence validation, scoring, settings/corrections, feedback and Q&A. Include normal, error, boundary and recovery cases.

**Frameworks:** mobile logic/storage uses the Node test runner with native/network mocks and fakes. Screen/component tests add React test renderer and custom native loaders. Both groups use [c8](https://github.com/bcoe/c8#sourcemap-support) 12.0.0. Both backend groups use Django's test runner, `unittest.mock`, provider fixtures and a disposable PostgreSQL test database; API tests use DRF request-response checks. Backend coverage uses [coverage.py](https://coverage.readthedocs.io/en/latest/branch.html) 7.16.2.

#### Coverage targets

| Component | Source scope | Target: line / branch | Reason |
| --- | --- | --- | --- |
| Mobile logic and storage | `mobile/src/**/*.ts` | 85% / 75% | Recording, saved-take selection and recovery need strong coverage. |
| Mobile screens and components | `mobile/src/**/*.tsx` | 70% / 60% | Tests simulate native interfaces and lifecycle behavior; phone checks cover microphone, playback and Android behavior. |
| Backend logic and services | `backend/rehearsals/services/**/*.py`, plus `models.py`, `limits.py` and `tasks.py` under `backend/rehearsals/` | 85% / 75% | Evidence validation, scoring and persistence errors can corrupt feedback or saved results. |
| Backend API and runtime | Remaining application Python under `backend/` | 80% / 70% | Request/error paths need strong checks; configuration and operational paths need extra setup. |

Include untested files at zero coverage, including application code replaced by mocks. Exclude dependencies, build output, generated native projects, type declarations, tests/helpers and generated schema migrations. Include handwritten repair logic and mixed schema/data migrations. The [file-scope record](evidence/coverage-2026-10-22/coverage.json) lists exact inclusions/exclusions.

Calculate group coverage from summed covered/total counts across files. Use the union of unit/integration execution so shared lines count once. c8 uses V8 line/block metrics; coverage.py uses statement/branch metrics.

#### Environment and commands

Use Node.js 24.20.0, Python 3.12.13 and Docker. The [coverage snapshot](https://github.com/snuhcs-course/swpp-2026-project-team-07/tree/f0d7148c23a1f754f54b18a86f6f4a581856b356), `f0d7148c23a1f754f54b18a86f6f4a581856b356`, contains the coverage tooling and lockfiles for application baseline `c4a3f48`. Clone it into a new directory:

```sh
git clone --no-checkout https://github.com/snuhcs-course/swpp-2026-project-team-07.git outloud-iter2-coverage
cd outloud-iter2-coverage
git checkout --detach f0d7148c23a1f754f54b18a86f6f4a581856b356
python3.12 -m venv .venv
. .venv/bin/activate
```

Start a separate PostgreSQL 16 instance. Its initial role can create test databases:

```sh
docker run --detach --name outloud-iter2-coverage-db \
  --publish 127.0.0.1:55432:5432 \
  --env POSTGRES_DB=outloud \
  --env POSTGRES_USER=outloud \
  --env POSTGRES_PASSWORD=outloud-local-only \
  postgres:16-alpine
docker exec outloud-iter2-coverage-db pg_isready -U outloud -d outloud
```

Repeat the readiness check until PostgreSQL reports that it accepts connections. Start each check block below from the cloned repository root with the virtual environment active. Export these values for backend commands; blank provider keys override `.env` credentials. The [local development guide](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/f0d7148c23a1f754f54b18a86f6f4a581856b356/docs/local-development.md) covers application setup.

```sh
export POSTGRES_HOST=127.0.0.1
export POSTGRES_PORT=55432
export POSTGRES_DB=outloud
export POSTGRES_USER=outloud
export POSTGRES_PASSWORD=outloud-local-only
export DJANGO_DEBUG=1
export OPENAI_API_KEY= GEMINI_API_KEY= ELEVENLABS_API_KEY=
```

Mobile checks and coverage:

```sh
cd mobile
npm ci
npm run typecheck
npm run lint
node tools/validate-coverage.mjs
npm run test:coverage
npm run bundle:android
```

Backend checks and coverage:

```sh
cd backend
python -m pip install -r requirements-test.txt
python -m unittest discover -s ../tools -p 'test_coverage_report.py' -v
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python -m coverage run manage.py test --noinput
python -m coverage json
python -m coverage html
python ../tools/coverage_report.py backend --check
```

Each component directory receives `coverage/groups.json` and `coverage/groups.html`. Native reports: `mobile/coverage/index.html` and `backend/coverage/html/index.html`. Coverage checks return 1 after generating reports if a group misses a target.

### Results

#### October 22 local coverage

**Date:** October 22, 2026, KST · **Application baseline:** [merged PR #31](https://github.com/snuhcs-course/swpp-2026-project-team-07/pull/31), `c4a3f48d2a635bb2edb44828c62fb286b55f8d94` · **Executor:** Codex.

B09's separate fix branch is excluded from these test counts and coverage results.

**Environment:** macOS, Node.js 24.20.0, Python 3.12.13, PostgreSQL 16-alpine. Commands: the coverage blocks above. [Configuration hashes and file scope](evidence/coverage-2026-10-22/coverage.json) identify the measured setup.

| Suite | Passed | Failed | Skipped |
| --- | --- | --- | --- |
| Mobile | 548 | 0 | 0 |
| Backend, PostgreSQL | 554 | 0 | 0 |

Percentages: **line / branch**.

| Component | Frameworks | Target | Actual | Date | Command / Report |
| --- | --- | --- | --- | --- | --- |
| Mobile logic and storage | Node; mocks/fakes; c8 | 85% / 75% | 80.73% / 86.26%; **Fail: lines** | 2026-10-22 | `npm run test:coverage`; [report](evidence/coverage-2026-10-22/mobile-native-coverage.jpg) |
| Mobile screens and components | Node; React test renderer; native loaders; c8 | 70% / 60% | 61.78% / 70.89%; **Fail: lines** | 2026-10-22 | `npm run test:coverage`; [report](evidence/coverage-2026-10-22/mobile-native-coverage.jpg) |
| Backend logic and services | Django; `unittest.mock`; coverage.py | 85% / 75% | 94.67% / 87.84%; **Pass** | 2026-10-22 | `python -m coverage run manage.py test --noinput`; [report](evidence/coverage-2026-10-22/backend-native-coverage.jpg) |
| Backend API and runtime | Django/DRF; `unittest.mock`; coverage.py | 80% / 70% | 87.62% / 78.00%; **Pass** | 2026-10-22 | `python -m coverage run manage.py test --noinput`; [report](evidence/coverage-2026-10-22/backend-native-coverage.jpg) |

**Mobile coverage report (c8)**

![Mobile c8 coverage report, October 22](evidence/coverage-2026-10-22/mobile-native-coverage.jpg)

**Backend coverage report (coverage.py)**

![Backend coverage.py report, October 22](evidence/coverage-2026-10-22/backend-native-coverage.jpg)

Screenshots show whole-component totals; the table separates architectural groups. The backend headline, 92.05%, combines statement and branch opportunities.

**Shortfall:** mobile tests leave feedback/media hooks and parts of Home/AppShell/Upload unexecuted. Add tests for these paths and rerun coverage. Mobile coverage exited 1; backend coverage exited 0.

Type checking, Android JavaScript export, backend system/migration checks, collector validation and three coverage-tool tests passed. Lint reported one existing warning. The export verifies JavaScript bundling; device behavior requires phone tests. [Earlier CI and detailed test records](evidence/iteration-2-supporting-records.md).

#### Additional focused checks

A separate October 22 run on `f1af9dd` reports **456 backend passes, 19 PostgreSQL-dependent skips under SQLite, and 477 client passes**, with zero failures/errors. Its narrower scopes, tools and targets differ from the full-suite run above. Companion logs/reports were not supplied. [Focused-run results and limits](evidence/iteration-2-supporting-records.md#seoyeon-focused-automated-checks).

## 3. AI Module Testing (starting from Iteration 3)

Available Iteration 3 evidence is listed in the [reconciliation](evidence/iteration-3-reconciliation-2026-11-05.md); Iteration 4 scoring and timing evidence is summarized above and in the linked notes. Automated provider mocks test source references, failure states, retries and arithmetic; they do not establish semantic correctness. The Iteration 4 repeated-rubric comparison is exploratory, and the synthetic pipeline benchmark does not measure score accuracy or end-to-end production latency. Full AI evaluation must record language, source/build, sample size, supported/unsupported suggestions, missed issues, unavailable results, repeat-score consistency and human usefulness. Numerical acceptance thresholds remain unset.

In production use during the beta week, all 20 Feedback v3 runs and all 60 model calls completed, and all 74 Live per-slide assessments completed. Output validation rejected 4 of 28 slide-cue jobs (`invalid_descriptions`) instead of saving their output. Two beta testers found the feedback's missing-point detection and the audience questions useful; one found scores strict. [Beta telemetry](evidence/beta-server-telemetry-2026-12-13.md)

## 4. Acceptance Testing (starting from Iteration 3)

Use the unchanged acceptance criteria and [Story-to-Test Matrix](story-test-matrix.md) to record each case's build, device/OS, tester, steps, expected/actual result and evidence. Prioritize import/settings, recording and repeated visits, disclosure timing, playback/precise seeking, Redo/Keep/Overwrite, recovery and restart persistence, Q&A, large text and TalkBack. Keep incomplete deletion, spoken summaries, full comparison and stop/save/discard criteria open. Iteration 4 has bounded phone evidence and a November 16 UAT practice, but no complete acceptance run or calibrated scoring/usefulness acceptance is established. In Cycle 2 (Iteration 5), two testers accepted 63/76 and 68/76 steps; results and follow-ups are in the [Iteration 5 update](#iteration-5-evidence-update--december-4-2026). The human–AI score comparison remains open.

## 5. Alpha & Beta Testing (Iteration 5)

Alpha testing (November 30) and Cycle 2 UAT results are in the [Iteration 5 evidence update](#iteration-5-evidence-update--december-4-2026). Beta testing (December 7–11): release, participants, server telemetry, tester feedback and triage are in the [final update](#beta-testing--december-711-2026).

## Supplementary Manual Testing

### Plan

All four members check import/settings, recording/transcription, feedback/evidence playback, retake/comparison, spoken Q&A and reopening saved results. Record device/OS, build, date, tester, steps, expected/actual behavior, outcome and evidence.

### Results

| Contributor | Test date (2026) | Device | Recorded outcome |
| --- | --- | --- | --- |
| Injoon | October 19 | Galaxy S25 | [B01–B09](evidence/iteration-2-supporting-records.md#october-19-manual-testing): nine walkthrough findings. |
| Jaewon (JJ) | Not recorded | Galaxy S22 | [JJ01–JJ06](evidence/iteration-2-supporting-records.md#jaewon-galaxy-s22-findings): navigation/alignment/setup/numbering observations and UI/onboarding proposals. |
| Jooyoung | October 23 | Galaxy Tab S7 FE | [JY01–JY05](evidence/iteration-2-supporting-records.md#jooyoung-pdf-upload-failure): two PDF-upload HTTP 500 responses with a surrogate-character encoding error, plus related UI/retry observations. |
| Seoyeon | October 15–16 | Phone model not recorded | [SY01–SY07](evidence/iteration-2-supporting-records.md#seoyeon-phone-observations): cues and short playback/transcription worked after initial failures; visit display, controls, corrections, playback and Q&A had reported issues. |

Exact installed builds and Android versions are unrecorded; per-case evidence is incomplete. Jooyoung's log/video/input PDF are referenced but were not supplied; the causal link between the upload failure and later UI symptoms needs investigation. No complete personal retest of Seoyeon's fixes is recorded. Jaewon's backward-navigation restriction and onboarding suggestions remain proposals.

On October 20, Codex verified B09's first-Redo fix on a separate branch: five regression tests and agent-operated Galaxy S25 checks passed. The fix remains unmerged. The reported 0:00-to-0:07 timer jump remains open and unreproduced; audible quality was not assessed.

## Additional integration checks

Use the [main coverage commands](#coverage-on-main) for current measurements. The local Django settings can run synthetic checks on SQLite, which skips PostgreSQL-specific races. On a disposable PostgreSQL test database, the dedicated concurrency classes cover processing, upload, description and coaching races.

```sh
cd backend
.venv/bin/python manage.py test rehearsals.test_processing.ConcurrentProcessingTests rehearsals.test_storage.ConcurrentUploadTests rehearsals.test_descriptions.ConcurrentDescriptionTests rehearsals.test_coaching.ConcurrentCoachingTests --settings=config.settings
```

Worker recovery, interrupted Android sessions, cache and replay, and hosted first-use disclosure need separate checks. See the [earlier verification snapshots](evidence/rehearsal-and-feedback-verification-2026-10-08.md) and [cue and feedback reliability evidence](evidence/cue-feedback-reliability-2026-10-16.md). Use the [October 22 mobile test proposals](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/42c2154a54e209f4c9e931fd4db5777d6816c3d6/docs/mobile-zero-coverage-test-specs.md) as a checklist when identifying remaining coverage gaps. Their proposed cases and original zero-coverage inventory are not current results.
