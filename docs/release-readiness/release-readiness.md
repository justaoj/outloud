# OutLoud Release Readiness Report

Team 07 (치르치르), Software Development Principles and Practice, Seoul National University<br>
Final version, 13 December 2026

> **In short.**
>
> - **Final build:** Build 155, commit [`fbca09939a3540ae2d01f7bfe53a25f916f7fafa`][c-final].
> - **Decision: Conditional Go.** Keep the current ONE Store availability; a full public release waits until conditions C1–C4 (§1.3) are met. The app is functionally usable and was stable in the beta (0 crashes, 0 ANRs, 0 server errors, 20 of 20 AI feedback runs finished), but AI scores are stricter than people, especially for mid- to high-quality presentations.
> - **Evidence:** beta Dec 7–11 with 9 testers, server records from every install, Firebase from opted-in installs, the AI evaluation set, and 943 mobile and 870 backend tests passing on the final commit.

## Table of Contents

1. [Executive summary and release decision](#1-executive-summary-and-release-decision)
2. [Quantitative telemetry analysis](#2-quantitative-telemetry-analysis)
3. [App-specific AI quality evaluation](#3-app-specific-ai-quality-evaluation)
4. [Defects, regression evidence and test readiness](#4-defects-regression-evidence-and-test-readiness)
5. [Final readiness assessment and hypothetical action plan](#5-final-readiness-assessment-and-hypothetical-action-plan)

## 1. Executive summary and release decision

From December 7–11, 2026 (KST), testers used OutLoud Build 101 (commit [`6eac59e`][c-6eac59e]) on Android, installed from ONE Store or as a sideload APK with the same app code. We evaluated the beta against the measures in our [Beta Testing Plan][betaplan]. Nine testers took part: the 3 classmates assigned by the course and 6 users we invited. They sent 5 written responses (one joint response from 4 students).

Based on the beta results and feedback, we recommend a **Conditional Go**: we proceed to a full release only when the conditions in §5 are met. The app is functionally usable; every written response describes reaching AI feedback, and testers used the Q&A feature. Its AI-generated feedback and scores help identify clear weaknesses in presentations. However, AI feedback and scores remain overly strict, particularly for mid- to high-quality presentations, so the scoring criteria and feedback generation need further refinement before a full release.

The final build, Build 155 (commit [`fbca099`][c-final]), fixes the defects found in the beta (§4).

### 1.1 What was evaluated

| Item | Value |
| --- | --- |
| Final build | Build 155 (`0.1.0`, version code 155), commit [`fbca09939a3540ae2d01f7bfe53a25f916f7fafa`][c-final], package `com.team07.outloud.store` |
| Beta build | Build 101 (commit [`6eac59e`][c-6eac59e]) on ONE Store, and the same app code as a sideload APK |
| Beta period | Dec 7–11, 2026 (KST), on testers' own phones, without a team member present |
| Testers | 9: 3 in-class (assigned classmates) and 6 external (invited). 5 written responses. 11 installations active on the server, including our own phones; 4 turned on diagnostics. |
| Server | Django API, Celery worker, PostgreSQL and Redis on one Azure VM |

### 1.2 Key findings

- **Stable.** 0 crashes, 0 ANRs and 0 server errors during the beta; all 143 beta slide recordings were transcribed.
- **AI feedback always finishes, and quickly.** 20 of 20 feedback runs finished, with a median of 11.2 s.
- **Practice raised scores.** Both testers who repeated a talk gained 15 or more points (44 → 60 and 42 → 67).
- **Scores are stricter than people.** 2 of 5 responses found scoring too strict, and in the UAT survey only 7 of 36 AI scores were within 10 points of human raters.
- **13 of 16 defects fixed**, including both severity-1 defects we found ourselves. The 3 still open (strict scores, recording when the screen locks, mixed-language words) do not block release.
- **Fell short.** API p95 1,182 ms against 500 ms; the planned usefulness rating and unassisted checklist were not taken; the fixes are verified by us, not yet by testers; Firebase covers only 4 installs.

### 1.3 Release conditions

**Why not Go:** scores fail the human-agreement threshold, and testers have not retested the fixes. **Why not No-Go:** no severity-1 or 2 alpha or beta defect is open, the beta had 0 crashes, ANRs and server errors, and 20 of 20 feedback runs finished. A severity-1 or 2 defect found in the C3 retest would turn the decision into No-Go.

| Condition | Status | Evidence needed |
| --- | --- | --- |
| C1 · Score calibration | **Open** | ≥ 80% of AI scores within ±10 of the human mean in every quality band (§3) |
| C2 · Privacy review | **Open** | In-app disclosure of what is sent, kept and which AI provider is used, matching the actual data flow (§5) |
| C3 · Tester retest | **Open** | Testers repeat the fixed flows on the final build (§4) |
| C4 · Telemetry coverage | **Open** | ≥ 50% diagnostics opt-in and 30 days at ≥ 99% crash-free users (§2) |

## 2. Quantitative telemetry analysis

### 2.1 Data sources and definitions

| Source | Covers | What it measures |
| --- | --- | --- |
| Server database (Team Records) | Every install, including our own phones | Presentations, rehearsals, transcriptions, feedback runs, Q&A, scores |
| Server timing log | Every install | One line per API request: route, status, time inside the server |
| Firebase Crashlytics and Analytics | ONE Store installs that turned on diagnostics (4) | Crashes, ANRs, screen and feature events |

An **active installation** owns at least one record created or updated in the window. A **feedback run** is complete when its result is saved. **Response time** is measured per API request on the server.

### 2.2 Results against the beta plan

| Metric | Beta result | Verdict |
| --- | --- | --- |
| ANR rate (< 1%) | **0%.** 0 ANRs from the 4 opted-in installs (daily active users 2, 0, 0, 1, 2), and testers reported no "App isn't responding" dialogs. One ANR would have been well above 1%, so this is indicative only. | Met (small sample) |
| Crash reports | **0 crashes during the beta.** Over the last 30 days Crashlytics has 2 crashes, both before the beta (a deliberate test crash on Dec 5 and an animation crash on Dec 6, since fixed); crash-free sessions 98.37%, including the test crash. The beta feedback contains no reports of unexpected closure. | Met |
| Server errors | 0 × 5xx in about 9,600 beta requests | Met |
| Feature usage | From December 7 to 11: 27 presentations uploaded, 58 rehearsals, 6 spoken Q&A answers and 12 presentation-only records (Team Records, below). In written feedback, at least 3 testers described reviewing feedback, 2 using transcription, 2 using playback, 2 reading Q&A questions and 1 retaking a single slide. One tester imported two decks (10 and 11 slides). | Reported |
| Response time (< 500 ms) | Median 77 ms, p95 1,182 ms (1,445 requests, Dec 13 00:05–11:03 KST); median 68 ms in a second window (290 requests). The slow tail is reads that wait on AI work, shown in the app as progress. | Median met; p95 not met |
| AI feedback run (app-specific) | 20 of 20 finished; median 11.2 s, p90 41.4 s from Stop to result | Met |
| Unassisted first feedback | All 5 written responses describe recording a rehearsal and reading its feedback, and none mentions needing help. The plan's checklist was not used, so this is self-reported. Some features were hard to find: one tester noted Q&A, and another did not know the logo on Home reopens the tutorial. | Not measured as planned |
| Scores improve with practice (≥ 60% of repeat testers gain 15+) | 2 of 2 repeat testers gained 15+ (§2.4) | Met; 2 testers |

### 2.3 Feature counts from Team Records

We counted every server record with a save date from December 7 through 11, 2026 (KST). Daily totals were 15, 4, 0, 28 and 29 records.

| Catalog measure | Records | Installations |
| --- | ---: | ---: |
| Saved rehearsal | 58 | 10 |
| Saved spoken Q&A answer | 6 | 4 |
| Presentation-only record | 12 | 5 |
| Record with saved AI feedback | 52 | 8 |
| Record with a transcript | 55 | 8 |
| Record with slide cues | 55 | 10 |
| Record with Q&A results | 18 | 6 |
| Presentations uploaded | 27 | 11 |

The first three rows count record types. A record can contain several saved results. Of 58 rehearsal records, 48 (82.8%) contained saved AI feedback. Server records include our own phones. The catalog does not count playback taps or screen opens.

### 2.4 Score changes across rehearsals

Two installations scored the same talk more than once in Team Records. One installation's first and last overall scores were 44 and 60 (+16) across 14 rehearsals (Figure 1); the tester uploaded the slides again on Dec 11, and the scores rose from that point. A second went from 42 to 67 (+25) over two attempts.

### 2.5 Firebase coverage and build identification

The sideload APK used the package `com.team07.outloud.store.waterdrop`, while Firebase is registered for `com.team07.outloud.store` (ONE Store). Both contain the code for beta tasks, feature use and API timing, but the sideload APK omits the Firebase app ID, so its events could not reach Firebase even when a tester enabled diagnostics. Firebase therefore covers only ONE Store installs that opted in, and the server records above are the main source.

For the ONE Store app, daily active users were 2, 0, 0, 1 and 2 on December 7–11. The Firebase overview showed 100.0% crash-free users for the beta, with an average engagement of 4 min 43 s per active user and 2 min 42 s per session.

### 2.6 Firebase Analytics for the ONE Store app

The ONE Store stream recorded 454 events from 4 users who agreed to send diagnostics during December 7–11. Event counts include repeat actions; a user can appear in several rows.

| Firebase event | Dec 7–11 | Nov 15–Dec 12 |
| --- | --- | --- |
| All events | 454 from 4 users | 12,894 from 7 users |
| api_timing | 390 from 4 users | 9,436 from 7 users |
| feature_used | 38 from 3 users | 2,967 from 7 users |
| user_engagement | 11 from 4 users | 260 from 7 users |
| session_start | 7 from 4 users | 21 from 7 users |
| beta_task_started (all tasks) | 4 from 1 user | 92 from 6 users |
| beta_task_finished (all outcomes) | 3 from 1 user | 69 from 6 users |
| first_open | 1 from 1 user | 7 from 7 users |
| app_exception | 0 | 2 from 2 users |

| Beta task | Start trigger | Successful finish |
| --- | --- | --- |
| PDF import (`pdf_import`) | The tester selects a PDF to import. | The deck is ready to configure. |
| Rehearsal save (`rehearsal_save`) | After the countdown, the app starts recording. | The app saves the take after Stop. |
| Feedback view (`feedback_view`) | The app saves the take after Stop. | Review is visible and a slide has a score or the feedback run has completed. |
| Q&A answer review (`qa_answer`) | The app submits a recorded answer. | The review returns and the answer is marked done. |

A finish event records success, failure or cancellation, and only 1 user produced task events during the beta, so we do not report a task completion rate. Response time is taken from the server log instead of the `api_timing` events.

### 2.7 Changes from the plan and limitations

- **Dates.** The plan said Dec 3–11; the course-wide beta ran Dec 7–11.
- **Collection.** Testers filled in a written form (liked, could be better, other) instead of the planned daily checklist and interview, so unassisted completion is self-reported.
- **Firebase.** The sideload APK had no Firebase app ID, so Firebase covers only 4 opted-in ONE Store installs; server records are the main source and include our own phones.
- **Timing log.** The beta-week timing log was replaced by a server update on Dec 13, so response times come from two Dec 13 windows.
- **Sample.** 9 testers over 5 days, with most use on Dec 10–11.
- **Unplanned findings.** Testers worried about uploading slides to a server, and one tester uploaded the same slides again under a new name, which splits a talk into two presentations.

## 3. App-specific AI quality evaluation

OutLoud's AI feedback helps users find weaknesses in their talks, but its scores are stricter than people for mid- to high-quality presentations.

### 3.1 Results against the plan

The AI measures and thresholds below were set in the [Beta Testing Plan][betaplan] (objectives 2 and 3) before the beta. The UAT survey ran on the engine of Nov 20–23 and the repeatability test on the Build 100 engine (`19e2ce3`); neither was rerun on Build 155, which added separate criteria for opening and closing slides ([`c294a5d`][c-c294a5d]). C1 includes that rerun.

| Plan measure | Threshold | Controlled evaluation (UAT survey, Nov 20–23) | Beta use (Dec 7–11) | Status |
| --- | --- | --- | --- | --- |
| Scores improve with practice | ≥ 60% of repeat testers gain 15+ points; median change positive | — | 2 of 2 repeat testers gained 15+ (+16, +25; median +20.5) | **Met**, on 2 testers |
| Agreement with human scores | Every script within ±10 of its human score (UAT); ≥ 80% within ±10 of two independent reviewers' average (beta plan) | 7 of 36 within ±10; mean absolute difference 25.2; r = 0.55 | One reviewer graded 2 transcripts: within 10 on the weaker talk; both full marks on the outstanding talk | **Not met** in UAT; beta rate not measured (one reviewer) |
| Feedback supported by the talk | ≥ 80% of feedback items supported | 480 of 480 quoted phrases matched the transcript | Reviewer praised the same points as the AI on the outstanding talk | Not measured as planned |
| Usefulness rating | Median ≥ 4/5 | — | Not rated: the written form replaced the rating; testers liked that feedback found missing explanations | Not measured |
| Feedback runs finish | All finish | — | 20 of 20, median 11.2 s | **Met** |

### 3.2 Beta-use evidence

Our proposed success criterion for whether scores improve across repeated attempts was: among testers with at least two valid attempts, at least 60% improve by 15 or more points from first to last score, and the median score change is positive. Two examples were encouraging: one beta tester's overall score rose from 44 to 60 across 14 rehearsals, and another's rose from 42 to 67 across two attempts. Both gained 15 or more points, so the criterion is met, which suggests OutLoud's feedback helps users improve; two testers are too few to generalize.

<p><img src="images/beta-score14.png" width="430"></p>

*Figure 1. Overall score across 14 rehearsals of the same talk by one beta tester.*

Beta feedback also raised concerns about strict grading. 2 of 5 written responses said the scoring felt too strict. One tester said the feedback felt forced at times: even after applying its suggestions, the score did not increase substantially, and the AI raised new points that felt like harsh criticism.

The beta data reflects this. The tester above scored below 50 on all of the first seven rehearsals, and mostly 50–60 on the next seven. This tester's slide-by-slide scores did not consistently improve (Figure 2). For users who keep using the app hoping for higher scores, the current strict grading can feel discouraging.

<p><img src="images/beta-slides.png" width="460"></p>

*Figure 2. Slide-by-slide scores of the same tester across 14 rehearsals.*

AI scores were also compared with a human reviewer using the same rubric, on transcripts of beta testers who agreed to it. Jooyoung graded two transcripts as the sole reviewer. On the weaker presentation the two scores were within 10 points. On an outstanding presentation the AI and the reviewer aligned, both awarding full marks, and their written feedback praised similar points. For example, on the "Clarity and Relevance" of one slide, the AI wrote, "The concise sequence and clear transitions make the two features and their effects easy to follow," and the reviewer noted that the two points were well organized, with a clear topic sentence and effective signposting. The beta plan asked for at least 80% of sampled AI scores within 10 points of two independent reviewers' average; with one rating per transcript, that rate could not be calculated. The transcripts and review notes are not published to protect tester privacy.

### 3.3 Controlled evaluation

In the UAT survey, testers blind-scored talks written at three quality levels using our rubric. The AI told strong talks from weak ones, but it was stricter than people on mid and weak talks:

| Test | Data | Result | Threshold |
| --- | --- | --- | --- |
| Agreement with people | 36 scripts blind-scored by 2 anonymous survey respondents (Nov 20–23) | 7 of 36 within ±10 (mean absolute difference 25.2); means AI vs respondents: strong 83 vs 80, mid 48 vs 81, weak 21 vs 48; r = 0.55 | **Fail** (UAT: every script within ±10; beta plan: ≥ 80%) |
| Level ordering | 12 slides × strong, mid and weak scripts | 11 of 12 slides in order, 1 tie, 0 reversed | Measurement |
| Repeatability | 9 talks × 3 runs (Dec 10, Build 100 engine `19e2ce3`) | Spread 0–10 points, median 4 | Measurement |
| Output validity | 36 graded cases | 480 of 480 quotes matched the transcript | Pass |
| Real use | Beta feedback runs | 20 of 20 finished | Pass |


### 3.4 Successes, failures and user impact

| | Evidence | User impact |
| --- | --- | --- |
| ✓ Finds real weaknesses | Testers said feedback found explanations they had left out; the reviewer and the AI praised the same points | Users know what to fix on each slide |
| ✓ Grounded and stable | 480/480 quotes matched; repeat scores within a median of 4 points; 20/20 runs finished | Feedback does not invent what the user said |
| ✓ Practice shows up in the score | +16 and +25 for the two repeat testers | Users can see progress |
| ✗ Strict on partial coverage | Mid talks: AI 48 vs people 81; 2 of 5 responses found scores strict | Scores can feel discouraging |
| ✗ Slide scores move unevenly | Figure 2: 3 slides rose, 4 fell while the total rose | Hard to tell which change helped |
| ✗ Trust in the model | One tester asked which AI model is used | Some users may hold back from relying on it |

### 3.5 Is the AI reliable enough for release?

**Feedback text: reliable enough for release.** It is grounded in the transcript, always finishes and is fast. **Numeric scores: not yet (C1).** In the beta review, the AI matched the reviewer on a weaker and an outstanding talk, which makes it useful for first-time users finding weaknesses. The scores are not yet reliable for mid to above-average presentations: in the UAT survey, only 7 of 36 AI scores were within 10 points of the human raters, against the UAT target of every script within ±10. Full method and data: Testing Documentation §8 and [`docs/testing/ai-evaluation/`](https://github.com/snuhcs-course/swpp-2026-project-team-07/tree/f2f0cc87b8290ee18b0a0808d840c624b8cd9838/docs/testing/ai-evaluation).

## 4. Defects, regression evidence and test readiness

During the December 7–11 beta, testers reported two major user-visible defects: the overall feedback screen could not be scrolled far enough to show its final content, and repeated recording and feedback sessions led to slow or unreliable swiping in slide-by-slide feedback. Testers also reported smaller issues, and we found two severe problems ourselves. All are fixed in the final build except strict scores, recording when the screen locks, and mixed-language words in unclear speech.

### 4.1 Alpha and beta defects

Severity: 1 Severe, 2 Significant, 3 Moderate, 4 Minor (the UAT scale). Defects were tracked by commit on the release branch rather than as GitHub issues.

| Severity | Fixed | Unresolved | Deferred |
| --- | ---: | ---: | ---: |
| 1 Severe | 2 | 0 | 0 |
| 2 Significant | 2 | 0 | 0 |
| 3 Moderate | 6 | 1 | 0 |
| 4 Minor | 3 | 0 | 2 |
| **Total (16)** | **13** | **1** | **2** |

| Defect | Source | Severity | Status in Build 155 |
| --- | --- | --- | --- |
| Transcription stopped (provider key rejected, Dec 11–12) | Team | 1 | Fixed: transcription moved to the same model through OpenRouter, with a daily audio limit per phone ([`84a0ffa`][c-84a0ffa]) |
| Leaving while recording lost the take without asking | Team | 1 | Fixed: Back asks whether to stop and save, discard, or keep recording ([`635abd5`][c-635abd5]) |
| Overall feedback page did not scroll | Beta | 2 | Fixed ([`21bdffa`][c-21bdffa]) |
| Lag on long presentations after many recordings | Beta | 2 | Fixed: cached reads, thumbnails decoded at size, no refetch on open ([`6198876`][c-6198876], [`b0347c5`][c-b0347c5], [`750328f`][c-750328f], [`4119646`][c-4119646]) |
| Q&A hard to find | Alpha, beta | 3 | Fixed: opens from Overall Review and states when it unlocks ([`699b676`][c-699b676], [`f471e0c`][c-f471e0c]) |
| Q&A questions quoted the talk awkwardly | Beta | 3 | Fixed ([`c294a5d`][c-c294a5d]) |
| Inconsistent swipes | Beta | 3 | Fixed ([`4119646`][c-4119646], [`be4fda5`][c-be4fda5], [`90b5057`][c-90b5057]) |
| Opening and closing slides not graded | Alpha, beta | 3 | Fixed: graded on their own criteria ([`c294a5d`][c-c294a5d]) |
| Raw status codes in review | Team | 3 | Fixed ([`4f6a1af`][c-4f6a1af]) |
| Upload consent asked in the middle of use | Alpha | 3 | Fixed: consent on first launch ([`3bf30af`][c-3bf30af]) |
| No full transcript of the whole talk | Beta | 4 | Fixed ([`49d34c7`][c-49d34c7]) |
| No way to remove a presentation | Team | 4 | Fixed ([`635abd5`][c-635abd5], [`650fe3d`][c-650fe3d]) |
| Scores feel strict | Beta | 3 | Unresolved: calibration (C1) |
| Recording stops when the screen locks | Alpha | 4 | Deferred: Android stops background microphone use |
| Mixed-language words in unclear speech | Alpha | 4 | Deferred |
| Sideload APK had no Firebase app ID | Team | 4 | Fixed: the final build is the ONE Store package with Firebase configured |

**Release blockers:** none open. Both severity-1 defects in this table are fixed.


### 4.2 Regression evidence

**Overall review scrolling.** Some feedback could not be reached, so this was a major defect. Review pages now scroll fully and no feedback step is cut off ([`21bdffa`][c-21bdffa], [`3444cf9`][c-3444cf9], [`be4fda5`][c-be4fda5], [`9b8f69a`][c-9b8f69a]).

**Slow slide-feedback swipes after many recordings.** These commits reduce unnecessary feedback rebuilding and refetching and prepare slide thumbnails earlier ([`b0347c5`][c-b0347c5], [`4119646`][c-4119646], [`750328f`][c-750328f]).


**Regression evidence.** Each fix carries a regression test in the same change. As the beta plan requires, a team member checked each fix by repeating the reported steps on a phone, on Builds 102 to 155 (Dec 11–13). Each server update was deployed after a database backup with a rollback copy. Beta testers have not yet retested the final build.

### 4.3 Test status on the final commit

| Suite | Result | Coverage (line / branch) vs target |
| --- | --- | --- |
| Mobile (Node test runner, c8) | 943 pass, 0 fail; type check and lint pass | Logic 91.72 / 87.00 (85 / 75); screens 86.01 / 81.60 (70 / 60) |
| Backend (Django, PostgreSQL 16) | 870 pass, 0 fail, 1 skipped | Logic 93.99 / 87.74 (85 / 75); API 91.43 / 84.70 (80 / 70) |
| GitHub Actions | Passed on `fbca099` ([run 49104148311][ci-final]) | All four targets met |
| AI module | See §3 | Human agreement fails its threshold |


For AI, all 20 beta feedback runs completed. These results show operational behavior, not scoring accuracy: the AI tests with mocks cover references, failures, retries and arithmetic, while human agreement remains open (§3). Full results: [Testing Documentation §3](https://github.com/snuhcs-course/swpp-2026-project-team-07/wiki/Testing-Documentation#3-unit-and-integration-testing) (unit and integration) and [§8](https://github.com/snuhcs-course/swpp-2026-project-team-07/wiki/Testing-Documentation#8-ai-module-testing) (AI module); UAT sheets [Cycle 1][uat1] and [Cycle 2][uat2], [alpha workbook][alpha], [coverage policy][policy].

## 5. Final readiness assessment and hypothetical action plan

We recommend a **Conditional Go**: we continue development and proceed to a full release only when the release conditions below are met. Testers used rehearsal, feedback and Q&A, and the final build passes all automated checks, but the beta testers have not retested its fixes.

### 5.1 Readiness by area

| Area | Ready? | Evidence | Remaining risk |
| --- | --- | --- | --- |
| Core functionality | Yes | Upload, record, transcribe, feedback, redo and Q&A all used in the beta; 143/143 transcriptions, 20/20 feedback runs | — |
| Usability | Mostly | SUS 67.5–85 in the alpha; reported usability bugs fixed | Q&A and tutorial hard to find; recording stops when the screen locks |
| Stability | Yes, small sample | 0 crashes, 0 ANRs, 0 server errors | Crash data from 4 opted-in installs |
| Performance | Mostly | API median 68–77 ms; feedback median 11.2 s | p95 above 500 ms on reads that wait on AI work |
| AI quality | Conditional | Ordering, repeatability and grounding pass | Stricter than people (7/36 within ±10) |
| Privacy and security | Mostly | Consent before upload, per-install tokens, 30-day deletion, opt-in diagnostics | Testers' worry about uploading slides |
| Deployment | Mostly | ONE Store listing; server updates with backup and rollback | One VM and one AI provider route (Dec 11–12 outage) |

### 5.2 Release conditions and action plan

**1. AI feedback quality (highest priority).** Scores were too strict for mid- to high-quality presentations. Since the app's usefulness depends on users trusting its feedback, we should test multiple rubrics and consider a more structured scoring approach, such as giving full credit when all required "must-cover" points are present. Before release, rerun the comparison and verify that at least 80% of AI scores are within 10 points of the human mean across all quality bands. The final build already grades opening and closing slides with their own rubric, but the content-slide rubric and the human-score comparison remain open.

**2. Privacy and security.** The app sends recordings, PDFs and AI responses to our backend, and some testers said this would make them hesitant to use the app long term. Consent is asked before any upload, an install's data is deleted after 30 days without use or at once if consent is withdrawn, and deleting a presentation removes its server data. Before release, explain plainly in the app what is sent and retained and which AI provider is used, and confirm that the disclosures match the actual data flow.

**3. Retest the beta fixes.** The final build fixes the clipped overall review and the slow slide-feedback swipes, with automated tests and team device checks. Before release, have testers repeat those flows, including a long session after many recordings, and verify that all feedback is reachable and swiping stays responsive.

**4. Discoverability.** Keep the clean interface that testers praised while making Q&A and the tutorial easier to find, verified through task-based usability checks.

**5. Telemetry coverage.** Diagnostics are opt-in and only 4 installs shared diagnostics. Before declaring stability, reach at least 50% opt-in and 30 days at 99% crash-free users.

| Priority | Closes | Action | Why | Verified by |
| --- | --- | --- | --- | --- |
| P1 | C1 | Calibrate scores: structured rubric, full marks when all must-cover points are met, rerun the blind comparison with at least 10 raters | Most frequent complaint, and the one failed threshold | ≥ 80% of AI scores within ±10 of the human mean in every quality band |
| P1 | C2 | Privacy review and plain disclosure of what is sent, kept and which AI model is used | Testers' upload worry and trust concern | Disclosure matches configuration and access-control checks |
| P1 | C3 | Tester retest of the beta fixes, including a long session | Fixes verified only by the team | All feedback reachable; swipes responsive after many recordings |
| P1 | C4 | Raise diagnostics coverage | Crash data from 4 installs | ≥ 50% opt-in, ≥ 99% crash-free users over 30 days |
| P2 | — | Make Q&A and the tutorial easier to find | Alpha and beta feedback | Task-based usability check |
| P2 | — | Provider fallback and an outage alert | The Dec 11–12 key failure stopped transcription for about a day | A simulated provider failure switches route within 5 minutes |
| P2 | — | Measure response time per route over a full window, separating reads that wait on AI work | p95 missed 500 ms | Non-AI reads p95 < 500 ms |
| P3 | — | Warn or keep recording when the screen locks | Open alpha defect | Lock mid-take on two phones; audio continues or a warning shows |
| P3 | — | Score history per presentation | Testers asked for it; needed to measure score improvement | 60% of repeat users gain 15+ points |

We will reassess readiness after these conditions pass, with the results linked to pull requests, test and regression evidence, privacy and deployment checks, and the release build identifier.

[ci-final]: https://github.com/snuhcs-course/swpp-2026-project-team-07/actions/runs/49104148311
[policy]: https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/tools/coverage-policy.json
[uat1]: https://docs.google.com/spreadsheets/d/1msuddEecIikY6-PvD1mlmtFlIzOmrz8frR-_GfDpQ7U/edit
[uat2]: https://docs.google.com/spreadsheets/d/1Cgv01ChQ8Kkxf2cPh_sQf2blVMMV2QJ7aUWwFB3nPM8/edit
[alpha]: https://docs.google.com/spreadsheets/d/1fELj5HecpkmochjR30NteAFvyFtfPWZFtb-Ic091qFw/edit
[betaplan]: https://docs.google.com/document/d/10dwL_WBxxTKCWfE1_7T2gxQLj3JTkIP64cSvTiquV18/edit
[c-3890d9e]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/3890d9e
[c-3bf30af]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/3bf30af
[c-6eac59e]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/6eac59e
[c-21bdffa]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/21bdffa
[c-6198876]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/6198876
[c-b0347c5]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/b0347c5
[c-750328f]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/750328f
[c-4119646]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/4119646
[c-84a0ffa]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/84a0ffa
[c-635abd5]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/635abd5
[c-699b676]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/699b676
[c-f471e0c]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/f471e0c
[c-c294a5d]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/c294a5d
[c-be4fda5]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/be4fda5
[c-90b5057]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/90b5057
[c-4f6a1af]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/4f6a1af
[c-650fe3d]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/650fe3d
[c-49d34c7]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/49d34c7
[c-f2f0cc8]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/f2f0cc87b8290ee18b0a0808d840c624b8cd9838
[c-final]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/fbca09939a3540ae2d01f7bfe53a25f916f7fafa
[c-3444cf9]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/3444cf9
[c-9b8f69a]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/9b8f69a
