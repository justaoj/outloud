# AI evaluation set

Frozen data for the AI module tests in the testing document (§8). Nothing here was edited by hand after the runs.

| Folder | What it holds | Used for |
| --- | --- | --- |
| [`blind-rating/`](blind-rating/) | 45 Korean slide–script cases (15 slides from the water-cycle and Seoul decks × strong/mid/weak scripts; 36 graded, 9 title/closing slides left ungraded), the AI assessment for each, and the blind human scores from the UAT Cycle 2 survey (Nov 20–23). | Level ordering, human agreement (±10 points) |
| [`repeatability-2026-12-10/`](repeatability-2026-12-10/) | 9 saved talks, each scored 3 times by pipeline `feedback-v3.1` (code `54dd0d7`), with inputs, raw outputs and the harness. | Repeatability |

## Files

- `blind-rating/script_bank.csv`: one row per case: deck, slide, audience, intended level (the label), AI score, per-criterion levels and the script.
- `blind-rating/assessments.json`: the full AI assessment per case (levels, quoted evidence, reasons).
- `blind-rating/responses.csv`, `respondents.csv`: blind human scores per survey session (anonymous 8-character session IDs).
- `blind-rating/human_vs_ai.csv`: the 43 valid human scores next to the AI score and the absolute difference.
- `repeatability-2026-12-10/inputs.json`: transcripts with timings, slide text and slide profiles for the 9 talks.
- `repeatability-2026-12-10/results.csv`, `summary.csv`: score per talk and run, and the spread per talk.

## Re-running

- Repeatability: `OPENAI_API_KEY=... sh docs/testing/ai-evaluation/repeatability-2026-12-10/scripts/run.sh` from the repository root with the backend virtualenv active, then `python docs/testing/ai-evaluation/repeatability-2026-12-10/scripts/summarize.py docs/testing/ai-evaluation/repeatability-2026-12-10`. Model `gpt-6-luna`, reasoning effort `low`; the API takes no seed, so scores vary within the measured spread.
- Human agreement: computed from `human_vs_ai.csv` (pass if |AI − human| ≤ 10).
