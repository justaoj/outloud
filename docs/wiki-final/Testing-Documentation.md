# OutLoud Testing Documentation

Team 07 (치르치르), Software Development Principles and Practice, Seoul National University<br>
Final version, 13 December 2026

> **In short.**
>
> - **Final build:** Build 155, commit [`fbca099`][c-final].
> - **Unit and integration:** 943 mobile and 870 backend tests pass (1 backend test skipped), the type check passes, lint reports 0 errors, and all four coverage targets are met. CI runs them on every push and pull request.
> - **Heuristic evaluation (Nov 4):** 3 evaluators reviewed the app; the main fix graded slides in parallel, cutting a 20-slide talk from 3 min to 16 s.
> - **UAT (Nov 16, Nov 23):** Cycle 2 testers accepted 63/69 and 68/69 steps. Feedback navigation and evidence playback passed for both testers. Repeatability of written feedback remains unmeasured. AI grading and audience Q&A failed.
> - **Alpha (Nov 30):** three first-time testers finished all five scenarios, 11 of 15 runs unaided (SUS 67.5–85).
> - **Beta (Dec 7–11, 9 testers):** 0 crashes and 0 ANRs from the installs that shared diagnostics, 0 server errors, and 20 of 20 AI feedback runs finished. The final build fixes the beta's bugs, lag and navigation problems; strict scores, Q&A that changes little with the audience, and comparing feedback across rehearsals remain open.
> - **AI module:** scores rank strong, mid and weak talks in order (11 of 12 slides, 1 tie), repeat within a median of 4 points, and every quote matched its transcript. In UAT, two anonymous respondents each rated 18 scripts. Only 7/36 scores were within ±10 of the human rating. With consent, Jooyoung graded two beta transcripts as the sole reviewer.

## Table of Contents

