# OutLoud · Team 07

> **Personal mirror** of [snuhcs-course/swpp-2026-project-team-07](https://github.com/snuhcs-course/swpp-2026-project-team-07), the official repository of SNU SWPP 2026 Team 07. Issues and pull requests live there.
>
> **My role (최재원 / JJ):** mobile app UI/UX: the gesture-first redesign and UI overhaul, the rehearsal and review screens, the eight-page bilingual tutorial, the app icon, and local PDF import with the practice viewer.

OutLoud is an Android app for rehearsing presentations. Import your PDF slides, rehearse out loud, and get feedback and a score for every slide. Redo just the slide that needs work and keep the better take, then practice the questions your audience is likely to ask.

**Final release:** Build 155 (version 0.1.0), commit [`fbca099`](https://github.com/snuhcs-course/swpp-2026-project-team-07/commit/fbca09939a3540ae2d01f7bfe53a25f916f7fafa) · [Download the APK](https://github.com/snuhcs-course/swpp-2026-project-team-07/releases/tag/outloud-final-v155-20261213) · [ONE Store](https://m.onestore.co.kr/v2/ko-kr/app/0001013865) · Android 7.0 (API 24) or later

Team 07 (치르치르): 박서연 · 최재원 · 현주영 · 전인준

## Features

- **Rehearse with your slides.** The app renders the PDF and records one continuous audio stream while you move between slides. Slide cues show what each slide must cover.
- **Per-slide feedback while you rehearse.** Each slide's audio is uploaded and graded as soon as you leave it; the whole-talk feedback and overall score follow when you finish. Every point quotes what you said, and you can play the moment it refers to.
- **Redo one slide.** Record a slide again, compare the old and new takes, and keep the better one. The overall score is computed over the takes you keep.
- **Audience Q&A.** Practice spoken answers to questions generated for the audience you chose.
- **Listen back** with a slide-aligned transcript, filler-word highlights and pace per slide.
- English and Korean interface and feedback; dark and light themes.

## Architecture

| Part | Stack | Role |
| --- | --- | --- |
| App (`mobile/`) | Expo SDK 57, React Native 0.86, TypeScript, SQLite | PDF rendering, continuous recording, local takes and playback, polling jobs |
| Server (`backend/`) | Django REST, Celery, PostgreSQL 16, Redis, on Azure | Uploads, durable jobs, transcription (Scribe v2), per-slide and whole-talk grading, Q&A, translation (one LLM through OpenRouter) |
| Deployment (`deploy/`, `compose*.yaml`) | Docker Compose, nginx, Caddy | Production server and backups |

Details are in the [Design Documentation](docs/design/design-documentation.md).

## Documentation

| Document | Repo | Wiki |
| --- | --- | --- |
| Requirements & Specifications | [md](docs/requirements/requirements-and-specifications.md) | [wiki](https://github.com/snuhcs-course/swpp-2026-project-team-07/wiki/Requirements-&-Specifications) |
| Design Documentation | [md](docs/design/design-documentation.md) | [wiki](https://github.com/snuhcs-course/swpp-2026-project-team-07/wiki/Design-Documentation) |
| Testing Documentation | [md](docs/testing/testing.md) | [wiki](https://github.com/snuhcs-course/swpp-2026-project-team-07/wiki/Testing-Documentation) |
| Release Readiness Report | [md](docs/release-readiness/release-readiness.md) | [wiki](https://github.com/snuhcs-course/swpp-2026-project-team-07/wiki/Release-Readiness-Report) |

AI collaboration reports, prompt logs, meeting notes and earlier versions are on the [wiki](https://github.com/snuhcs-course/swpp-2026-project-team-07/wiki). Submitted PDFs are in [`outputs/final/`](outputs/final/).

## Run it locally

### 1. Prerequisites and clone

- Node.js 24 LTS recommended (minimum 22.13), npm and Git.
- Android Studio, **JDK 17**, Android SDK Platform 36, and an emulator or USB-debug-enabled Android phone.
- Docker Desktop or another Docker Compose-compatible runtime for the backend.
- Set both shell `JAVA_HOME` and Android Studio's project Gradle JDK to **JDK 17**.

```sh
git clone https://github.com/snuhcs-course/swpp-2026-project-team-07.git
cd swpp-2026-project-team-07
```

### 2. Start the backend

From the repository root, copy the example only on first setup; preserve any existing `.env`:

```sh
cp -n backend/.env.example backend/.env
docker compose up --build
```

- Compose starts PostgreSQL, Redis, Django on port 8000, a Celery worker and one recovery scheduler; the API applies migrations.
- Database and media volumes persist. Services bind to loopback for local development.
- `http://127.0.0.1:8000/api/health/` checks API liveness; `/api/ready/` checks database/broker connectivity.
- Check the worker with `docker compose exec worker celery -A config inspect ping`.

### 3. Start Android

In a second terminal, from the repository root:

```sh
cd mobile
npm ci
cp -n .env.example .env
npm run android
```

- Start the emulator first. The command builds and installs an Android development client and starts Metro; keep Metro running.
- Use the development client, **not Expo Go**: native PDF rendering and SQLite require a native build. No EAS account or cloud build is required.
- Expect the first build to download Gradle and Android dependencies.

### 4. Connect the app

- **Emulator:** set `EXPO_PUBLIC_API_URL=http://10.0.2.2:8000/api` in `mobile/.env`.
- **USB phone:** run `adb reverse tcp:8000 tcp:8000` and use `EXPO_PUBLIC_API_URL=http://127.0.0.1:8000/api`. For a development client using Metro over USB, also run `adb reverse tcp:8081 tcp:8081`; debug builds can use Metro over the Mac's LAN address as well.
- The Android release build permits local HTTP only for the USB-forwarded loopback address or Android emulator host. The backend must be running for uploads and transcription; offline recording and playback stay local.
- Restart Metro after changing `.env`, then import a PDF.
- [Detailed setup](docs/local-development.md) covers Android Studio, troubleshooting and local Python development.

## Tests

CI ([`.github/workflows/checks.yml`](.github/workflows/checks.yml)) runs on every push and pull request. On the final build: 943 mobile and 870 backend tests pass, lint reports 0 errors, and all four coverage targets are met (mobile logic 91.7%, mobile UI 86.0%, backend logic 94.0%, backend API 91.4% lines).

From `mobile/`:

```sh
npm ci
npm run typecheck
npm run lint
npm run test:coverage
```

With Compose running, from the repository root:

```sh
docker compose exec api python manage.py check
docker compose exec api python manage.py test --noinput
```

The full coverage commands and targets are in [Testing Documentation §3](docs/testing/testing.md).

## Configuration

Keep provider keys in the ignored `backend/.env` (see `backend/.env.example`); never put secrets in `EXPO_PUBLIC_*` variables. Transcription uses Scribe v2, either directly (`ELEVENLABS_API_KEY`) or through OpenRouter (`TRANSCRIPTION_PROVIDER=openrouter`). Feedback, cues, Q&A and translation use `OPENROUTER_API_KEY` with `FEEDBACK_ENABLED=true`. Without keys the app still imports, records and plays back locally.
