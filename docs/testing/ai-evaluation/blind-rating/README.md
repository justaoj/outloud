# AI evaluation data: Korean blind-rating study

Read-only export from the study database on VM `outloud-team07` (`/srv/outloud-study/data/survey.sqlite3`, opened read-only). Exported 2026-12-08 at about 21:15 KST; tarball MD5 checked after copying. Nothing on the server was changed.

Study versions: `ko-uat-20261120-v1` and `ko-uat-20261123-pair18-v1` (the current one). Both use the same script bank. Decks: `water` (물의 순환, audience: 초등학교 고학년 학생) and `seoul` (서울, audience: first-time Korean-speaking visitors).

## Files

| File | Contents | Rows |
|---|---|---|
| `script_bank.csv` | 45 passages: deck, slide, intended level (`strong`/`mid`/`weak`; private from testers), AI total score, per-criterion AI level and points, script text | 45 (36 graded) |
| `assessments.json` | Full AI assessment for each passage (criteria, evidence, reasons, next-level advice) | 45 |
| `respondents.csv` | Every session: 8-char ID prefix, version, `is_test`, seat, created/completed time | 12 |
| `responses.csv` | Every assigned passage per session: blind human levels and score (`human_levels`, `human_score`), plus the compare-phase rating of the AI feedback (`ratings`) | 120 |
| `meta.json` | Version metadata, current head, and the paired 18-passage seat plan | — |

`slide` below is 1-based (the database uses `slide_index` = slide − 1). Slides 1 and 8 of `water` and slide 1 of `seoul` (title/closing) have no AI grade. That leaves 12 graded slides × 3 levels = 36.

## Participants

- 12 sessions in total. 3 are labelled test runs (`is_test = 1`); they are excluded from everything below.
- **0 real sessions are completed.** The app's own export includes completed sessions only, so it would return no real rows.
- 9 real sessions were started. Only 4 have any blind human scores, and none of the 4 finished:
  - `191bc57d` (pair18, seat 1): 18/18 blind scores, 1/18 AI-feedback ratings.
  - `4016b39a` (pair18, seat 2): 18/18 blind scores, 1/18 AI-feedback ratings. Gave 67 (all "competent") on 11 of 18 passages.
  - `99796426` (v1): 6/6 blind scores; its one AI-feedback rating has null overall/cue scores.
  - `86710ecc` (v1): 1/6 blind scores.
- Real blind human scores: **43**. Real compare-phase ratings of the AI feedback: 2 usable (overall 3/5 and 5/5).
- The database does not show who the real participants were. The two pair18 seats started 16 minutes after the test runs on 2026-11-23, so they may be facilitators or team members rather than outside testers. This is unverified.

## Summary numbers

**AI separation (36 graded passages, no human data needed)**

| Intended level | n | Mean AI score | Range |
|---|---|---|---|
| strong | 12 | 83.4 | 53–100 |
| mid | 12 | 48.1 | 42–67 |
| weak | 12 | 20.8 | 8–42 |

- On 11 of 12 slides, the AI score order is strong > mid > weak.
- Pairwise, 35 of 36 comparisons are in the right order. The other one is a tie (water slide 6: mid 42 = weak 42). No pair is reversed.

**Human vs AI (43 real blind scores, incomplete sessions)**

| Set | n | Pearson r | Spearman ρ | Mean abs. diff | Exact criterion-level match |
|---|---|---|---|---|---|
| All real | 43 | 0.48 | 0.46 | 25.3 | 46/129 (36%) |
| pair18 only | 36 | 0.55 | 0.55 | 25.2 | 40/108 (37%) |
| `191bc57d` | 18 | 0.64 | 0.62 | 29.6 | 16/54 |
| `4016b39a` | 18 | 0.54 | 0.68 | 20.9 | 24/54 |
| `99796426` | 6 | 0.07 | 0.22 | 26.7 | 5/18 |

Human mean score by intended level (all real): strong 75.1, mid 76.4, weak 49.7. The humans separated weak from the rest but not strong from mid. Their scores also run higher than the AI's.

Caveat: there are only 2–4 non-test raters, none of them finished, and the database does not record who they were. Any human-agreement figure is a pilot number.

## Files used in the testing document

`human_vs_ai.csv`: one row per valid blind score, with human score, AI score and absolute difference (43 rows).

## Per-passage table

| Deck | Slide | Intended level | AI score | Human blind scores (respondent) |
|---|---|---|---|---|
| water | 1 | strong | — (not graded) | — |
| water | 1 | mid | — (not graded) | — |
| water | 1 | weak | — (not graded) | — |
| water | 2 | strong | 53 | 67 (4016) |
| water | 2 | mid | 42 | 52 (9979), 67 (4016) |
| water | 2 | weak | 17 | 42 (191b) |
| water | 3 | strong | 88 | 67 (8671), 73 (191b) |
| water | 3 | mid | 42 | 55 (4016) |
| water | 3 | weak | 8 | 12 (191b) |
| water | 4 | strong | 88 | 67 (4016) |
| water | 4 | mid | 53 | 100 (191b) |
| water | 4 | weak | 17 | 50 (191b) |
| water | 5 | strong | 67 | 43 (9979), 67 (191b) |
| water | 5 | mid | 42 | 88 (191b) |
| water | 5 | weak | 22 | 43 (4016) |
| water | 6 | strong | 75 | 100 (191b) |
| water | 6 | mid | 42 | 67 (4016) |
| water | 6 | weak | 42 | 83 (9979), 20 (4016) |
| water | 7 | strong | 88 | 78 (4016) |
| water | 7 | mid | 42 | 100 (191b) |
| water | 7 | weak | 8 | 43 (4016) |
| water | 8 | strong | — (not graded) | — |
| water | 8 | mid | — (not graded) | — |
| water | 8 | weak | — (not graded) | — |
| seoul | 1 | strong | — (not graded) | — |
| seoul | 1 | mid | — (not graded) | — |
| seoul | 1 | weak | — (not graded) | — |
| seoul | 2 | strong | 75 | 67 (4016) |
| seoul | 2 | mid | 67 | 52 (9979), 100 (191b) |
| seoul | 2 | weak | 8 | 75 (191b) |
| seoul | 3 | strong | 87 | 100 (191b) |
| seoul | 3 | mid | 55 | 67 (4016) |
| seoul | 3 | weak | 30 | 67 (4016) |
| seoul | 4 | strong | 100 | 100 (191b) |
| seoul | 4 | mid | 42 | 88 (191b) |
| seoul | 4 | weak | 8 | 38 (9979), 67 (4016) |
| seoul | 5 | strong | 88 | 67 (4016) |
| seoul | 5 | mid | 42 | 100 (191b) |
| seoul | 5 | weak | 30 | 43 (4016) |
| seoul | 6 | strong | 100 | 100 (191b) |
| seoul | 6 | mid | 55 | 67 (4016) |
| seoul | 6 | weak | 42 | 100 (191b) |
| seoul | 7 | strong | 92 | 52 (9979), 78 (4016) |
| seoul | 7 | mid | 53 | 67 (4016) |
| seoul | 7 | weak | 17 | 13 (191b) |
