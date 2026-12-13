# OutLoud Design Documentation

Team 07 (치르치르) · Rev. 7.0 (final) · 13 December 2026

> **OutLoud's phone app handles slides, recording and playback; a server turns the audio into per-slide and whole-talk feedback, a combined score over the takes the user keeps, and audience questions.**
>
> - **App (Expo/React Native):** renders the PDF and records one continuous audio stream, uploading each slide's audio as soon as the slide ends. Every take is kept on the phone, so playback and choosing takes work offline.
> - **Server (Django REST, Celery, PostgreSQL on Azure):** the API saves each job and the app polls it; workers transcribe with Scribe v2, grade each slide while the user is still talking, then grade the whole talk. One LLM through OpenRouter also writes slide cues, Audience Q&A and English/Korean wording.
> - **Design principles:** AI output is validated in code and scores are computed from rubric levels; job state lives in PostgreSQL, so a crash delays work but never loses it; each phone gets its own access token, with no account. Observer, Adapter and Proxy patterns isolate shared settings, the native recorder and per-phone data access.
>
> **Final build:** Build 155 (commit `fbca099`).

User-facing behavior is specified in the Requirements and Specification document, and verification and results are in the Testing Documentation.

## Table of Contents

1. [Document Revision History](#1-document-revision-history)
2. [System Architecture](#2-system-architecture)
   - [Technology stack](#technology-stack)
   - [Components](#components)
   - [Data flow](#data-flow)
   - [Reliability, access and privacy](#reliability-access-and-privacy)
   - [Architectural decisions](#architectural-decisions)
3. [Frontend Architecture](#3-frontend-architecture)
   - [Module structure](#module-structure)
   - [Navigation and screens](#navigation-and-screens)
   - [State and storage](#state-and-storage)
   - [Background hosts](#background-hosts)
   - [Example: a live recording through the layers](#example-a-live-recording-through-the-layers)
   - [Language and theme](#language-and-theme)
4. [Backend Architecture](#4-backend-architecture)
5. [Data Model](#5-data-model)
   - [On the phone](#on-the-phone)
   - [On the server](#on-the-server)
6. [Backend API](#6-backend-api)
   - [Conventions](#conventions)
   - [Routes](#routes)
   - [Example](#example)
   - [Usage limits and cost control](#usage-limits-and-cost-control)
7. [Core Workflows](#7-core-workflows)
   - [First run and upload consent](#first-run-and-upload-consent)
   - [Import and setup](#import-and-setup)
   - [Rehearsal with live feedback](#rehearsal-with-live-feedback)
   - [Review and playback](#review-and-playback)
   - [Redo slides](#redo-slides)
   - [Audience Q&A](#audience-qa)
   - [Delete a presentation](#delete-a-presentation)
   - [Diagnostics and problem reports](#diagnostics-and-problem-reports)
8. [AI and Analysis](#8-ai-and-analysis)
   - [Transcription and alignment](#transcription-and-alignment)
   - [Feedback and scoring](#feedback-and-scoring)
   - [Audience Q&A](#audience-qa-1)
   - [Slide cues](#slide-cues)
   - [Display translation](#display-translation)
9. [Design Patterns](#9-design-patterns)
   - [Observer: one language setting, every screen](#observer-one-language-setting-every-screen)
   - [Adapter: the native live recorder](#adapter-the-native-live-recorder)
   - [Proxy: installation-scoped data access](#proxy-installation-scoped-data-access)
10. [Limitations and Future Work](#10-limitations-and-future-work)

## 1. Document Revision History

| Version | Date | Change |
| --- | --- | --- |
| 1.0 | 2026-09-28 | First design: system architecture, data model, API and speech-to-slide alignment. |
| 2.0 | 2026-10-09 | Iteration 1 design: PDF import, recording, Whisper transcription and AI coaching, with proposed extensions for Iteration 2. |
| 3.0 | 2026-10-21 | Iteration 2 design: Scribe transcription, AI scoring and Audience Q&A. |
| 3.1 | 2026-10-23 | Clarified the upload and consent order and recovery after failures. |
| 4.0 | 2026-11-05 | Iteration 3 design: shared-code demo access, compact review screens and recovery. [Preserved revision](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/ffe1d3acf8be31e57a113ed2ebe0c71231bc82d0/docs/design/design-documentation.md) |
| 5.0 | 2026-11-20 | Iteration 4 design: per-slide live upload, Feedback v3 grading with Rubric V2, and retakes. [Preserved revision](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/6576052/docs/design/design-documentation.md) |
| 6.0 | 2026-12-04 | Iteration 5 design: ONE Store release with per-installation workspaces, English and Korean display, and three design patterns. |
| 7.0 | 2026-12-13 | Final build: live per-slide feedback as the default recording path, presentation deletion, opt-in diagnostics and transcription through OpenRouter. |

## 2. System Architecture

### Technology stack

| Layer | Main libraries | Used for |
| --- | --- | --- |
| App UI | Expo SDK 57, React Native 0.86, TypeScript, Gesture Handler, Reanimated, React Native SVG | Screens, swipe navigation and animation |
| App storage and PDF | expo-sqlite, Expo FileSystem, Expo Secure Store, react-native-pdf, Expo Document Picker | Slides, takes and settings on the phone; the installation token; PDF import and display |
| Recording | Local Expo module `outloud-recorder` (Android `AudioRecord`); Expo Audio | Live capture as one PCM16 mono 16 kHz stream with sample-count timestamps; Expo Audio records only the whole-recording fallback |
| Server | Django 5.2, Django REST Framework, Gunicorn, Celery 5.6, Redis 7, PostgreSQL 16 | REST API, background jobs and job state |
| Edge | Caddy 2, nginx | TLS, routing, request limits and private media |
| PDF and audio | pypdf, pypdfium2, Pillow, PyAV, Silero VAD on ONNX Runtime | Slide text, slide images for the cue model, audio decoding, and skipping silent audio before transcription |
| AI | OpenRouter: ElevenLabs Scribe v2 for speech-to-text; Responses API for LLM tasks | Transcripts with word timestamps; cues, feedback, Q&A and translation. Two model settings, one for feedback grading and one for the other text tasks; both default to `openai/gpt-6-luna`. |
| Diagnostics | React Native Firebase 27 (Crashlytics, Analytics) | Crash, ANR and usage events, only when the user turns diagnostics on |

### Components

![OutLoud deployment: Android app, Azure VM services and external providers](assets/design/architecture.png)

*Figure 1. Deployment: the Android app, the services on the Azure VM, and external providers.*

| Component | Responsibility | Talks to |
| --- | --- | --- |
| OutLoud app | PDF display, recording, playback, which take plays for each slide, and the language and theme settings. Everything except analysis works offline. | Caddy (HTTPS: REST/JSON and multipart audio uploads), Firebase, Google Form |
| Caddy | TLS termination; routes `/store/*` to OutLoud's nginx and passes the client IP | nginx |
| nginx | Per-IP write and connection limits; rejects plain-HTTP and browser-origin requests; sends a media file only after the API has authorized it (`X-Accel-Redirect`) | Django API, media volume |
| Django REST API | Checks the installation token, scopes every query to that installation, stores uploads, and saves a job row before queuing it | PostgreSQL, Redis, media volume |
| Celery workers | Run transcription, cue, feedback, Q&A and translation jobs; validate every AI response and compute scores before saving | PostgreSQL, media volume, OpenRouter |
| Celery Beat | Queues the recovery task every 30 seconds and the retention purge every hour | Redis |
| PostgreSQL | The source of truth: installations, decks, recordings, transcripts, job state, AI results and the spending ledger | |
| Redis | Celery broker and the API's rate-limit counters | |
| Media volume | PDFs, rendered slide images and audio files; never served without an authorized request | |

### Data flow

**Rehearsal to feedback:**

<p align="center"><img src="assets/design/live-sequence.png" alt="Live recording: from segment upload to results" width="580"></p>

*Figure 2. A live recording, from segment upload to results.*

1. **Record.** The phone records one continuous audio stream and closes an upload segment at every slide change, or every 60 seconds on a long slide. See [Example: a live recording through the layers](#example-a-live-recording-through-the-layers).
2. **Transcribe.** Each segment is uploaded as soon as it closes. A worker skips it if it holds no speech; otherwise Scribe v2 transcribes it. See [Transcription and alignment](#transcription-and-alignment).
3. **Grade each slide.** When all of a slide's segments are transcribed, the server queues a grading job for that slide while the user keeps recording. See [Feedback and scoring](#feedback-and-scoring).
4. **Grade the whole talk.** When the recording ends, the phone uploads the full recording. The server checks that it matches the segments sample for sample, aligns the words to slide visits, and queues the whole-talk assessment if more than half the gradable slides were spoken on.
5. **Show results.** The app polls job status and shows each result as it is saved. If a job fails, the recording stays playable on the phone and the job can be retried.

The other flows (import, the whole-recording fallback, retakes, Audience Q&A and deletion) are described from the user's side in [Section 7](#7-core-workflows), and translation in [Section 8](#display-translation).

### Reliability, access and privacy

**Job recovery.** PostgreSQL is the source of truth for job state. Redis only carries job IDs to Celery, so a lost message delays work but never loses it. A worker claims a job by writing a fresh token in one conditional update before calling a provider, and only the current claim holder can save a result, so a late or duplicate delivery is ignored. Every 30 seconds, Celery Beat runs a recovery task that re-queues interrupted transcription, cue, feedback, Q&A, live-capture and translation work. [Beat schedule](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/config/settings.py#L63-L68) · [Recovery tasks](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/tasks.py#L34-L47)

Figure 3 shows the pattern on a live segment, the job that runs during every recording. Cue, feedback, Q&A and translation jobs use the same claim token and Beat recovery with their own state names.

<p align="center"><img src="assets/design/job-lifecycle.png" alt="Live segment job states" width="640"></p>

*Figure 3. States of a live segment's transcription job.*

**Access without accounts.** The app needs no login or code.

- **Enrollment.** On first upload, the app enrolls the installation with `POST installations/`. The token stays in secure storage and only its hash is stored on the server.
- **Retention and withdrawal.** Data of an installation inactive for 30 days is purged. Withdrawing upload consent calls `DELETE installations/current/`, which expires the token and runs the same purge at once; if it is interrupted, the hourly purge finishes it.

[Withdrawal](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/public_retention.py#L24-L33) · [Public access](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/public_access.py) · [Ownership scope](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/ownership.py) · [Retention](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/public_retention.py)

**Data sent outside OutLoud.**

- **OpenRouter.** Provider keys and raw responses stay on the server. Audio goes only to Scribe v2; the LLM receives text, plus rendered slide images for cues. [Section 8](#8-ai-and-analysis) lists what each task sends.
- **Firebase.** Crash, ANR and usage events, only when the user turns diagnostics on (off by default). See [Diagnostics and problem reports](#diagnostics-and-problem-reports).
- **Google Form.** A problem report is sent only when the user submits the in-app form.

### Architectural decisions

| Decision | Why | Instead of |
| --- | --- | --- |
| Thick client, server analysis | The phone holds everything needed to rehearse and replay, so that works offline; everything that needs a provider key or heavy processing runs on the server, so keys never reach the phone. | Calling AI providers from the phone; streaming audio back from the server |
| Asynchronous jobs with REST polling | The API answers at once with a saved job; workers do the slow work. Polling survives network changes and app restarts. | WebSockets or push notifications |
| Job state in PostgreSQL with claim tokens | A duplicate or late worker cannot overwrite a newer result, and no transaction stays open during a provider call. | A Redis lock, which can expire separately from the job; a row lock held for minutes during the provider call |
| Per-installation tokens | No sign-up step, and each phone sees only its own data. | Accounts with email or Google sign-in |
| One AI gateway (OpenRouter) | One key and one spending ledger for all models; each task's model is a configuration setting. | A separate SDK and key per provider |
| AI output treated as untrusted input | The model cannot invent evidence or arithmetic: responses are schema-checked, citations must resolve, and code computes the scores ([Section 8](#8-ai-and-analysis)). | Using the model's numbers and quotes as they come |
| One microphone stream, cut into segments | No gap at slide changes, and playback and analysis use the same samples. The cost is storing the audio twice on the phone. | Restarting the recorder at each slide; two recorders |
| Each slide is its own grading job, started during the recording | Grading overlaps the talk, so most feedback is ready soon after it ends; a slide never waits for the others, and a retaken slide is re-graded alone. With concurrent grading, a 20-slide benchmark fell from 183.7 s to 16.1 s; the production VM runs one job at a time, so there grading during the talk is what keeps feedback quick. | One LLM call for the whole talk after it ends |
| Recordings kept separate from take choices | A retake changes which audio plays for a slide without editing any recording, so evidence timestamps stay valid. | Splicing the new take into the old recording |

## 3. Frontend Architecture

The app is a single Expo/React Native bundle. It does not use a navigation library's screen stack: `AppShell` keeps its own stack of screen layers, and background hosts mounted next to that stack do all long-running work, so screens only render state and send user actions.

### Module structure

| Folder | Contents |
| --- | --- |
| `src/app/` | App entry (a single Expo Router route). Loads fonts, applies the theme and the diagnostics setting, then mounts `AppShell`. |
| `src/screens/` | `AppShell` and one component per screen: Home, Upload, Rehearse, Overall Review, Slide feedback, Overall feedback, Listen back, Compare takes, Audience Q&A and the processing screen. |
| `src/features/` | One folder per area (recording, rehearsal, feedback, qa, presentations, transcription, localization, pdf), each with its stores, hooks, background hosts and API calls. |
| `src/domain/` | Pure logic with no I/O: the take model (`Run`), slide timing, transcript lines and playback spans. |
| `src/services/` | Low-level access: the HTTP client and installation token, SQLite storage, upload consent, telemetry and problem reports. |
| `src/design/` | Tokens, the light and dark themes, English and Korean wording, and shared UI such as the page frame, sheets and toggles. |
| `src/contracts/` | TypeScript types for API responses. |
| `modules/outloud-recorder/` | The native Kotlin recorder behind a TypeScript interface (see [Adapter](#adapter-the-native-live-recorder)). |

Imports point downward: screens use features, features use domain and services, and domain code does no I/O, so it can be tested directly.

### Navigation and screens

`AppShell` holds an array of layers, each with a screen name, presentation, slide and selection. Going to a screen that is already in the stack returns to that layer with its local state intact; otherwise a new layer is pushed. The Android Back button and the back swipe pop layers. [AppShell](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/AppShell.tsx) · [Screen names](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/shared.ts#L19)

![Main screen flow in the final build](assets/design/screen-flow.png)

*Figure 4. Main screen flow.*

| Area | Main components | Responsibility |
| --- | --- | --- |
| First run and Home | `HomeTutorial`, `storePrivacyDialog`, `HomeScreen`, `deletion.ts` | Show the eight-page guide and the required upload consent, then open, add or delete presentations from the carousel. |
| Import and setup | `UploadScreen`, `PresentationSetup` | Import a PDF, show progress, and set the audience and target duration. |
| Rehearsal | `RehearseScreen`, `LandscapeRehearse`, `CaptureEngine`, `CueGuidancePanel` | Move through slides in either orientation, show cues, run the microphone, and ask before leaving a recording. |
| Review | `WaitScreen`, `OverviewScreen`, `ReviewScreen`, `FeedbackScreen`, `TranscriptCorrections` | Show processing progress, overall and per-slide results, the audio cited in feedback, and confirmed transcript corrections. |
| Playback and retakes | `ListenBackKaraokeScreen`, `CompareScreen` | Play saved audio with a transcript that can be swiped or tapped to seek, and choose which take to keep for a slide. |
| Audience Q&A | `QAScreen`, `AnswerRecorder` | Present questions and follow-ups, record answers, and show answer feedback. |
| Settings | `LanguageToggle`, `ThemeToggle` | Switch English/Korean and light/dark. |
| Problem reports | `ReportProblemButton`, `BugReportSheet` | Open the in-app report form on every screen, post it to our Google Form, and block it while recording. |

### State and storage

All persistent app state goes through one module, `services/storage.ts`: a key-value table in SQLite (WAL mode, synchronous writes) with change listeners. Feature stores such as the presentation store build on it, and screens subscribe with `useSyncExternalStore`, so a write from any screen or host re-renders every screen that reads that key ([Observer](#observer-one-language-setting-every-screen)). There is no Redux or query-cache library. [Section 5](#5-data-model) lists what is stored.

### Background hosts

Hosts are components that render nothing. `AppShell` mounts them once, so their work continues on any screen. Each reads saved state, calls the server and writes results back to storage, so work also resumes after the app restarts.

| Host | Work |
| --- | --- |
| `IncrementalCaptureHost` | Uploads live segments from a durable outbox and follows the server's per-slide progress. |
| `AnalysisHost` | Uploads and transcribes whole-recording fallback takes. |
| `FeedbackV3Host` | Starts feedback for each new recording as soon as its transcription completes. |
| `InitialQaHost` | Prepares Audience Q&A once more than half the slides have been recorded with speech. |
| `SelectedPreparationHost` | Fetches translated wording for the presentation in view when the app language differs from the spoken one. |
| `DefaultRequirementsHost` | Syncs audience and timing settings that were edited offline. |

### Example: a live recording through the layers

![A live recording through the app layers](assets/design/live-layers.png)

*Figure 5. A live recording through the app layers.*

`RehearseScreen` reports slide changes to `CaptureEngine`, which owns one take. The native recorder rotates the segment file without stopping the microphone. `CaptureEngine` writes a checkpoint every second, so a crash leaves a recoverable take, and registers each closed segment in the upload outbox, which `IncrementalCaptureHost` drains on any screen. If live capture is unavailable or the phone is offline, `CaptureEngine` records with Expo Audio instead and `AnalysisHost` uploads the take at the end.

### Language and theme

One saved English/Korean setting controls the interface, accessibility labels and how AI results are shown. It is separate from the language spoken in the rehearsal. Translated cues, feedback and Q&A wording is cached on the phone, so switching languages is immediate, even offline. Evidence quotes, transcripts and recorded answers always stay in the spoken language. How the server translates is in [Section 8](#display-translation). The theme is dark by default, and the light/dark choice is saved the same way. [Language setting](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/design/language.ts) · [Translation cache](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/localization/translationCache.ts)

## 4. Backend Architecture

The server is one Django project (`backend/config`) with two apps. HTTP views and Celery tasks are thin: both call the same service modules, and only service modules call OpenRouter.

| Module | Contents |
| --- | --- |
| `config/` | Settings, URL root, the Celery app and the Beat schedule. |
| `rehearsals/*_views.py` | DRF views, one file per area (capture, feedback, Q&A, corrections, translation, slide profiles, presentation settings). They validate input, check ownership and return saved state; no provider calls. |
| `rehearsals/services/` | Domain logic: PDF reading, transcription and alignment, live capture, slide cues, Audience Q&A, transcript suggestions, translation, deletion and retention. |
| `rehearsals/feedback_v3/` | The grading pipeline: inputs, prompts, the rubric, delivery measurements, verification and scoring. |
| `rehearsals/tasks.py` | Celery entry points, each a few lines that call a service: `transcribe_capture_segment`, `assess_capture_part`, `process_attempt`, `run_feedback_v3`, `describe_deck`, `coach_attempt` (Q&A, answer review, suggestions), `translate_display`, plus `recover_work` and `purge_store_installations` for Beat. |
| `rehearsals/public_access.py`, `ownership.py` | Token middleware, the route registry and per-installation query scoping ([Proxy](#proxy-installation-scoped-data-access)). |
| `rehearsals/models.py` | The tables in [Section 5](#on-the-server). |
| `public_billing/` | The spending ledger and the daily audio limit, checked before every paid call. |

![Backend layers and call direction](assets/design/backend-flow.png)

*Figure 6. Backend layers and call direction.*

Every long-running service follows the job pattern in [Job recovery](#reliability-access-and-privacy), and records the worst-case cost before each provider call ([Usage limits](#usage-limits-and-cost-control)). [Tasks](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/tasks.py) · [Services](https://github.com/snuhcs-course/swpp-2026-project-team-07/tree/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services)

## 5. Data Model

Data lives in two places: the phone keeps everything needed to rehearse and replay, and the server keeps what analysis needs. The code names used below map to product terms as follows:

| Code name | Meaning |
| --- | --- |
| `Deck` | A presentation: the uploaded PDF and its slides |
| `Attempt` | One recording on the server: a take (a recording of the whole talk or of some slides), or a spoken Q&A answer |
| `Run` (phone) | Which take and audio interval play for each slide, so after a retake only the redone slides use the new audio |
| `PresentationContext` | Audience and target duration, kept apart from recordings so they can change without touching audio |
| `CaptureSession`, `CaptureSegment` | One live recording and its uploaded pieces |
| `FeedbackRun` | One grading of a take, or of a combination of kept takes |
| `FeedbackAnalysis`, `FeedbackJob` | Other AI jobs: Q&A questions, answer reviews and transcript suggestions |
| `DescriptionSet` | Slide profiles behind the cues |

### On the phone

Everything except files and the token is a JSON value in the SQLite key-value table described in [Section 3](#state-and-storage).

| Data | Where |
| --- | --- |
| Presentations: title, PDF, rendered pages, slide text, audience and timing targets | `pres:v1:<id>`; PDF and page images in app-private files |
| Take choices (`Run`), pending comparisons and recent totals | `deck:v1:<id>` |
| Recordings and their checkpoints | `attempt:<id>`; audio (full WAV and segments) in app-private files |
| Live upload outbox | `capture-outbox:v1:<id>` |
| Link from a local presentation to its server deck | `server-deck:<server>:<id>` |
| Audience Q&A, transcript corrections, cached results and translations | Per-feature keys, for example `qa:v1:<id>` |
| Pending deletions | `deck-deletion:v1:<id>`, so an interrupted deletion resumes |
| Settings: language, theme, diagnostics, upload consent | One key per setting, such as `settings.theme` |
| Installation token | Expo Secure Store, never in SQLite |

Deleting a presentation removes every key that contains its ID or the IDs of its recordings and server deck. [Local storage](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/services/storage.ts) · [Live upload state](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/recording/incrementalState.ts) · [Installation token](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/services/storeAccess.ts)

### On the server

PostgreSQL holds two Django apps: `rehearsals` and `public_billing` (cost tracking). [Django models](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/models.py)

Figures 7 and 8 show the core tables with their keys and main columns. UK marks a column that is part of a unique constraint; the full constraints are under "Rules the database enforces" below. Foreign keys to tables in the other figure (`context_id`, `description_set_id`) are left as columns. Support tables (cue parts, translation, provider receipts, cost) are only in the table that follows.

| Group | Tables | Notes and other columns |
| --- | --- | --- |
| Ownership | `Installation` | One row per installed app. Inactive for 30 days or consent withdrawn → purged with everything it owns. |
| Presentations | `Deck`, `Slide`, `PresentationContext` | `Deck` also keeps the `pdf` and `preparation_version`; the same PDF is prepared once per installation. `Slide` keeps the rendered `image`. |
| Recordings | `Attempt` | Also `duration_ms`, `slide_events`, `visits`, `metrics`. A new UUID per recording; retries keep it. |
| Live capture | `CaptureSession`, `CaptureSegment`, `CaptureAssessment` | The session `manifest` lists segments and slide events and is only appended to. An assessment is keyed by `input_hash`, so a revisited slide adds a result instead of overwriting one. |
| Feedback | `FeedbackRun` | Also `pipeline_version`, `rubric_version`, `model`. Changed inputs give a new `fingerprint` and a new run; a retry keeps finished parts. |
| Other AI jobs | `FeedbackAnalysis`, `FeedbackJob`, `QaAnswer`, `TranscriptCorrection` | One `FeedbackAnalysis` per recording and job kind (Q&A questions for a take selection, answer evaluation, transcript suggestions); each `FeedbackJob` is one generation of it. `QaAnswer` links an answer recording to its question and part (0 = question, 1 = follow-up). Corrections are an overlay; the original words stay on the `Attempt`. |
| Slide cues | `DescriptionSet`, `DescriptionJob`, `ProfilePart` | Reusable cue profiles per deck, each generation, and the 5-slide parts used for decks over 10 slides. |
| Translation | `DisplayTranslation`, `PreparedDisplayResource`, `PreparedDisplayField` | One immutable translation per source text and language, and the fields of a saved result that point to them. The source result is never modified. |
| Provider receipts | `ProviderRequest`, `FeedbackRequest`, `FeedbackReservation`, `FeedbackQuotaBucket` | Private records of each transcription and AI call and of rate-limit reservations. Never serialized to the app. |
| Cost (`public_billing`) | `ProviderCharge`, `DailyAudioUsage`, `LifetimeBudget` | Each reserved and confirmed charge; seconds of audio per installation per Korean day (the 120-minute limit). |

<p align="center"><img src="assets/design/er-decks.png" alt="Presentation tables" width="430"></p>

*Figure 7. Presentation tables: an installation's decks and what each deck holds.*

**Ownership.** Every model that belongs to a phone (all except `Installation`, the cost tables and the shared quota tables) declares an `installation_lookup` path, such as `capture__attempt__deck__installation_id`, which the query manager uses to restrict every query to the current installation ([Proxy](#proxy-installation-scoped-data-access)).

**Rules the database enforces**, so they hold under retries and concurrent workers:

| Rule | Constraint |
| --- | --- |
| A PDF is prepared once per installation | Unique (`installation`, `content_hash`, `preparation_version`) |
| One row per slide position | Unique (`deck`, `slide_index`) |
| A re-sent segment cannot create a duplicate | Unique (`capture`, `sequence`) |
| One live result per slide and input | Unique (`capture`, `slide_index`, `input_hash`) |
| One transcription request per processing generation | Unique (`attempt`, `generation`) |
| One audio-usage row per installation and day | Unique (`installation_id`, `day`) |
| Target duration between 1 and 30 minutes | CHECK `required_duration_seconds` 60–1800 |
| An answer is to the question or its follow-up | CHECK `part` in (0, 1) |

Recordings, decks and settings use `on_delete=PROTECT`, so nothing disappears through an accidental cascade. The deletion code removes dependent rows explicitly, in order, and then the files.

<p align="center"><img src="assets/design/er-jobs.png" alt="Recording and job tables" width="680"></p>

*Figure 8. Recording tables: a recording and the jobs it creates.*

## 6. Backend API

### Conventions

- **Base path.** All routes start with `/api/`, served by Caddy under `/store/api/`. Only routes registered with `public_path` exist.
- **Authentication.** Every request except enrollment and `health/` carries `Authorization: Bearer <token>`. A missing or expired token returns `401 installation_required`. An ID that belongs to another installation returns `404`, the same as an ID that does not exist.
- **Identifiers and time.** Deck, recording and settings IDs are UUIDs, and the app chooses a recording's UUID itself, so a retried upload cannot create a second recording. Slide indexes start at 0, and audio times are integer milliseconds from the start of the recording.
- **Long work.** A request that starts work returns at once with the saved job state (`202` while it is running). The app polls the same resource with `GET`.
- **Safe retries.** Resending identical data is accepted and changes nothing. Data that conflicts with what was already saved, or an update based on an old settings revision, returns `409`.
- **Errors.** Every error body is `{"error": {"code": "..."}}`, usually with a `message`. The app maps codes to English or Korean text.
- **Limits.** 12 enrollments per hour per network, 240 writes per hour per installation, and, at nginx, 60 writes per minute per IP address.
- **Media.** PDFs, slide images and recordings are fetched with `GET /media/...` and the same token. Django checks ownership, and nginx sends the file.

[Route definitions](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/urls.py)

### Routes

Routes are grouped in the order a rehearsal uses them.

| Area | Route | Behavior |
| --- | --- | --- |
| Access | `POST installations/` | Enroll an installation and return its token once. |
| | `DELETE installations/current/` | Withdraw upload consent: expire the token and delete all of the installation's server data and media. `204`. |
| | `GET health/`, `GET ready/` | Liveness, and readiness of the database and broker. |
| Presentations | `POST decks/`, `GET decks/{id}/` | Upload a PDF; read its slide images and extracted text. |
| | `DELETE decks/{id}/` | Delete a presentation with all its recordings and results. If a file cannot be removed, the rows are kept and a retry finishes the job. `204`. |
| | `POST presentation-contexts/`, `GET/PATCH presentation-contexts/{id}/` | Save or read the audience and target duration. `PATCH` must send the revision it was based on. |
| | `GET decks/{id}/profiles/`, `POST decks/{id}/profiles/generate/` | Read slide cues, or start generating them when rehearsal opens. |
| | `GET/PATCH decks/{id}/descriptions/`, `POST …/descriptions/generate/` | The slide profiles that cues and Audience Q&A are built on. |
| Live recording | `GET incremental/capabilities/` | Check whether live capture is available, and its limits. |
| | `GET/POST attempts/{id}/capture/` | Submit the append-only manifest of segments and slide events, or poll per-slide progress and results. |
| | `POST attempts/{id}/segments/{sequence}/` | Upload one declared segment (multipart `file`). |
| | `POST attempts/{id}/segments/{sequence}/retry/` | Retry a failed transcription after a cooldown. An uncertain earlier outcome must be acknowledged, because the retry may be charged again. |
| | `POST attempts/{id}/capture/audio/` | Upload the full recording at the end. The server checks it against the segments; on a mismatch it can be re-sent without losing finished transcripts. |
| Fallback recording | `POST attempts/`, `POST attempts/{id}/process/` | Upload a whole recording (or a Q&A answer), then request transcription. |
| | `GET attempts/{id}/`, `GET decks/{id}/attempts/` | Read one recording, or list a presentation's recordings. |
| | `DELETE attempts/{id}/` | Delete one recording with its audio, segments and results. Used for each recording of a presentation being deleted. `204`. |
| Feedback | `GET/POST attempts/{id}/feedback-run/` | Read saved Feedback v3 results, or start or retry the run. |
| | `POST attempts/{id}/selected-feedback-run/`, `GET …/selected-feedback-run/{run_id}/` | Grade a combination of kept takes. `scope` lists the source recordings and slides; the response says whether the result is outdated. |
| | `GET/PATCH attempts/{id}/corrections/`, `GET/POST attempts/{id}/correction-suggestions/` | Save confirmed transcript corrections, or ask for suggested ones. |
| Audience Q&A | `GET/POST attempts/{id}/audience-qa/` | With a rehearsal's ID: generate or read questions for the kept takes and the audience. |
| | `GET/POST attempts/{id}/qa-answer/` | With the answer's own recording ID: link it to its question or follow-up and start evaluation, or read the result. |
| Translation | `POST localization/`, `GET localization/{id}/` | Translate chosen generated fields of a saved result, then poll. Text that does not match the saved result returns `409`. |
| | `POST localization/prepared/`, `GET localization/prepared/{kind}/{resource_id}/` | Prepare English and Korean wording for a saved result ahead of time, then read it. |

### Example

`GET attempts/{id}/capture/` during a live recording (shortened). Slide 0 is graded; slide 1's audio is still being transcribed, so it shows its earlier result as provisional.

```json
{
  "attempt_id": "5b1c…", "revision": 7, "stopped": false, "finalized": false,
  "segments": [
    {"sequence": 0, "slide_index": 0, "start_ms": 0,     "end_ms": 41210, "status": "completed"},
    {"sequence": 1, "slide_index": 1, "start_ms": 41210, "end_ms": 63480, "status": "transcribing"}
  ],
  "feedback": {
    "slides": {
      "0": {"status": "scored", "score": 78, "level": "competent", "criteria": ["…"]},
      "1": {"status": "pending", "score": null, "level": null, "provisional": true}
    },
    "whole": {"status": "pending", "score": null}
  }
}
```

### Usage limits and cost control

- **Daily audio limit.** Each installation can send up to 2 hours of audio per Korean day for transcription (`OUTLOUD_DAILY_AUDIO_MINUTES`). The check runs before the provider call, so a refused request costs nothing. The job fails with `daily_audio_limit`, and the app keeps the recording and says to try again tomorrow.
- **Spending ledger.** Before every OpenRouter call, including retries, translations and segments, the worker records the worst-case cost in the `public_billing` ledger; the verified receipt then releases the unused amount. Because the charge is recorded before the call, limits hold even with retries and concurrent workers.

[Budget ledger](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/public_billing/budget.py)

## 7. Core Workflows

The workflows follow the order in which a user meets them. Screen names match the screen flow in [Section 3](#navigation-and-screens).

### First run and upload consent

After a short tutorial, Home asks for permission to upload, in a dialog that cannot be dismissed; the only other option is to read the privacy policy. The dialog explains what is uploaded, which providers process it and that data of an installation inactive for 30 days is deleted. Allowing uploads is also the consent for transcription and AI analysis, and the same dialog offers the optional diagnostics checkbox. No presentation opens until uploads are allowed.

Users can withdraw this permission from Home at any time (long-press the OutLoud wordmark). The server deletes the installation's data and expires its token at once; the app forgets the token, turns diagnostics off and shows the consent dialog again. If the server does not confirm the deletion, the app says so and keeps consent so the user can retry. Recordings on the phone are kept. [Tutorial](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/HomeTutorial.tsx) · [Upload permission](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/storePrivacyDialog.tsx)

### Import and setup

Users add a PDF (up to 50 MiB and 100 pages) by swiping up on Home. The phone renders the slide images, and the PDF is sent once so the server can read each slide's text; offline, the text is fetched later.

Setup asks for the audience (students, teachers, colleagues, clients, the general public, or not sure) and the target duration. Edits are saved on the phone first and then synced; if the server copy changed in the meantime, the user chooses which version to keep. Saving opens rehearsal, which requests the slide cues. Cues are not generated at import, so import stays fast and no money is spent on presentations that are never rehearsed. [PDF import](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/presentations/importer.ts) · [Setup](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/PresentationSetup.tsx)

### Rehearsal with live feedback

On Rehearse, the user taps record and presents. Every finished slide is uploaded and graded while the user keeps talking, and the review button stays off until the recording ends. Each take records timestamped slide changes and can run for up to 30 minutes. Leaving during a recording asks whether to save it, discard it (confirmed a second time) or keep recording. If microphone access is denied, recording does not start and a dialog offers Open settings or Back to presentation; Audience Q&A answers do the same. [Capture engine](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/rehearsal/CaptureEngine.tsx)

How the audio moves from the phone to feedback is in [Data flow](#data-flow) and, inside the app, in [Section 3](#example-a-live-recording-through-the-layers).

When the recording is saved, a first take opens Overall Review, where slides still being graded fill in as they finish. A retake opens Compare takes instead.

**Whole-recording fallback.** If the phone is offline or live capture is unavailable, the take records the whole talk as one AAC file, which is uploaded and transcribed after the recording ends. A processing screen opens, where the recording can already be played; Overall Review follows when results are ready, or after three minutes with whatever has arrived. [Processing screen](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/WaitScreen.tsx) · [Recording limits](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/recording/limits.ts)

**Recovery.** Saved audio stays playable whatever fails. A live take keeps recording through a lost connection, and missing uploads resume when the app is active and online. Moving the app to the background stops the take and keeps it. On startup, unfinished recordings are marked as interrupted, and when enough audio was saved, the app rebuilds an interrupted segment from the full WAV and the saved boundaries. A request that may already have been charged is retried only after the user confirms ([Section 8](#transcription-and-alignment)). [Upload recovery](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/recording/IncrementalCaptureHost.tsx) · [Segment recovery](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/recording/captureRecovery.ts)

### Review and playback

Overall Review shows timing, the scores and feedback status. From there, the whole-talk feedback and each slide's feedback give the advice and play the audio each point cites; a slide with no audio is marked as not recorded. Listen back plays one recording in speaking order, or the kept takes in slide order, with the transcript shown line by line or in full. Swiping or tapping the transcript moves the audio to that point. [Overall Review](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/OverviewScreen.tsx) · [Playback order](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/domain/listenTimeline.ts) · [Listen back](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/ListenBackKaraokeScreen.tsx)

### Redo slides

Tapping record on a slide that already has audio redoes that slide; pressing and holding redoes the whole talk. Compare takes plays the old and new take with their time, filler count, key points covered and pace, and the user keeps one of them for those slides before returning to Rehearse. No recording is deleted. When kept takes come from different recordings, the app requests one combined score ([Kept takes](#feedback-and-scoring)). [Compare takes](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/CompareScreen.tsx) · [Selected-take feedback](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/feedback/useSelectedFeedback.ts)

### Audience Q&A

Swiping up from Overall Review opens Audience Q&A. Questions are generated from the audience setting and the kept takes once more than half the slides are recorded with speech; before that, the page states the rule and how many slides are recorded so far. The user records an answer to a question or its follow-up, replays it, and reads the evaluation when it is ready. The answer stays on the phone even if analysis fails. [Q&A screen](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/QAScreen.tsx) · [Answer client](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/qa/client.ts)

### Delete a presentation

On Home, pulling a presentation down and holding asks to delete it, naming the presentation and the rehearsals it removes. Confirming deletes the server copy first (each recording, then the presentation) and then everything on the phone: audio, transcripts, feedback, the PDF and slide images. If any step fails, a saved pending record survives restarts and the presentation offers a retry, so the app never reports data as deleted while a copy remains. [Deletion](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/presentations/deletion.ts)

### Diagnostics and problem reports

Diagnostics are off until the user turns them on, in the consent dialog or later from Home. When on, Firebase Crashlytics records crashes and ANRs, and Firebase Analytics records which features are opened, task start and finish, and API timings by route template only, with no IDs, text or audio. Turning diagnostics off stops collection, deletes unsent reports and resets the analytics ID. Independently of this setting, the server logs one timing line per API request (route template, method, status and milliseconds). [Telemetry](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/services/telemetry.ts)

A report button on every screen opens an in-app problem form that adds the screen, device, Android version, app version and time and posts to our Google Form. It is disabled while recording. [Problem report](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/services/bugReport.ts)

## 8. AI and Analysis

All AI work runs in Celery workers, never in the request path, and goes through OpenRouter: ElevenLabs Scribe v2 for speech, and a language model for every text task (one setting for feedback grading, one for the rest; both `openai/gpt-6-luna` by default). Four rules hold for every task:

- **Inputs are data, not instructions.** Slide text, transcripts and settings are passed as JSON marked untrusted, and only the fields a task needs are sent.
- **Outputs are validated before they are saved.** Every response is parsed against a strict schema with length limits. A response that does not match is rejected, and the job retries or fails with a visible state.
- **Citations must resolve.** Anything the model points to (a transcript sentence, a slide fact, a word range) must exist in the input, or it is dropped.
- **Numbers come from code.** The model picks rubric levels; points, the overall score and all delivery measurements are computed by the backend.

| Task | What is sent | Output and check | If it fails |
| --- | --- | --- | --- |
| Transcription | Audio; for whole recordings also up to 100 keywords from the visited slides | Word timestamps, aligned to slide visits | The recording is kept and can be retried |
| Feedback | Text only: settings, slide text and summaries, transcript sentences with IDs, measurements | Rubric levels, reasons and suggestions; unknown sentence IDs dropped; points computed in code | Each slide and the whole-talk result retry separately |
| Transcript suggestions | One take's words with indexes, plus slide text as context | At most 30 suggestions; each must match the original words at its index range exactly | Transcript stays as recorded |
| Audience questions | Saved audience, kept-take transcript excerpts, slide profiles | 1–3 questions with follow-ups; each must reference a selected slide, no duplicates | The question set can be generated again |
| Answer review | The question and the answer's own transcript | Verdict (answered or partly) plus what the answer did, its support and one thing to add; no score | The recorded answer is kept |
| Slide cues | Slide images and extracted text | Each cue must cite a fact from its slide that is not marked uncertain | Rehearsal works without cues; retry from the cue panel |
| Display translation | Generated wording only | Same numbers and placeholders, target language confirmed, per field | Original-language text is shown |

### Transcription and alignment

Both recording paths use Scribe v2, and skip the provider call when speech detection finds no speech in the audio. Live recording transcribes each segment separately and shifts its word timestamps by the segment's start offset, so the slide transcript is ready seconds after the segment ends. A whole recording (the fallback path) is sent once, with keywords from the visited slides as vocabulary hints. Each provider response is saved as a receipt, so a retry reuses a valid saved response instead of paying again. If a request ends without a confirmed outcome (a timeout or a dropped connection after sending), it may already have been charged, so for both recordings and Q&A answers the app asks the user to confirm before it is sent again. Words are assigned to slide visits by their start time; a word that starts exactly at a slide change belongs to the new slide. [Transcription](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/transcription.py) · [Live segments](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/incremental.py) · [Alignment](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/alignment.py)

Speech recognition can misspell names and technical terms. While listening to a take, a user can ask for correction suggestions for one take. The model may only propose replacements for misrecognized words (technical terms, proper nouns, acronyms, mixed-language words), never grammar or phrasing, and each suggestion is checked against the exact original words at its index range. Nothing changes until the user accepts a suggestion; an accepted correction marks the take's feedback as outdated. [Suggestion rules](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/transcript_suggestions.py)

### Feedback and scoring

Feedback is graded against Rubric V2. Each criterion has four levels (Beginning, Emerging, Competent, Advanced) worth 0, 1/3, 2/3 and all of its points.

| Graded unit | Criteria (points) |
| --- | --- |
| Content slide | Essential coverage (40), Explanation depth (35), Clarity and relevance (25) |
| Opening slide (title-style first slide) | Hook and purpose (40), Orientation (35), Clarity (25) |
| Closing slide (title-style last slide) | Summary (40), Takeaway (35), Clear ending (25) |
| Whole talk | Structure, Coherence, Audience suitability, Delivery (25 each) |

**Overall score = 0.7 × mean of the graded slide scores + 0.3 × whole-talk score**, computed with exact fractions and rounded half up once. A slide is graded only if the user visited it and said at least 5 words there. The overall score needs the whole-talk score and more than half of the gradable slides graded, and the slide mean covers only the graded slides, so a skipped or nearly silent slide is left out instead of lowering the score. An opening or closing slide that is skipped or nearly silent does not count as gradable. While any slide is still being graded, the overall score waits and the app shows "Scoring…". [Rubric V2](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/feedback_v3/rubric.py)

| Step | What happens |
| --- | --- |
| Prepare | The backend splits the transcript into timestamped sentences with IDs, computes delivery measurements and decides which slides can be graded. |
| Assess | One model call per graded slide and one for the whole talk, each with the rubric as JSON. The model returns a level, a reason and suggestions per criterion, citing sentence IDs; the whole-talk call can also cite measurement IDs. A blank audience is sent as "General audience (not specified by the speaker)". |
| Verify and score | Known sentence IDs become quotes with playback times; unknown IDs are dropped. Levels become points, and text is trimmed to the per-language length the screen can show. |

The model writes in the speaker's language and is told not to reward or penalize the language, accent or speech style itself. Delivery measurements are computed in code: speaking pace excludes pauses of one second or more and is compared with a comfortable band (110–180 words per minute in English, 230–360 estimated syllables per minute in Korean); filler words and repeated words are counted; pauses of two seconds or more are counted as long pauses; time used is compared with the target duration. [Measurements](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/feedback_v3/measurements.py) · [Prompts](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/feedback_v3/prompts.py) · [Pipeline](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/feedback_v3/pipeline.py)

Each slide result and the whole-talk result are saved separately, keyed by a hash of their exact input. A retry keeps the finished parts, and an unchanged slide reuses its saved result instead of calling the model again. During a live recording, a slide the user returns to shows its earlier feedback as provisional until the new audio is graded. A transcript correction or a settings change marks the saved feedback as outdated.

**Kept takes.** When a user redoes slides, the combined score is computed over the kept takes. The backend joins the kept speech in slide order, exactly as Listen back plays it, and runs the same pipeline over it. Measurements follow the combined playback, while each quote keeps its original recording and timestamp, so tapping it plays the right take. [Kept-take scope](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/feedback_v3/selected.py)

### Audience Q&A

Questions are generated from the kept takes, so they respond to what the user actually said. The server checks the same rule as the app: more than half the slides spoken on with at least 5 words each, where an unspoken opening or closing slide does not count. The job also needs a saved audience (who the talk is for), and the model is told to ask about one idea per question, ask about a chart or picture only when the speaker talked about it, and quote only what the speech says. Each question comes with a follow-up and a panelist role. Each recorded answer (to the question or to its follow-up) is its own recording, transcribed and reviewed on its own. [Audience Q&A](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/audience_qa.py) · [Question and answer schemas](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/qa.py)

### Slide cues

Cues are generated when rehearsal first opens, not at import, so a user who only wants to record never waits for them. A background job builds a profile per slide (summary, key ideas, visual facts) and then speaking cues, cached by deck content and settings. Decks with more than 10 slides are processed in parts of 5 slides, each with its own receipt, so an interrupted deck resumes where it stopped. Every cue must cite a fact from its slide; a cue that cites nothing, cites an uncertain fact or only repeats the fact is dropped, and the slide's other cues are kept. [Slide profile parts](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/profile_parts.py) · [Cue checks](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/slide_profile_schema.py)

### Display translation

Feedback, cues and questions are generated in the speaker's language. When the app language is different, the server translates only the generated wording of that saved result; quotes, transcripts and slide text are never sent. Each translated field must keep the same numbers and placeholders and be in the requested language. A rejected field is requested again up to three times (after 15 s, 1 min and 4 min); if it still fails, the original text is shown. The original result is never changed, and claim tokens make a late worker delivery harmless. [Translation fields](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/localization.py) · [Translator checks](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/services/display_translator.py)

## 9. Design Patterns

The final release uses three patterns from the GoF catalog. Each one keeps a specific kind of change in one place.

| Pattern | Where | Change it absorbs |
| --- | --- | --- |
| Observer | Language setting and other app-wide stores (mobile) | New screens, and anything that must react when a shared setting changes |
| Adapter | `outloud-recorder` native module (mobile) | Changes to segment rotation and crash recovery in the native recorder |
| Proxy | `InstallationManager` on every user-data model (backend) | New models and queries, which stay limited to one installation |

### Observer: one language setting, every screen

**Problem.** Switching between English and Korean must update every mounted screen, the native accessibility labels and the translated AI results at once, without the toggle knowing which screens exist. Withdrawing upload consent has the same need: it must lock Home and stop uploads wherever they run.

**Solution.** `mobile/src/design/language.ts` is the subject: it holds the selected language, saves it to SQLite and keeps a set of listeners. `useAppLanguage` and `useUiText` (used in 33 files) are the observers; they subscribe through React's `useSyncExternalStore`, so each component re-renders on change. `LanguageToggle` calls `setAppLanguage`. The same structure backs the stores built on `subscribeStored` in `services/storage.ts`, including upload consent (`subscribePrivacy`), presentations, recordings and translations.

<p align="center"><img src="assets/design/observer-class.png" alt="Observer roles" width="280"></p>

*Figure 9. Observer roles for the language setting.*

```ts
const listeners = new Set<() => void>();
function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}
export function useAppLanguage(): AppLanguage {
  return useSyncExternalStore(subscribe, getAppLanguage, getAppLanguage);
}
export function setAppLanguage(language: AppLanguage): boolean {
  let saved = true;
  try { writeStored(preferenceKey, language); } catch { saved = false; }
  if (selected !== language) {
    selected = language;
    listeners.forEach(listener => listener());
  }
  return saved;
}
```

**Alternatives.** A React Context provider at the root would not reach code that reads these stores outside components, such as upload workers and recovery. Passing the language down as props would have touched every screen.

**Result.** A new screen gets language switching by calling `useUiText`, and the toggle never changes. [Language subject](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/design/language.ts#L10-L52) · [Toggle](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/design/LanguageToggle.tsx#L78)

### Adapter: the native live recorder

**Problem.** Live feedback needs one microphone stream that is never restarted, cut into upload segments at slide changes, and recoverable after a crash. Android's `AudioRecord` offers only raw PCM buffers. The rehearsal screens should not change when segment rotation or recovery changes.

**Solution.** The local Expo module `mobile/modules/outloud-recorder` adapts `AudioRecord` to an interface shaped around a rehearsal. The target is `continuousRecorder` in `index.ts`; every call returns a `CaptureManifest` listing the full WAV, the slide events and the segments. The Kotlin `OutloudRecorderModule` is the adapter: it runs the `AudioRecord` read loop (PCM16 mono, 16 kHz) and uses the `PcmCaptureFiles` helper to write the WAV and segment files. `CaptureEngine` and `captureRecovery` are the clients and see only the target.

<p align="center"><img src="assets/design/adapter-class.png" alt="Adapter roles" width="340"></p>

*Figure 10. Adapter roles for the native recorder.*

```ts
// NativeRecorder declares the five native calls; available() is added here in JS.
const native = requireOptionalNativeModule<NativeRecorder>('OutloudRecorder');
export const continuousRecorder = {
  available: () => native !== null,
  start: (initialSlide: number) => recorder().start(initialSlide),
  transition: (slide: number) => recorder().transition(slide),
  // status, stop and recover delegate the same way
};
```

**Alternatives.** Restarting `expo-audio` for each segment would drop audio between slides. Passing raw buffers to JavaScript would move timing-critical work across the bridge. The whole-recording fallback still uses `expo-audio`, because it needs only one file.

**Result.** Segment rotation and recovery live in native code, so changing them does not touch the rehearsal UI. `PcmCaptureFiles` is tested on its own by `PcmCaptureFilesTest`, without a device. When the native module is unavailable, `available()` is false and the app uses the whole-recording path instead of failing. [Target interface](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/modules/outloud-recorder/index.ts#L22-L42) · [Kotlin adapter](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/modules/outloud-recorder/android/src/main/java/expo/modules/outloudrecorder/OutloudRecorderModule.kt#L15-L55) · [Recorder notes](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/modules/outloud-recorder/README.md)

### Proxy: installation-scoped data access

**Problem.** The server shares one database across all installations, and every view, service and worker must see only the calling installation's data. A filter written by hand in each query would eventually be missed as models are added, and one missed filter would expose another user's recordings.

**Solution.** A protection proxy built as a Django custom manager. It counts as a proxy because callers keep the same interface (`Model.objects`) and receive the same QuerySet type, while the manager decides which rows they may reach; Django's manager is already the indirection point, so no separate wrapper class is needed. All 21 models that hold user data in `rehearsals/models.py` inherit `InstallationOwned`, whose `objects` is an `InstallationManager`. Callers keep the normal manager and QuerySet interface (`Deck.objects`, `Attempt.objects`), but every query passes through the proxy. The manager admits only rows whose `installation_lookup` path (for example `deck__installation_id`) matches the current installation. The installation comes from a context variable: `InstallationMiddleware` sets it from the bearer token on each request, and `run_owned` sets it for each Celery task. `run_owned` also skips jobs whose installation is no longer active.

<p align="center"><img src="assets/design/proxy-class.png" alt="Proxy roles" width="320"></p>

*Figure 11. Proxy roles for installation-scoped data access.*

```python
class InstallationManager(models.Manager):
    def get_queryset(self):
        rows = super().get_queryset()
        installation_id = current_installation_id()
        if installation_id is None:
            return rows  # installation access off (local development and tests)
        owner = models.Q(**{self.model.installation_lookup: installation_id})
        return rows.filter(pk__in=self.model._base_manager.filter(owner).values("pk"))

class InstallationOwned(models.Model):
    objects = InstallationManager()

class Slide(InstallationOwned):
    installation_lookup = "deck__installation_id"
```

The snippet is shortened. The source also has a direct path for models that store `installation_id` themselves, and accepts alternate lookup paths.

**Alternatives.** Passing the installation through every function would have changed hundreds of call sites. A database per installation would not fit the shared spending ledger and the single worker queue. PostgreSQL row-level security would hide the rule from Django tests.

**Result.** Isolation is enforced once, in the data layer. A new model is protected by inheriting `InstallationOwned` and naming its lookup path. A request for another installation's IDs returns `404`, as if the rows did not exist. [Manager](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/ownership.py#L28-L49) · [Middleware](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/public_access.py#L155-L172) · [Worker scope](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/backend/rehearsals/ownership.py#L59-L68)

## 10. Limitations and Future Work

The final release covers the full rehearsal loop: upload, live per-slide feedback, redoing single slides, and Audience Q&A. The limits below are known, deliberate or measured, and each has a planned next step. They come from the UAT cycles, the in-class alpha test, the beta and our own testing; the evidence is in the Testing Documentation.

| Area | Final release | Next step |
| --- | --- | --- |
| Score calibration | Scores order strong, mid and weak talks correctly (11 of 12 slides, 1 tie) and repeat within a median of 4 points, but match human raters only partly (r = 0.55, 2 raters). 2 of the 5 written beta responses found the scoring strict. | Calibrate the rubric against more human raters and show the rubric before practice. |
| Server capacity | The VM runs one Celery worker that processes one job at a time, which is enough for the current users. Live grading hides most of the wait, because slides are graded during the talk. | Add workers or raise `FEEDBACK_V3_MAX_PARALLEL` on a larger VM; the job design already supports parallel grading. |
| Recording | Recording runs only while the app is in the foreground. Locking the screen or leaving the app stops the take and keeps what was recorded for recovery. | Keep recording with the screen locked through an Android foreground service, or say before recording that it will stop. |
| Setup | Setup can be saved without choosing an audience. Feedback then uses general-audience guidance, but Audience Q&A asks for an audience first. | Save "General audience" when none is chosen. |
| Compare takes | Plays either take and compares time, fillers, key points covered and pace. | Compare the two takes' transcripts and feedback side by side. |
| Text size | Text follows the system font size up to 1.1×, so fixed screen layouts never clip. | Layouts that reflow for larger text. |
| Diagnostics | Crash and usage reports are opt-in and off by default, so the reports cover only users who turn diagnostics on. Task events carry their outcome, but it is not registered as a reportable Analytics field. | Explain the benefit when asking, and record the task result as a reportable field. |

[Recording stops in the background](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/features/rehearsal/CaptureEngine.tsx#L110-L116) · [Text scaling](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/design/frame.tsx#L146) · [Compare takes](https://github.com/snuhcs-course/swpp-2026-project-team-07/blob/fbca09939a3540ae2d01f7bfe53a25f916f7fafa/mobile/src/screens/CompareScreen.tsx)