1. [Test activities at a glance](#1-test-activities-at-a-glance)
2. [Test responsibility and schedule](#2-test-responsibility-and-schedule)
3. [Unit and integration testing](#3-unit-and-integration-testing)
4. [Heuristic evaluation](#4-heuristic-evaluation)
5. [Acceptance testing (UAT)](#5-acceptance-testing-uat)
6. [Alpha testing](#6-alpha-testing)
7. [Beta testing](#7-beta-testing)
8. [AI module testing](#8-ai-module-testing)

## 1. Test activities at a glance

| Activity | Date | Who | What it tested | Main change it led to |
| --- | --- | --- | --- | --- |
| Automated tests | Every push and PR | GitHub Actions | 943 mobile and 870 backend tests, 4 coverage targets | Merge only when green |
| Heuristic evaluation | Nov 4 | 3 evaluators | The v8 app against usability heuristics | Progress states while waiting; slides graded in parallel (benchmark: 3 min → 16 s, §8.2) |
| UAT Cycle 1 | Nov 16 | A TA and 1 student | The six frozen stories on v10 | UAT steps rewritten from the tester's view; blind human-score survey added |
| UAT Cycle 2 | Nov 23 | 2 testers | 69 steps each, including the blind scoring survey | Faster take switching; clearer update controls |
| Alpha | Nov 30 | 3 first-time testers | 5 scenarios, unaided, plus SUS | Upload consent at first launch |
| Beta + telemetry | Dec 7–11 | 9 testers (3 assigned classmates, 6 invited) | The released app on testers' own phones | 11 fixes in the final build (§7.3) |

## 2. Test responsibility and schedule

**Who.** Each member owns the tests of one architectural layer. Each layer's owner and coverage target are set in our coverage policy ([`tools/coverage-policy.json`][policy]).

| Layer | Source scope | Test owner |
| --- | --- | --- |
| Mobile logic and storage | `mobile/src/**/*.ts` | Jooyoung |
| Mobile screens and components | `mobile/src/**/*.tsx` | Jaewon |
| Backend logic and services | `backend/rehearsals/services/**`, plus the models, limits, tasks and billing budget | Seoyeon |
| Backend API and runtime | All other application Python under `backend/` | Injoon |
| Testing on phones | Galaxy S22, Galaxy S23 Ultra, Galaxy Tab S7 FE, Galaxy S25 | All four members |

**Policy for new code.** The author of a feature or fix writes its tests in the same pull request. This includes a regression test for each bug fix.

**When.** GitHub Actions runs on every push and pull request. A pull request is merged only when both jobs pass:

- **Mobile job:** type check, lint, coverage-collector validation, all tests with the two mobile coverage targets, and the Android JavaScript bundle.
- **Backend job:** coverage-tool tests, Django system check, migration check, all tests on PostgreSQL 16, and the two backend coverage targets.

Before each release build, we check the main flows on a phone.

## 3. Unit and integration testing

### 3.1 Plan

| Layer | Frameworks and mocking | Coverage tool | Line / branch target | Why this target |
| --- | --- | --- | --- | --- |
| Mobile logic and storage | Node test runner; fakes for native modules, storage and the network | c8 | 85% / 75% | Recording, take selection and recovery must never lose audio. |
| Mobile screens and components | Node test runner, React test renderer, native-module loaders | c8 | 70% / 60% | Tests stand in for native parts; the microphone, playback and gestures are also checked on phones. |
| Backend logic and services | Django test runner, `unittest.mock`, recorded AI-provider responses | coverage.py | 85% / 75% | Scoring and quote checks decide what users see as feedback. |
| Backend API and runtime | Django/DRF test client, `unittest.mock` | coverage.py | 80% / 70% | Request and error paths need strong checks; setup code is harder to reach in tests. |

These targets were set on Oct 22 (Iteration 2) and have not changed.

**Scope and exclusions.** Every application file counts, and a file no test imports counts as 0%. Group coverage adds covered and total counts across files. The only exclusions are test files and test helpers, generated schema migrations, and type-only declaration files. Each run's `coverage/groups.json` lists every included and excluded file with the reason.

**Isolation.** AI and speech providers are never called in tests: the backend uses recorded provider responses and mocks, and provider keys are left empty. Backend tests run on a throwaway PostgreSQL 16 database, and concurrency tests use real row locks. Mobile tests replace native modules, file storage and the network with fakes.

**Commands.** From `mobile/` (Node 24, as in `.nvmrc`):

```sh
npm ci
npm run typecheck
npm run lint
node tools/validate-coverage.mjs
npm run test:coverage
```

From `backend/` (Python 3.12 and a PostgreSQL 16 database, with `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER` and `POSTGRES_PASSWORD` set and the provider keys left empty):

```sh
python -m pip install -r requirements-test.txt
python -m unittest discover -s ../tools -v
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python -m coverage run manage.py test --noinput
python -m coverage json
python ../tools/coverage_report.py backend --check
```

Each directory then has `coverage/groups.html` with the targets and results.

### 3.2 Results

**Final run:** 13 December 2026, final commit `fbca099` (Build 155), with the commands in §3.1. GitHub Actions also passed on this commit ([run 49104148311][ci-final]).

| Component | Frameworks | Target (line / branch) | Actual (line / branch) | Result |
| --- | --- | --- | --- | --- |
| Mobile logic and storage | Node test runner, c8 | 85% / 75% | 91.72% / 87.00% | Pass |
| Mobile screens and components | Node test runner, React test renderer, c8 | 70% / 60% | 86.01% / 81.60% | Pass |
| Backend logic and services | Django, `unittest.mock`, coverage.py | 85% / 75% | 93.99% / 87.74% | Pass |
| Backend API and runtime | Django/DRF, `unittest.mock`, coverage.py | 80% / 70% | 91.43% / 84.70% | Pass |

| Check | Result |
| --- | --- |
| Mobile tests | 943 pass, 0 fail, 0 skipped |
| Mobile type check, coverage-collector validation | Pass |
| Mobile lint | Pass (0 errors, 2 warnings) |
| Backend tests (PostgreSQL 16) | 870 pass, 0 fail, 1 skipped (needs an optional speech-model package) |
| Coverage-tool tests | 4 pass |

![Mobile coverage report](assets/testing/coverage-mobile-fbca099.png)
*Figure 1. Mobile coverage report (`mobile/coverage/groups.html`), commit `fbca099`.*

![Backend coverage report](assets/testing/coverage-backend-fbca099.png)
*Figure 2. Backend coverage report (`backend/coverage/groups.html`), commit `fbca099`.*

**Coverage over time.**

| Date | Build | Mobile tests | Backend tests | Coverage targets |
| --- | --- | ---: | ---: | --- |
| Oct 22 | Iteration 2 (`c4a3f48`) | 548 | 554 | Backend pass; both mobile groups below their line targets (80.7% and 61.8%) |
| Dec 8 | Build 100 (`19e2ce3`) | 910 | 850 | All 4 pass |
| Dec 13 | Build 155 (`fbca099`) | 943 | 870 | All 4 pass |

In October both mobile groups missed their line targets. The gap was closed by Build 100, and all four targets have been met since.

## 4. Heuristic evaluation

### 4.1 Plan

- **Participants and setting.** Three evaluators from other teams, in class (Iteration 3), on the v8 app.
- **Method.** Each evaluator walks through the main tasks and reports usability problems against standard usability heuristics.
- **What we record.** Each problem found, with the screen it appears on.

### 4.2 Results and changes

**Nov 4** · 3 evaluators · v8. Each rated 10 heuristics. Of 30 ratings, 18 were "No problem," 9 "Cosmetic" and 3 "Minor." The minor ratings concerned progress visibility, user control and small text.

| Finding | Change | Status in the final build |
| --- | --- | --- |
| Long wait for analysis, little progress shown | Slides graded in parallel; "Scoring…" per slide | Benchmark: 20-slide talk 3 min → 16 s (§8.2); beta median 11.2 s per feedback run |
| Small, cluttered text; unclear icons | Input to the v10 screen redesign | Improved |
| Audience field awkward | Audience chosen in Setup, plus a custom audience | Fixed |
| Replay controls hard to use | Listen back with Line by line and Full transcript views | Fixed |
| Purpose of slide cues unclear | Cues shown as "Must cover" points for each slide | Improved |
| Zero scores confusing | Levels from Beginning to Advanced, and "Not graded" instead of 0 | Fixed |
| Thin onboarding | Tutorial and a sample deck | Fixed |
| No confirmation or recovery after accidental deletion | Deleting a presentation now asks for confirmation. [`635abd5`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/635abd5) | Confirmation added. Recovery unverified. |

## 5. Acceptance testing (UAT)

### 5.1 Plan

- **Participants and setting.** Two cycles, in person, with testers from outside our team. Cycle 1 (Nov 16) had a TA and a student from Team 5, on v10. Cycle 2 (Nov 23) had two students, from Team 9 and Team 4.
- **Stories.** Six user stories frozen at the end of Iteration 3, quoted unchanged from the [Iteration 4 UAT workbook][uat1] and mapped to Req & Spec §5.11:

| Frozen story | Req & Spec | Acceptance criteria (Cycle 2) | Test procedure (Cycle 2 steps) |
| --- | --- | --- | --- |
| **Upload slides, practice.** As a presenter, I want to upload my own decks and practice my presentation by recording, so that I can use my own resources. | US‑01, US‑02 | The deck opens with its slides and cues; recording starts after the countdown and continues across slides. | Covered by transcription & recording steps 1–9. |
| **Transcription and recording.** As a presenter, I want to replay each slide's recording with an accurate transcript, so that I can find the parts that need improvement without losing my original wording. | US‑03 | Each slide's transcript keeps the spoken words and follows playback; a retake replaces one slide only after confirmation, and the other slides stay unchanged. | 24 steps: record two slides, listen back, redo slide 1, choose the new or old take, check both slides. |
| **Speech habit analysis.** As a presenter, I want to review my speaking pace, time per slide, filler words and pauses, so that I can identify sections to shorten and improve my delivery habits. | US‑05 | Words per minute is shown; filler words are underlined in the transcript, and non-fillers are not. | 4 steps in Review and Listen back. |
| **AI grading.** As a presenter who wants accurate numerical grading on my presentation, I want to receive a score that is within +/- 10 points of a score given by a human grader. | US‑12 | Overall and slide scores appear after scoring; the AI score is within ±10 of the script's blind human rating on the same rubric. | Blind survey (3 steps) plus 12 app steps: change the audience, update, read the scores and feedback. |
| **AI feedback consistency.** As a presenter who wants to receive written feedback on multiple practice presentations, I want the feedback to remain consistent for the same speech. | US‑04, US‑12 | Feedback points to the right moment, and "You said" plays the matching audio. The same speech should receive consistent written advice. | 6 steps to open feedback, navigate it and play quoted audio. §8 measures score repeatability. |
| **Q&A, target audience.** As a presenter who wants to prepare for questions on my presentation, I want to receive Q&A that reflects the target audience. | US‑06, US‑11 | Questions refer to specific slides; answers get relevant feedback; after the audience changes, new questions reflect it. | 20 steps: open Q&A, answer one question, change the audience, update the questions and compare. |

- **What we record.** Each step is marked Accepted, Rejected or Not Tested, with a satisfaction score (1–5) and, for failures, a severity (1 Severe, 2 Significant, 3 Moderate, 4 Minor).
- **Pass criteria.** A story passes for a tester when every step of its expected (positive) path is accepted and, for AI grading, the AI score is within ±10 of the script's blind human rating.

### 5.2 Results

**Cycle 1, Nov 16** · a TA and a student from Team 5 · v10. Upload and practice, transcription and recording, and speech habit analysis met their criteria. AI grading mostly passed, but the human comparison was not done; consistency was not tested because the repeated-talk steps took too long; and the Q&A audience effect was not established. We then rewrote the steps from the tester's view, added prepared scripts with a blind human survey, and set the Cycle 2 grading rule (within 10 points).

**Cycle 2, Nov 23** · 2 testers (Team 9, Team 4) · [workbook][uat2]

| Frozen story | Tester 1 (Nov 23) | Tester 2 (Nov 23) | Notes |
| --- | --- | --- | --- |
| Upload slides, practice | Pass | Pass | Uses transcription steps 1–9, so not counted again below. Tester 2 asked for clearer cue and record icons. |
| Transcription and recording | **Fail** (22/24) | Pass (24/24) | Tester 1: switching between old and new takes lagged (severity 2). Tester 2 noticed slight lag. Fixed Nov 25 (`3890d9e`). |
| Speech habit analysis | Pass (4/4) | Pass (4/4) | Tester 1: the transcript and overall feedback overlapped while scrolling (severity 1). Pauses are not shown as their own result (deferred, Req & Spec US-05). |
| AI grading | 12/15 steps accepted | 15/15 steps accepted | 3 survey steps and 12 app steps. Tester 1: 2 app steps and the in-range survey branch not tested; the update button was hard to see (severity 3). UAT grading target missed. Only 7/36 blind ratings were within ±10 (§8.2). |
| AI feedback consistency | 6/6 steps accepted | 6/6 steps accepted | Repeatability of written feedback remains unmeasured. Tester 2: tap to read the full feedback worked on some screens only. |
| Q&A, target audience | **Fail** (19/20) | **Fail** (19/20) | Tester 1: questions changed little with the new audience (severity 1). Tester 2: "Tap to update" did not appear after the change (step 16 rejected); the new questions did reflect the audience. |
| **All steps** | **63 / 69** | **68 / 69** | |

### 5.3 Findings and changes

| Finding | Severity | Status in the final build |
| --- | --- | --- |
| Lag when switching takes | 2 Significant | Fixed Nov 25 ([`3890d9e`][c-3890d9e]); saved reads made faster in the beta fixes (§7.3) |
| Unclear update controls | 3 Moderate | Fixed: finished feedback opens without an update step, and the overall score shows "Scoring…" while it updates |
| Q&A barely changes with the audience | 1 Severe | Not changed: each question is generated for the chosen audience, but stronger differences are future work |
| Overlap while scrolling | 1 Severe | Fixed in the final build. The transcript and overall feedback no longer overlap. |
| Hard-to-find Q&A | — | Fixed: Q&A opens from Overall Review and states when it unlocks; the tutorial shows the swipe up |
| Score criteria not explained | — | Improved: slide feedback shows the level reached on each criterion |

## 6. Alpha testing

### 6.1 Plan

- **Participants and setting.** Three classmates assigned to us through the course's alpha/beta sign-up, none of whom had used OutLoud before. One session on Nov 30, in class and in person, on the ONE Store build, with a team member observing.
- **Scenarios.** Five tasks based on the UAT stories: (1) record a presentation and check its transcripts, (2) read the AI feedback, (3) read and interpret the scores, (4) review speech habits, and (5) practice Q&A for a chosen audience.
- **What we record.** For each scenario: completion (unaided, with difficulty, or failed), where the tester got stuck, and their comments. Each tester then fills in the SUS questionnaire.
- **Pass criteria.** Each scenario is completed, unaided or with difficulty. No SUS target was set.
- **Feedback and bug handling.** Testers comment during the session and in the workbook. Each issue gets a severity on the UAT scale; the most severe are fixed first, before the beta where possible.

### 6.2 Results

**Run:** Nov 30 · 3 testers · [Alpha workbook][alpha]

| Tester | Scenario outcomes | SUS score | Against criterion |
| --- | --- | ---: | --- |
| Tester 1 | 4 unaided, 1 with difficulty (Q&A) | 67.5 | Pass (5/5) |
| Tester 2 | 3 unaided, 2 with difficulty | 77.5 | Pass (5/5) |
| Tester 3 | 4 unaided, 1 with difficulty | 85.0 | Pass (5/5) |

All 15 scenario runs were completed: 11 unaided and 4 with difficulty.

### 6.3 Findings and changes

| Finding | Severity | Status in the final build |
| --- | --- | --- |
| Q&A entry hard to find | 3 Moderate | Fixed in the beta fixes (§7.3) |
| Upload consent asked in the middle of use | 3 Moderate | Fixed in Build 99: consent on first launch ([`3bf30af`][c-3bf30af]) |
| Slide scores unclear (no maximum or criteria shown) | 3 Moderate | Improved: slide feedback shows the level reached on each criterion |
| First slide had no score | 4 Minor | Fixed: opening and closing slides are graded ([`c294a5d`][c-c294a5d]) |
| Mixed-language words in transcripts when speech is unclear | 4 Minor | Open |
| Recording seemed to stop when the screen locked | 4 Minor | Open: Android stops background microphone use |

## 7. Beta testing

### 7.1 Plan

- **Release.** Build 101 (commit [`6eac59e`][c-6eac59e], tag `outloud-onestore-v101-20261210`, added on Dec 10 when its source was committed) on ONE Store. The same app code was also posted in `#testing-team07` on Dec 6 as a sideload APK under a separate package, which did not include the Firebase configuration, so Firebase saw only ONE Store installs.
- **Participants and setting.** At least 3 external testers recruited through our own contacts, plus the classmates assigned by the TA, on personal phones, without a team member present, Dec 7–11 (the course-wide beta window; our plan first said Dec 3–11).
- **What we record.** Written feedback in a short form (liked, could be better, other comments), which replaced the daily checklist and optional interview in our plan; server data from every install; and Firebase crash, ANR and usage data from installs that turn on diagnostics.
- **Pass criteria.** The objectives and success criteria of our beta plan, submitted Nov 29 ([plan][betaplan]):

| Objective | Success criterion in the plan |
| --- | --- |
| 1. Testers use the app on their own | At least 2/3 of external testers finish setup, a rehearsal and AI feedback without help |
| 2. Scores improve with practice | Among testers with 2+ scored attempts, at least 60% gain 15+ points, and the median change is positive |
| 3. AI results are useful and grounded | At least 80% of sampled AI scores within 10 points of two independent reviewers' average score; at least 80% of feedback items supported; median usefulness at least 4/5 |
| Telemetry | ANR < 1%, crash count, feature use, feedback response time |

- **Feedback and bug handling.** Bugs reach us through the in-app Report a problem form and `#testing-team07`, and we review them daily. Lost recordings and bugs that block a rehearsal come first. Each fix is a commit on the release branch (linked in §7.3) and is closed only after a team member repeats the steps on a phone.

### 7.2 Results

**Run:** Dec 7–11 · Build 101 (`6eac59e`) · 9 testers

**Participants.** 9 testers: the 3 classmates from the alpha (the course assignment carries over to the beta) and 6 users we invited. 2 of the classmates and all 6 invited users sent written feedback, in 5 responses; one was written jointly by 4 students who tested together. 11 installations were active on the server, including our own phones.

**Results against the plan.**

| Objective | Result | Against criterion |
| --- | --- | --- |
| 1. Use without help | Not measured as planned (no checklist). The 5 written responses comment on recording, feedback, redoing slides and Q&A, so those features were reached. | Not measured |
| 2. Scores improve with practice | 2 testers scored the same talk twice or more (Team Records): 44 → 60 (+16) across 14 rehearsals, and 42 → 67 (+25) over two attempts; median gain +20.5. | Met (2 of 2); too few testers to generalize |
| 3. AI useful and grounded | Testers liked that feedback found missing explanations; 2 of 5 responses found scores strict. With consent, Jooyoung graded two beta transcripts outside the planned study-site sample (§8.2). | Review completed. Planned agreement rate unmeasured. |

**Telemetry.**

| Metric (course requirement) | Target | Result | Verdict | Source | Related stories |
| --- | --- | --- | --- | --- | --- |
| ANR rate | < 1% | 0 ANRs from Nov 14 to Dec 13 (0%), from the 4 beta installs that turned on diagnostics and our own phones | Met | Firebase Crashlytics | All |
| Crashes | — | 0 crashes during the beta. 2 crashes on record, both before the beta (Dec 5 deliberate test crash; Dec 6 animation crash, fixed). Crash-free sessions 98.37% over 30 days. | Met (no beta crashes) | Firebase Crashlytics | All |
| Response time | < 500 ms | Median 77 ms, p95 1,182 ms (1,445 requests, Dec 13 00:05–11:03 KST); median 68 ms, p95 1,780 ms, 89% under 500 ms (290 requests, Dec 13 18:51–20:18 KST). The slow requests are slide-profile and Q&A status reads that wait on AI work. Measured on Dec 13 because the beta-week timing log was replaced by a server update. | Median met; p95 not met | Server timing log | All |
| Server errors | — | 0 (no 5xx responses): about 9,600 requests on Dec 7–11 (read on Dec 11, before that log was replaced by a server update) and both Dec 13 windows | Met | Server timing log | All |
| AI feedback runs (app-specific) | All finish | 20 of 20 finished; median 11.2 s, p90 41.4 s, max 87.5 s | Met | Server database | US‑04, US‑12 |

**Usage of each feature** (server database, Dec 7–11; includes our own phones):

| Feature | Count | Story |
| --- | ---: | --- |
| Active installations | 11 | — |
| Presentations uploaded | 27 | US‑01 |
| Rehearsals recorded | 58, plus 6 spoken Q&A answers (63 of 64 recordings completed) | US‑02 |
| Slide recordings transcribed | 143 of 143 | US‑03 |
| Slides redone (new takes) | 25 slides, 32 extra takes | US‑07 |
| Transcript word corrections | 0 | US‑03 |
| AI feedback runs | 20 | US‑04, US‑12 |
| Audience question sets | 19 (18 finished, 1 waiting on slide descriptions) | US‑11 |
| Spoken Q&A answers | 6 | US‑11 |
| Translated texts | 346 | US‑10 |

Firebase Analytics recorded 8,504 events from 7 users on Dec 7–13, most of them from our own final-build testing. Because diagnostics are opt-in, the feature counts above come from the server database, which covers every install.

**What testers said.**

- *Liked:* transcription in more than one language, sentence-by-sentence replay with the slides, several feedback points per slide, redoing only the slides that need it, feedback that found missing explanations, suggested sentences to say instead, realistic audience questions, and a clean interface with fast animations.
- *Could be better:* scores felt strict (2 of 5 responses); lag after many recordings on 10–11-slide presentations; the overall feedback page did not scroll; Q&A was hard to find and its questions quoted the talk awkwardly; swipes felt inconsistent; the opening slide got no feedback; no full transcript of the whole talk; no side-by-side comparison of feedback between rehearsals; worry about uploading slides to a small team's server (2 responses); awkward Korean wording; the tutorial was hard to reopen; a sample rehearsal with recorded audio and feedback was missing.

### 7.3 Findings and changes

| Finding | Severity | Status in the final build |
| --- | --- | --- |
| Overall feedback page did not scroll | 2 Significant | Feedback pages always scroll ([`21bdffa`][c-21bdffa]) |
| Lag on long presentations after many recordings | 2 Significant | Cached reads, thumbnails decoded at size, no refetch on open ([`6198876`][c-6198876], [`b0347c5`][c-b0347c5], [`750328f`][c-750328f], [`4119646`][c-4119646]) |
| Transcription stopped (provider key rejected, Dec 11–12) (found by us) | 1 Severe | Transcription moved to the same model through OpenRouter, with a 2-hour daily audio limit per phone ([`84a0ffa`][c-84a0ffa]) |
| Leaving while recording lost the take without asking (found by us) | 1 Severe | Back asks whether to stop and save, discard, or keep recording ([`635abd5`][c-635abd5]) |
| Q&A hard to find | 3 Moderate | Q&A opens from Overall Review once more than half the slides are recorded with speech, and states the rule ([`699b676`][c-699b676], [`f471e0c`][c-f471e0c]) |
| Q&A questions quoted the talk awkwardly | 3 Moderate | Each question stays on the point it quotes ([`c294a5d`][c-c294a5d]) |
| Inconsistent swipes | 3 Moderate | Less sensitive swipes that work the same on every page ([`4119646`][c-4119646], [`be4fda5`][c-be4fda5], [`90b5057`][c-90b5057]) |
| Opening and closing slides were not graded | 3 Moderate | Graded on their own criteria, such as the hook and the takeaway ([`c294a5d`][c-c294a5d]) |
| Raw status codes in review (found by us) | 3 Moderate | Plain messages, with Try again for a failed transcription ([`4f6a1af`][c-4f6a1af]) |
| No way to remove a presentation (found by us) | 4 Minor | Deleting a presentation removes its rehearsals and audio on the phone and the server ([`635abd5`][c-635abd5], [`650fe3d`][c-650fe3d]) |
| No full transcript of the whole talk | 4 Minor | Listen back has a Full transcript view beside Line by line ([`49d34c7`][c-49d34c7]) |
| Scores feel strict | 3 Moderate | Not changed: calibration needs more human ratings (§8.2) |
| No side-by-side feedback across rehearsals | 4 Minor | Not changed: Compare takes shows time, fillers, key points and pace; comparing feedback is future work |
| Worry about uploading slides | 4 Minor | Not changed: the consent dialog states what is uploaded, to which providers, and the 30-day deletion; deleting a presentation removes it from the server |

## 8. AI module testing

### 8.1 Plan

- **What is tested.** The grader that turns a slide and the words spoken on it into rubric levels, a score from 0 to 100 and quoted feedback (pipeline `feedback-v3.1`).
- **Evaluation set.** 45 Korean cases in [`docs/testing/ai-evaluation/blind-rating/`](https://github.com/snuhcs-course/swpp-2026-project-team-07/tree/f2f0cc87b8290ee18b0a0808d840c624b8cd9838/docs/testing/ai-evaluation/blind-rating): 15 slides from two decks (water cycle, Seoul), each with a strong, a mid and a weak script, plus the slide and its target audience. The 36 content-slide cases are graded; the 9 title and closing slides were not graded by the grader of that time (the final build grades them, [`c294a5d`][c-c294a5d]). The set is committed in [`f2f0cc8`][c-f2f0cc8], and no case has been removed or edited.
- **Reference labels.** Each script has an intended level, set by Seoyeon, who chose the decks, audiences and levels; an AI coding agent wrote the scripts to match. In the UAT Cycle 2 blind survey (Nov 20–23), anonymous respondents scored their assigned scripts with OutLoud's rubric before seeing the AI score.
- **Tests and thresholds.**

| Test | How each case is judged | Threshold | Declared |
| --- | --- | --- | --- |
| Human agreement | Pass if \|AI score − human score\| ≤ 10 | Every case within ±10 | Nov 16 (UAT workbook), before the survey; Beta (Nov 29) required ≥80% using the two-reviewer mean (§7.1) |
| Level ordering | Pass if a slide's scores are strong > mid > weak | None (measurement) | — |
| Repeatability | Spread (max − min) of 3 scores of the same talk | None (measurement) | — |
| Output validity | Every quote matches the transcript, every level is one of the rubric's four, totals are recomputed | 100%, enforced in code | Iteration 3 |
| Processing time | Median time of the old one-slide-at-a-time pipeline vs the parallel one, on 4 fixed English workloads | None (measurement) | — |

- **Settings and command.** Model `gpt-6-luna`, reasoning effort `low`, default temperature (the API takes no seed), prompt `feedback-v3-prompt-4`, rubric `presentation-score-v2`. The survey bank was graded by the deployed server (Nov 20–23). The repeatability run (Dec 10, grading engine of Build 100, `19e2ce3`) calls the model three times per talk with [`repeatability-2026-12-10/scripts/run.sh`](https://github.com/snuhcs-course/swpp-2026-project-team-07/tree/f2f0cc87b8290ee18b0a0808d840c624b8cd9838/docs/testing/ai-evaluation/repeatability-2026-12-10); its inputs and raw outputs are in the same folder.

### 8.2 Results

| Metric | Date, commit | Result | Against threshold |
| --- | --- | --- | --- |
| Human agreement | Nov 20–23, survey bank | 7 of 36 within ±10 (19%) | UAT grading target missed. Beta agreement criterion unmeasured as planned. |
| Level ordering | Nov 23, survey bank | 11 of 12 slides in order, 1 tie, 0 reversed | Measurement |
| Repeatability | Dec 10, `19e2ce3` engine | 27 of 27 runs scored; spread 0–10, median 4 | Measurement |
| Output validity | Nov 23, survey bank | 480 of 480 quotes matched | Pass |
| Processing time | Nov 17, benchmark | 20-slide talk: 183.7 s → 16.1 s (11.4× faster) | Measurement |

#### UAT grading agreement and beta transcript review

In Cycle 2, two anonymous survey respondents each rated 18 different scripts before seeing the AI score, covering all 36 once. Neither finished the survey's second part (rating the AI feedback), so only their blind scores are used. 7 of 36 scores were within ±10 points of the AI (mean absolute difference 25.2, r = 0.55). Adding 7 scores from two unfinished sessions of the survey's first version (Nov 20–22) gives 8 of 43 within ±10 (r = 0.48).

<p><img src="assets/testing/ai-humans.png" alt="AI and tester means by level" width="420"></p>

*Figure 3. Mean score by intended level, AI vs the two anonymous survey respondents.*

With the testers' consent, Jooyoung graded two beta rehearsal transcripts using the same rubric as OutLoud. On a weaker talk, the scores were within 10 points. On an outstanding talk, both gave full marks and identified similar strengths. We omit the transcripts and detailed review notes to protect tester privacy. Each transcript had one human rating. The beta plan required the average of two independent reviewers, so its agreement rate could not be calculated.

#### Scores follow the intended quality level

Mean scores on the 36 graded cases were strong 83.4, mid 48.1 and weak 20.8. 11 of 12 slides came out in the expected order. The exception is water slide 6, where the mid and weak scripts both scored 42.

<p><img src="assets/testing/ai-ordering.png" alt="AI score by intended level" width="420"></p>

*Figure 4. AI score of each graded script by intended level.*

#### Repeat scores stay within a few points

Each of 9 talks was scored 3 times with the same input. All 27 runs gave a score, and the spread (max − min) was 0–10 points, median 4. An earlier run with the previous rubric (Nov 12, 10 talks) also had a median spread of 4; one of its talks hit the output limit on every run, which led to the output limits, retries and "Feedback failed" handling used since.

<p><img src="assets/testing/ai-repeat.png" alt="Three scores per talk" width="420"></p>

*Figure 5. Three scores of the same talk, for 9 talks.*

#### Every quote matched its transcript

All 480 quotes in the 36 graded cases matched their scripts. Every AI result passes these checks in code before a user sees it, and backend tests cover them with recorded provider responses (§3):

- each quote must match words in the transcript of the slide it refers to;
- each criterion must use one of the rubric's four levels, and the server recomputes the totals;
- a result with missing or invalid parts is retried and, if it still fails, shown as "Feedback failed" instead of a wrong score.

#### Parallel grading cut processing time

On Nov 17, Seoyeon compared the old one-slide-at-a-time pipeline with the new parallel one. Both used the same model on four fixed English workloads (32 runs, 292 model calls).

| Slides / words | Old median | New median | Faster by | Valid results, old / new |
| --- | ---: | ---: | ---: | ---: |
| 2 / 116 | 39.1 s | 8.1 s | 4.8× | 4/5 / 5/5 |
| 6 / 355 | 75.8 s | 8.7 s | 8.7× | 3/5 / 5/5 |
| 10 / 1,456 | 103.7 s | 10.3 s | 10.1× | 0/3 / 3/3 |
| 20 / 2,927 | 183.7 s | 16.1 s | 11.4× | 0/3 / 3/3 |

The benchmark measures AI processing only. In the beta, a whole feedback run took a median of 11.2 s (§7.2).

#### Failure analysis

- **Mid and weak talks.** Testers and the AI agree on strong talks (83 vs 80). Testers scored mid talks as high as strong ones (81) and weak talks at 48, while the AI gave 48 and 21: the AI is much stricter on talks that cover a slide only in part. This matches the beta comment that scores feel strict (§7.2).
- **Limits.** The scripts were AI-drafted, and each script was rated by only one tester, so this shows the direction of the gap, not its exact size. More human-rated evaluation is needed before the result is conclusive.
- **What changed.** The grading prompt and rubric for content slides were not tuned to these results, so the figures above still describe how the final build grades those slides. The final build adds grading for opening and closing slides, which this set does not test. Calibrating scores against more human ratings is the main next step.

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
[ci-final]: https://github.com/snuhcs-course/swpp-2026-project-team-07/actions/runs/49104148311
[c-f2f0cc8]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/f2f0cc87b8290ee18b0a0808d840c624b8cd9838
[c-final]: https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/fbca09939a3540ae2d01f7bfe53a25f916f7fafa
