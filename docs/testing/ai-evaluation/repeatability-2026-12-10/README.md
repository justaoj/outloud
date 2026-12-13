# Scoring repeatability with the current feedback engine — 10 December 2026

Nine saved talks were each scored three times by the current feedback engine. The recorded value is the app's overall score (0–100).

## Result

| Talk | Run 1 / 2 / 3 | Range |
|---|---|---:|
| A second library return point | 76 / 71 / 76 | 5 |
| A refill station at the gym | 55 / 55 / 52 | 3 |
| Why a photo appears twice | 72 / 69 / 75 | 6 |
| A later campus shuttle | 71 / 64 / 74 | 10 |
| Watering the courtyard garden | 55 / 51 / 56 | 5 |
| Dataset Exchange Working Group update | 55 / 59 / 58 | 4 |
| Media element accuracy and synchronization with the DOM | 56 / 56 / 56 | 0 |
| Live and post production for sports broadcasting | 53 / 50 / 54 | 4 |
| Reviewing production OpenEXR files on the web for ML | 68 / 66 / 68 | 2 |

- Numeric overall score returned: 27/27 runs. No score was withheld and no model call failed.
- Median within-talk range: 4 points. Largest range: 10 points (campus shuttle).
- Mean absolute change between two runs of the same talk: 2.9 points (27 pairs).

For comparison, the 12 November measurement of the same nine talks used the earlier single-call engine with its then-current rubric. It returned 26/27 grades, with a median range of 4 points and a largest range of 8 points (testing document §7.2). Absolute scores are not comparable between the two engines because the rubric and scoring arithmetic changed.

## Method

- **Engine:** `backend/rehearsals/feedback_v3`, pipeline `feedback-v3.1`, at commit `54dd0d7`. The `feedback_v3` directory is identical at `release/one-store-build-100` (`19e2ce3`) and `iteration-5-demo` (`458fffd`).
- **Model:** `gpt-6-luna`, reasoning effort `low`, default temperature, called through the OpenAI Responses endpoint.
- **Date:** 10 December 2026, run on a team member's laptop.
- **Inputs:** [`inputs.json`](inputs.json), the 11 November evaluation pack: transcript words with timings, slide-change events, slide text, frozen slide profiles, audience and required duration. Improving CSS architecture was excluded, as on 12 November. All three runs used identical inputs.
- **Path:** [`scripts/harness.py`](scripts/harness.py) calls the engine's own functions in order: `transcript.build`, `measurements.measure`, `plan_slide_reason`, `slide_payload`/`whole_payload`, `call_llm` (per-slide calls in parallel plus one whole-talk call), `normalize_slide`/`normalize_whole` and `score`. It does not use the database, Celery or result reuse, so every run is a fresh grading. The server's spending ledger was turned off for the harness. The production server was not used.
- **Runs:** passes 1, 2 and 3 were run in sequence, with talks in the same order each time.

## Differences from the deployed app

1. **Endpoint:** the deployed server calls `openai/gpt-6-luna` through OpenRouter. For this local run the team OpenAI key was used with `FEEDBACK_V3_BASE_URL=https://api.openai.com/v1` and model `gpt-6-luna`. The request body is the same.
2. **Slide profiles:** the frozen November profiles have no slide kind or Must Cover points. Every slide therefore had kind `unknown` and no Must Cover points. The app would generate fresh profiles with these fields. In the Media synchronization, Sports broadcasting and OpenEXR talks, the last slide has eight or fewer words, so the engine marked it not applicable and did not grade it.

## Usage

195 model calls (65 per pass), no retries. Tokens: 401,226 input and 144,918 output. The provider's exact charge was not read. At US$1.5 input and US$6 output per million tokens (the rates in the code's test fixture, not confirmed provider prices), this is about US$1.5.

## Files

- [`results.csv`](results.csv): one row per talk and run with overall score, level, slide average, whole-talk score, withheld reasons, failed slides, calls, tokens and seconds.
- [`summary.csv`](summary.csv): three scores and range per talk.
- `raw/pass-<n>-<talk>.json`: full normalized engine result per run.
- `scripts/`: harness, runner (reads the key from the `OPENAI_API_KEY` environment variable) and summarizer.

## AI use

Claude Code wrote the harness, runner and summarizer, ran the measurement and drafted this README on 10 December 2026, at Injoon's request. The scores are the model's actual outputs; nothing was edited by hand.
