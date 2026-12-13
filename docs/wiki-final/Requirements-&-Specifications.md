# OutLoud Requirements & Specifications

Team 07 (치르치르), Software Development Principles and Practice, Seoul National University<br>
Version 6.0 (final), 13 December 2026

> **In short.** OutLoud is an Android app for rehearsing slide presentations alone. Each recorded slide gets scored feedback showing what went well, what needs work and why. Weak slides can be redone on their own, the better version kept, and likely audience questions practiced out loud.
>
> **Final build:** Build 155 (commit `fbca099`).
>
> **Status:** 13 user stories. 12 are met, and US-05 is met with one feature deferred: pauses are not shown as their own result. Of the six frozen UAT stories, AI grading, AI feedback consistency and Q&A for the target audience are partly met (§5.11). Details in §5.
>
> **Main gaps:** scores still need calibration against human judgment, and progress across rehearsals is not shown yet. Details in §6.1.

## Table of Contents

1. [Document Revision History](#1-document-revision-history)
2. [Project Abstract](#2-project-abstract)
3. [Customer](#3-customer)
4. [Competitive Landscape](#4-competitive-landscape)
5. [Functional Requirements](#5-functional-requirements)
   - [5.1 Presentation setup](#51-presentation-setup)
   - [5.2 Recording](#52-recording)
   - [5.3 Playback and transcripts](#53-playback-and-transcripts)
   - [5.4 Feedback on content and delivery](#54-feedback-on-content-and-delivery)
   - [5.5 Retakes and comparison](#55-retakes-and-comparison)
   - [5.6 History, data and recovery](#56-history-data-and-recovery)
   - [5.7 Language](#57-language)
   - [5.8 Audience Q&A](#58-audience-qa)
   - [5.9 Scores](#59-scores)
   - [5.10 Key points to cover](#510-key-points-to-cover)
   - [5.11 Stories used in user testing](#511-stories-used-in-user-testing)
6. [Non-functional Requirements](#6-non-functional-requirements)
   - [6.1 Known gaps](#61-known-gaps)
   - [6.2 Release targets](#62-release-targets)
   - [6.3 Operating limits](#63-operating-limits)
7. [User Interface Requirements](#7-user-interface-requirements)
   - [7.1 App flow](#71-app-flow)
   - [7.2 App screens](#72-app-screens)
8. [Future Work and Removed Criteria](#8-future-work-and-removed-criteria)
   - [8.1 Future work](#81-future-work)
   - [8.2 Removed acceptance criteria](#82-removed-acceptance-criteria)

## 1. Document Revision History

| Version | Date | Change |
| --- | --- | --- |
| 1.0 | 2026-09-28 | First requirements: scope, eleven user stories with acceptance criteria, quality requirements and rough screen flows. |
| 2.0 | 2026-10-09 | Iteration 1 requirements: nine required stories, including filler words, pauses and audience knowledge level, with failure cases, a competitor table and Figma screens. |
| 3.0 | 2026-10-23 | Iteration 2 requirements: findings from phone testing, recording limits and the notice before upload. |
| 4.0 | 2026-11-05 | Iteration 3 requirements: defaults, access and screens updated to the released app. |
| 5.0 | 2026-11-19 | Iteration 4 requirements: per-slide analysis while recording, upload recovery and retakes of selected slides. |
| 5.1 | 2026-12-04 | Iteration 5 requirements: user stories used in UAT Cycle 2 and Alpha testing. |
| 6.0 | 2026-12-13 | Final build: stories for app language, audience questions, scores and key points to cover; transcript corrections, scoring the kept version of each slide, presentation deletion, upload consent and optional diagnostics; stories renumbered US-01 to US-13. |

## 2. Project Abstract

Rehearsing a presentation alone gives no feedback. Users cannot tell which slides are weak or why, and fixing one slide usually means recording the whole talk again. OutLoud is an Android app that gives that feedback slide by slide and lets users redo only what needs work. It works in English and Korean, and no account is needed.

1. **Upload.** Upload the slides as a PDF and set a target time and audience. OutLoud reads each slide and lists the key points to cover.
2. **Rehearse.** Record the talk while moving through the slides. Each slide is analyzed as soon as the next one starts, so its feedback is ready soon after.
3. **Review.** Each slide gets a score out of 100 for whether its key points were covered, how well they were explained and how clearly. Its feedback quotes what was said, plays that moment back, and suggests a sentence to say instead. The overall feedback scores the whole talk and lists the top changes for next time.
4. **Improve.** Redo one slide or the whole talk, compare the new recording of a slide with the old one, and keep the better one. The scores are recalculated from the kept versions.
5. **Prepare for questions.** Answer questions from a virtual audience panel, including follow-ups, and see whether each answer addressed the question.

## 3. Customer

OutLoud is for people who rehearse slide presentations alone and want to know what to fix before presenting.

| Target users | Situation | What OutLoud gives |
| --- | --- | --- |
| **University students** | Rehearse a class presentation alone, often on newly learned material. | A score for each slide shows which ones are weak and why; redo just those slides and practice the questions classmates and professors may ask. |
| **Business and technical professionals** | Explain a proposal or a technical concept to clients new to the subject. | Feedback judged against the chosen audience, which points out explanations that assume too much background. |
| **Startup founders** | Rehearse a timed pitch with charts and metrics. | Time spent on each slide compared with the target time, and investor questions with follow-ups. |
| **Professors and instructors** | Rehearse a lesson for students with less background. | Feedback on whether each explanation fits the students' level, plus pace and filler words. |

OutLoud listens to what users say. It does not judge slide design, gestures or eye contact.

## 4. Competitive Landscape

Checked against each product's own documentation in December 2026. **Yes** means the documentation shows support for the capability; **—** means it does not.

| Capability | ChatGPT | PowerPoint Speaker Coach | Yoodli | OutLoud |
| --- | --- | --- | --- | --- |
| Rehearse while presenting your own slides | — | Yes | Via screen sharing | Yes |
| Speaking pace and filler-word feedback | — | Yes | Yes | Yes |
| Flags reading slide text aloud | — | Yes | — | — |
| Feedback on presentation content | On request | — | With custom screen-sharing goals | Yes |
| Review saved rehearsal results | — | — | Yes | Yes |
| Feedback linked to a slide and a moment in the recording | — | — | — | Yes |
| Redo one slide and keep the better recording | — | — | — | Yes |
| Audience Q&A practice | On request | — | Yes | Yes |

**How OutLoud differs.**

- Feedback is tied to a slide and to the moment in the recording it refers to.
- One slide can be redone without recording the whole talk again, keeping the better version.
- Scores are recalculated from the kept versions.

[ChatGPT file and audio uploads](https://help.openai.com/en/articles/8555545-uploading-files-and-audio-to-chatgpt) · [PowerPoint Speaker Coach](https://support.microsoft.com/en-us/powerpoint/rehearse-your-slide-show-with-speaker-coach) · [Yoodli practice](https://support.yoodli.ai/en/articles/9550465-practice-with-yoodli) · [Yoodli delivery feedback](https://yoodli.ai/blog/how-to-stop-using-filler-words) · [Yoodli screen-sharing goals](https://support.yoodli.ai/en/articles/11591789-screensharing-goals) · [OutLoud on ONE Store](https://m.onestore.co.kr/v2/ko-kr/app/0001013865)

## 5. Functional Requirements

OutLoud has 13 user stories, each with Given–When–Then acceptance criteria (Positive for expected behavior, Negative for failures and edge cases). The table below gives the status of every story in the final release.

**Changes in 6.0.** Stories are renumbered in reading order: US-05 → US-04, US-06 → US-05, US-07 → US-06, US-08 → US-07, US-10 → US-08, US-11 → US-09, and the app-language story proposed as US-20 → US-10. New and changed items are labeled *Added* or *Modified*, and the one feature not built in the final release is labeled *Deferred*. Removed acceptance criteria are listed in §8.2.

| Story | Status | What the final app delivers |
| --- | --- | --- |
| US-01 Import and inspect slides | Met | Upload a PDF, see its slides in order and move between them; unusable files are rejected with a reason. |
| US-02 Record a slide-based rehearsal | Met | Record a talk slide by slide, with each slide's audio kept in place and recovery after an interruption. |
| US-03 Review recordings and transcripts | Met | Replay each slide with its transcript, including repeated visits, and correct misheard words. |
| US-04 Review evidence-linked content feedback | Met | Per-slide feedback quotes what was said and plays that moment of the recording. |
| US-05 Review pace, slide timing, filler words and pauses | Met; pause count deferred | Pace, time per slide and filler words for each slide and the whole talk. **Deferred:** pauses as their own result (part of AC-05b and AC-05e); long pauses are measured and feed the AI's delivery advice instead of a separate count. |
| US-06 Adapt feedback to the audience | Met | Feedback and audience questions follow the audience chosen during setup. |
| US-07 Redo slides and keep the better take | Met | Redo one slide or the whole talk, compare the old and new take of a slide and keep the better one; the overall score uses the kept takes. |
| US-08 Reopen saved rehearsals and recover analysis | Met | Saved rehearsals reopen with their results, and failed analysis can be retried without recording again. |
| US-09 Delete rehearsal data | Met | Deleting a presentation removes it and all its rehearsals from the phone and the server. |
| US-10 App and feedback language | Met | Use the app and read AI feedback in English or Korean, whatever language is spoken. |
| US-11 Practice answering audience questions | Met | A virtual panel matched to the audience asks questions with follow-ups; spoken answers are reviewed. |
| US-12 Scores for each slide and the whole talk | Met | Each slide is scored out of 100 on three criteria; the overall score combines the slide scores with a whole-talk grade. |
| US-13 Key points to cover | Met | The AI lists up to three key points for each slide, shown during rehearsal and checked in the feedback. |

### 5.1 Presentation setup

#### US-01. Import and inspect slides

**As a** user, **I want** to import and navigate a PDF presentation, **so that** I can rehearse using my own slides.

- **AC-01a. Import a valid PDF (Positive)**
  - **Given** a valid three-page PDF
  - **When** I import it
  - **Then** the app shows three slides in their original order and lets me move between them.
- **AC-01b. Reject an unusable file (Negative)**
  - **Given** a corrupt, encrypted or otherwise unsupported PDF, or a file that is not a PDF
  - **When** I import it
  - **Then** the app explains the failure and lets me choose another file, without creating a presentation that is ready to practice.
- **AC-01c. Cancel file selection (Negative)**
  - **Given** my presentation library is open
  - **When** I cancel the file picker
  - **Then** the library is unchanged.

### 5.2 Recording

#### US-02. Record a slide-based rehearsal

**As a** user, **I want** to record my speech while changing slides, **so that** I can later review what I said on each slide.

- **AC-02a. Record repeated slide visits (Positive)**
  - **Given** a loaded presentation and microphone permission
  - **When** I record while visiting slides 1, 2 and then 1 again, and press Stop
  - **Then** one saved rehearsal contains the audio and all three slide visits in order, each at its position in the recording.
- **AC-02b. Microphone permission denied (Negative)**
  - **Given** microphone permission is denied
  - **When** I select Start recording
  - **Then** recording does not start, and the app explains how to allow access or return to the presentation.
- **AC-02c. Recording interrupted (Negative)**
  - **Given** a recording is interrupted, for example by a phone call or by the app closing
  - **When** I return to the app
  - **Then** the app identifies the interrupted rehearsal, keeps the audio recorded before the interruption, and does not show the rehearsal as a completed rehearsal.
- **AC-02d. Leave while recording (Negative)** <span style="color:#888;font-weight:normal">*(Modified)*</span>
  - **Given** a recording is in progress
  - **When** I press Back
  - **Then** the app asks whether to stop and save, keep recording or discard the rehearsal, and discarding needs a second confirmation.

### 5.3 Playback and transcripts

#### US-03. Review recordings and transcripts <span style="color:#888;font-weight:normal">*(Modified)*</span>

**As a** user, **I want** to replay each slide's recording with its transcript, **so that** I can find the parts that need improvement without losing my original wording.

- **AC-03a. Play a transcript segment (Positive)**
  - **Given** a processed rehearsal with speech on slide 2
  - **When** I open slide 2 and select a transcript segment
  - **Then** the app displays that segment and plays its linked audio interval from that rehearsal.
- **AC-03b. Slide without recognized speech (Negative)** <span style="color:#888;font-weight:normal">*(Modified)*</span>
  - **Given** a visited slide with no recognized speech
  - **When** I open its playback
  - **Then** the app says no speech was detected, which it distinguishes from a transcript that is unavailable; nothing else is shown in place of the transcript, and any available audio still plays.
- **AC-03c. Repeated visits to one slide (Positive)**
  - **Given** a rehearsal in which I visited the same slide twice
  - **When** I select one of those visits during playback
  - **Then** the displayed slide and transcript follow that visit's position in the recording, not the other visit.
- **AC-03d. Correct a misheard word (Positive)** <span style="color:#888;font-weight:normal">*(Added)*</span>
  - **Given** a transcript in which a word was misheard
  - **When** I accept a suggested correction
  - **Then** the transcript shows the corrected word, the original audio is unchanged, the original sentence can be restored, and later feedback and audience questions use the corrected text.

### 5.4 Feedback on content and delivery

#### US-04. Review evidence-linked content feedback

**As a** user, **I want** suggestions grounded in my slides and speech, **so that** I can review possible inconsistencies and improve unclear explanations.

- **AC-04a. Feedback for a selected slide, with evidence (Positive)** <span style="color:#888;font-weight:normal">*(Modified)*</span>
  - **Given** a rehearsal with feedback available, in which slide 2 states "Revenue increased by 20%" and the recording says "Revenue decreased by 20%" about the same period
  - **When** I select slide 2 to review
  - **Then** the app displays slide 2's feedback: it identifies the possible mismatch, shows the slide text and the speech interval as evidence, explains the issue and suggests checking or correcting the explanation.
- **AC-04b. Reject invalid evidence (Negative)** <span style="color:#888;font-weight:normal">*(Modified)*</span>
  - **Given** feedback for a recorded slide
  - **When** I review it
  - **Then** every quote matches words in that slide's transcript and every slide it refers to exists; a suggestion that fails this check is not shown.
- **AC-04c. Respect the practiced slides (Negative)**
  - **Given** a rehearsal of slides 2 and 3 only
  - **When** content feedback is generated
  - **Then** slides outside that selection are not flagged as missing explanations, and only each slide's key points are expected to be covered, not every element on it.

#### US-05. Review pace, slide timing, filler words and pauses

**As a** user, **I want** to review my speaking pace, time per slide, filler words and pauses, **so that** I can identify sections to shorten and improve my delivery habits.

- **AC-05a. Pace and duration for one slide (Positive)**
  - **Given** a slide interval with 60 recognized words over 30 seconds
  - **When** I review its pace
  - **Then** the app shows a pace of 120 words per minute and a slide time of 30 seconds.
- **AC-05b. Pace or pauses unavailable (Negative)** <span style="color:#888;font-weight:normal">*(Modified)*</span> <span style="color:#888;font-weight:normal">*(Pause part deferred)*</span>
  - **Given** no valid speech or an interval of zero duration
  - **When** I review statistics
  - **Then** pace is labeled unavailable instead of being shown as a normal result, and so are pauses that could not be measured.
- **AC-05c. Filler results unavailable (Negative)**
  - **Given** filler-word results are unavailable for a rehearsal, for example because detection failed
  - **When** I review delivery feedback
  - **Then** the filler category is labeled unavailable instead of reporting that no fillers occurred.
- **AC-05d. Total time for a revisited slide (Positive)**
  - **Given** slide 1 was visited for 10 seconds and later for 20 seconds
  - **When** I review time per slide
  - **Then** slide 1 shows a total of 30 seconds, and both visits remain available for review.
- **AC-05e. Flag filler words and pauses (Positive)** <span style="color:#888;font-weight:normal">*(Pause part deferred)*</span>
  - **Given** I recorded a rehearsal containing filler words and pauses
  - **When** I request feedback
  - **Then** the app flags the sections containing filler words and pauses for review.

#### US-06. Adapt feedback to the audience's knowledge level

**As a** user, **I want** feedback on wording and explanations that may be hard for the audience I describe, such as nontechnical clients or students with limited background, **so that** I can explain my ideas at the right level.

- **AC-06a. Plain wording for nontechnical clients (Positive)** <span style="color:#888;font-weight:normal">*(Modified)*</span>
  - **Given** I selected the audience "nontechnical clients" and recorded a pitch that uses "p95 latency" without explaining it
  - **When** I request feedback
  - **Then** the app highlights the term, links to where it was said in the recording, and suggests clearer, plain-language wording.
- **AC-06b. No audience described (Negative)**
  - **Given** no audience description or knowledge level was supplied
  - **When** I request feedback
  - **Then** regular feedback remains available, and the app neither invents an audience profile nor assumes a particular course prerequisite or student background.
- **AC-06c. Simpler explanation for students (Positive)**
  - **Given** I am a professor, set the audience to my students' knowledge level and recorded a lesson with an explanation that assumes more advanced knowledge
  - **When** I request feedback
  - **Then** the app highlights that explanation and suggests a simpler explanation.

### 5.5 Retakes and comparison

#### US-07. Redo slides and keep the better take <span style="color:#888;font-weight:normal">*(Modified)*</span>

**As a** user, **I want** to record selected slides or the whole talk again and compare each new take with the old one, **so that** I can improve weak sections and keep the better version.

- **AC-07a. Redo one slide (Positive)** <span style="color:#888;font-weight:normal">*(Modified)*</span>
  - **Given** a rehearsal with a take of slides 1 to 3
  - **When** I redo slide 2
  - **Then** a new take of slide 2 is recorded, and the earlier take's audio, transcript and feedback remain unchanged.
- **AC-07b. Compare and keep a take (Positive)** <span style="color:#888;font-weight:normal">*(Added)*</span>
  - **Given** an old and a new take of slide 2
  - **When** Compare takes opens
  - **Then** I can play both takes, see each one's time, filler count, key points covered and pace, and keep either one.
- **AC-07c. Leave before choosing (Negative)** <span style="color:#888;font-weight:normal">*(Added)*</span>
  - **Given** Compare takes is open and I have not chosen a take
  - **When** I press Back
  - **Then** the app asks whether to discard the new take, and if I confirm, the old take stays selected.
- **AC-07d. Score the kept takes (Positive)** <span style="color:#888;font-weight:normal">*(Added)*</span>
  - **Given** I kept the new take for one slide and the older takes for the others
  - **When** I review the presentation
  - **Then** the overall score is recalculated from the takes I kept.

### 5.6 History, data and recovery

#### US-08. Reopen saved rehearsals and recover analysis

**As a** user, **I want** saved rehearsals to reopen and failed analysis to be retryable, **so that** a network or model failure does not require another recording.

- **AC-08a. Reopen a saved rehearsal (Positive)**
  - **Given** a saved rehearsal
  - **When** I close and reopen the app and select it
  - **Then** its available audio, transcript and results reopen with the correct processing status.
- **AC-08b. Retry failed analysis (Positive)**
  - **Given** saved audio and a failed analysis
  - **When** I retry the analysis after the service recovers
  - **Then** the analysis uses the same recording, earlier rehearsals are kept, and retrying more than once does not create duplicate rehearsals.
- **AC-08c. Later stage fails (Negative)**
  - **Given** a history refresh or a later analysis stage fails
  - **When** I return to review
  - **Then** previously saved material remains available, the failure is explained, and **Try again** or **Retry feedback** is offered.

#### US-09. Delete rehearsal data <span style="color:#888;font-weight:normal">*(Modified)*</span>

**As a** user, **I want** to delete a presentation and its rehearsals when I no longer need them, **so that** I can control the rehearsal data retained by the app.

- **AC-09a. Cancel deletion (Positive)** <span style="color:#888;font-weight:normal">*(Modified)*</span>
  - **Given** a deletion confirmation that names the selected presentation and the rehearsals it will remove
  - **When** I cancel
  - **Then** nothing is deleted.
- **AC-09b. Confirm deletion (Positive)** <span style="color:#888;font-weight:normal">*(Modified)*</span>
  - **Given** a deletion confirmation that names the selected presentation and the rehearsals it will remove
  - **When** I confirm
  - **Then** its audio, transcripts and feedback are removed from the phone and the server, and neither the presentation nor its rehearsals can be reopened.
- **AC-09c. Delete a presentation with several rehearsals (Positive)**
  - **Given** a presentation with several rehearsals
  - **When** I request presentation deletion
  - **Then** the confirmation lists the rehearsals that will be deleted, and other presentations and their rehearsals remain intact.
- **AC-09d. Deletion cannot finish (Negative)**
  - **Given** a deletion that cannot finish
  - **When** I return to history
  - **Then** the app reports the incomplete deletion and offers recovery, without claiming that all affected data was removed.
- **AC-09e. Keep at least one presentation (Negative)** <span style="color:#888;font-weight:normal">*(Added)*</span>
  - **Given** only one presentation is left
  - **When** I try to delete it
  - **Then** the app says to keep at least one presentation, and nothing is deleted.

### 5.7 Language

#### US-10. App and feedback language <span style="color:#888;font-weight:normal">*(Added)*</span>

**As a** user, **I want** to choose English or Korean for the app and its feedback, **so that** I can read results comfortably whatever language I rehearse in.

- **AC-10a. Interface and feedback follow the chosen language (Positive)**
  - **Given** I chose Korean and rehearse in English
  - **When** feedback is ready
  - **Then** the interface and generated feedback appear in Korean, while the transcript and direct quotes from the rehearsal remain in English. The same rule applies when I choose English and rehearse in Korean.
- **AC-10b. Translation fails (Negative)** <span style="color:#888;font-weight:normal">*(Added)*</span>
  - **Given** feedback whose translation into my chosen language failed
  - **When** I open it
  - **Then** the feedback is shown in the language it was written in, instead of a placeholder or an empty view.

### 5.8 Audience Q&A

#### US-11. Practice answering audience questions <span style="color:#888;font-weight:normal">*(Added)*</span>

**As a** user, **I want** to practice answering questions my audience is likely to ask about my talk, **so that** I am ready for the Q&A after my presentation.

- **AC-11a. Questions for my audience (Positive)**
  - **Given** a rehearsal in which I spoke (at least 5 words) on more than half of the slides, and an audience set for the presentation
  - **When** I open audience questions
  - **Then** a panel of up to three audience members, matched to that audience, each asks one question about a specific slide, and each question has one follow-up.
- **AC-11b. Too little of the presentation recorded (Negative)**
  - **Given** a rehearsal in which I spoke (at least 5 words) on half of the slides or fewer
  - **When** I open audience questions
  - **Then** no questions are generated, and the app says questions open once more than half the slides are recorded and how many I have recorded so far.
- **AC-11c. Review a spoken answer (Positive)**
  - **Given** a question or follow-up
  - **When** I record a spoken answer
  - **Then** I can replay it and read a short review that says whether I answered the question or only partly answered it.
- **AC-11d. No answer heard (Negative)**
  - **Given** an answer recording with no speech
  - **When** it is reviewed
  - **Then** the app says no answer was heard and asks me to record it again, instead of judging it.
- **AC-11e. Answer too short (Negative)** <span style="color:#888;font-weight:normal">*(Added)*</span>
  - **Given** an answer shorter than 8 seconds, or with fewer than 15 words
  - **When** it is reviewed
  - **Then** the app does not judge it and shows "Answer for at least 8 seconds.".

### 5.9 Scores

#### US-12. See scores for each slide and the whole talk <span style="color:#888;font-weight:normal">*(Added)*</span>

**As a** user, **I want** a score for each slide and for the whole talk, **so that** I know which slides to work on first.

- **AC-12a. Slide score (Positive)**
  - **Given** a slide on which I spoke
  - **When** its feedback is ready
  - **Then** the slide gets a score out of 100 based on whether I covered its key points, how well I explained them and how clearly, with a level from Beginning to Advanced and a reason for each.
- **AC-12b. Opening and closing slides (Positive)**
  - **Given** a title-style first or last slide on which I spoke
  - **When** it is scored
  - **Then** it is judged on what an opening or a closing should do, such as stating the purpose or ending with a clear takeaway, not on covering content.
- **AC-12c. Overall score (Positive)**
  - **Given** a rehearsal in which I spoke on more than half of the gradable slides
  - **When** feedback is ready
  - **Then** I get an overall score that combines my slide scores with a judgment of the whole talk's structure, flow, fit for the audience and delivery.
- **AC-12d. Too little to score (Negative)**
  - **Given** a slide on which I said fewer than 5 words, or a rehearsal in which I spoke on half of the gradable slides or fewer
  - **When** I review scores
  - **Then** the slide says there was too little speech to give feedback, or the overall score asks me to record more slides; skipped slides do not count against me, and no score of 0 is shown in their place.

### 5.10 Key points to cover

#### US-13. See the key points to cover on each slide <span style="color:#888;font-weight:normal">*(Added)*</span>

**As a** user, **I want** to see what each slide should explain while I rehearse, **so that** I do not leave out important points.

- **AC-13a. Key points while rehearsing (Positive)**
  - **Given** an uploaded presentation and a connection to the server
  - **When** the slides have been read
  - **Then** each slide has up to three key points to cover and up to three ideas for going further, and I can open them while rehearsing.
- **AC-13b. Feedback checks the key points (Positive)**
  - **Given** a recorded slide with key points
  - **When** its feedback is ready
  - **Then** each key point is marked covered, partly covered or missing, with the sentence I said as evidence where it was covered.
- **AC-13c. Key points unavailable (Negative)**
  - **Given** the key points cannot be prepared, for example because the phone is offline
  - **When** I rehearse
  - **Then** recording still works, the app says the key points are unavailable, and I can try again later.

### 5.11 Stories used in user testing

**Frozen UAT stories.** We froze six stories at the end of Iteration 3 and used them for UAT Cycle 1 (Iteration 4). They are quoted unchanged from the **User Story** tab of the [Iteration 4 UAT workbook](https://docs.google.com/spreadsheets/d/1msuddEecIikY6-PvD1mlmtFlIzOmrz8frR-_GfDpQ7U/edit#gid=0), with the requirements that cover each one in this document.

| Frozen story (Iteration 3) | Covered by | Status |
| --- | --- | --- |
| **Upload slides, practice.** As a presenter, I want to upload my own decks and practice my presentation by recording, so that I can use my own resources. | US-01, US-02 | Met |
| **Transcription and recording.** As a presenter, I want to replay each slide's recording with an accurate transcript, so that I can find the parts that need improvement without losing my original wording. | US-03 | Met |
| **Speech habit analysis.** As a presenter, I want to review my speaking pace, time per slide, filler words and pauses, so that I can identify sections to shorten and improve my delivery habits. | US-05 | Met; pause count deferred |
| **AI grading.** As a presenter who wants accurate numerical grading on my presentation, I want to receive a score that is within +/- 10 points of a score given by a human grader. | US-12, NFR-03 | Partly met: every slide and the whole talk are scored (US-12), but the ±10 target is not yet met (Known gap 1) |
| **AI feedback consistency.** As a presenter who wants to receive written feedback on multiple practice presentations, I want the feedback to remain consistent for the same speech. | US-04, US-12, NFR-03 | Partly met: scores repeat within a median of 4 points when a talk is scored again; the consistency of the written feedback is not measured |
| **Q&A, target audience.** As a presenter who wants to prepare for questions on my presentation, I want to receive Q&A that reflects the target audience. | US-06, US-11 | Partly met: questions are generated for the chosen audience, but one tester found the change small and the other could not refresh the questions (Testing §5.2) |

**Later test rounds.** UAT Cycle 2 and Alpha testing used short stories restating parts of the stories above. The results are in the Testing Documentation.

| Testing story | UAT Cycle 2 | Alpha | Covered by |
| --- | --- | --- | --- |
| Record while changing slides and review what I said | Yes | Yes | US-02, US-03 |
| Each piece of feedback matches the moment in my rehearsal it refers to | Yes | Yes | US-04 |
| A score on each slide, to see which slide needs the most attention | — | Yes | US-12 |
| An overall score within ±10 points of a human grader on the same rubric | Yes | — | US-12; release target (§6.2) |
| Review pace, time per slide, filler words and pauses | Yes | Yes | US-05 |
| Audience Q&A that reflects the target audience | Yes | Yes | US-06, US-11 |

## 6. Non-functional Requirements

Eight quality requirements with their status in the final release, followed by the known gaps, the release targets and the app's operating limits.

| Requirement | Expected behavior | Target and how to verify | Status |
| --- | --- | --- | --- |
| **NFR-01 · Data integrity** | A new take preserves earlier ones. Feedback links open the correct slide, rehearsal and time interval. | No earlier take changed by a retake; every feedback link opens its own slide and interval. Compare saved takes before and after a retake, and check links for repeated slide visits and invalid references. | Met |
| **NFR-02 · Responsiveness** | Recording and slide navigation are never blocked while analysis runs. The app shows processing progress and says when processing fails or can be retried. | ANR rate under 1%; median API response under 500 ms. Record a rehearsal on a slow or interrupted connection, and measure slide-change, save, transcription and feedback times separately. | Met: 0 ANRs; median API response 77 ms; median AI feedback time 11 s (§6.2). |
| **NFR-03 · AI quality and transparency** | Transcripts, delivery statistics and suggestions have distinct labels. Advice points to the evidence it is based on. Missing measurements are shown as unavailable. | AI score within ±10 points of the average human score; scoring the same talk again changes the score by at most 10 points. Have reviewers check clear, contradictory, noisy and ambiguous samples, and record missed issues, false warnings, and whether the advice was correct and useful. | Partly met: scores agree only partly with people. |
| **NFR-04 · Recovery** | Saved audio survives analysis failures. Retrying uses the same recording and does not create duplicate rehearsals or jobs. Interrupted recordings are marked as interrupted. | No saved audio lost and no duplicate rehearsals after repeated retries. Interrupt an upload or analysis, restart the app and retry. | Met |
| **NFR-05 · Privacy** | Before any rehearsal data leaves the device, the app explains what is uploaded, to which providers, and the 30-day deletion of inactive data, and asks for permission. The app cannot be used without it. Deleting a presentation removes its audio and results from the phone and the server, and withdrawing permission deletes all of the installation's server data. | Nothing uploaded before the user allows uploads; no matching server data left after a deletion or withdrawal. Check on a fresh install, after deleting a presentation and after withdrawing consent. | Met |
| **NFR-06 · Compatibility and accessibility** | The app supports import, recording, review and recovery on the course's Galaxy S22 and S23 phones, a Galaxy S25 and an Android tablet. Users can tell recording, saving, processing and failure states apart, and can use large text and TalkBack. | Every task works on all four devices. Run them, including microphone denial, long text, the largest system font and TalkBack navigation. | Partly met: text grows only up to 1.1×, and TalkBack is untested. |
| **NFR-07 · Cost** | Reopening saved results does not call the AI again, and retries reuse finished work. | No AI calls on reopen; at most 2 hours of transcribed audio per phone a day. Check provider calls during reopen, refresh and retry. | Met |
| **NFR-08 · Diagnostics and feedback** | Crash, ANR, feature-use and response-time diagnostics are opt-in (unticked by default) and carry no personal data. Turning them off discards unsent reports and resets the analytics ID. An in-app problem-report form, reachable from every screen, attaches the screen, device, Android version, app version and time automatically. | No diagnostics sent before opting in; no personal data in any event. Check the event list, and open the problem-report form from the presentation list, the review and Q&A; it is disabled while recording. | Met |

### 6.1 Known gaps

Most important first.

1. **Scores need calibration.** The AI separates strong from weak talks and repeats its scores closely (9 talks scored three times each: median spread 4 points), but it is stricter than people: in UAT Cycle 2 only 7 of 36 scores were within ±10 points of two blind human raters (r = 0.55), and two of the five written beta responses found the scoring too strict. Next: show the rubric before practice, award full marks when a slide meets all its requirements, and recheck against more raters.
2. **Progress over time is not shown.** The presentation list shows only the latest score, with no trend across rehearsals. Only two beta testers scored the same talk more than once (44 → 60 over 14 rehearsals, 42 → 67 over two), too few to show that scores rise with practice in general. Next: a score history per presentation.
3. **Depends on outside AI services.** Transcription and feedback run on paid providers (Scribe v2 and language models through OpenRouter). When a provider key failed on December 11–12, new recordings could not be transcribed for about a day until the server was switched to another route. Next: automatic provider fallback and an outage alert.
4. **Few users share diagnostics.** Diagnostics are opt-in, and 4 of the 11 installs active during the beta turned them on, so the Firebase crash and usage numbers cover a small group. Server-side measurements (response times, feedback runs, usage) cover every install.
5. **Usability and accessibility.** An alpha tester reported that recording stopped when the screen locked, text is capped at 1.1× the phone's font size, and the app has not been tested with TalkBack, Android's screen reader.

### 6.2 Release targets

| Target | Result | Measured on |
| --- | --- | --- |
| ANR rate under 1% | 0 ANRs | Crashlytics, Nov 14–Dec 13, installs that turned on diagnostics (4 of the 11 active during the beta) |
| Median API response under 500 ms | 77 ms (p95 1,182 ms) | Server log, 1,445 requests, Dec 13 |
| AI feedback time per rehearsal (app-specific metric) | Median 11 s (90th percentile 41 s) | Server, all 20 beta feedback runs, Dec 7–11 |
| AI score within ±10 points of the average human score on the same rubric | Not yet met: 7 of 36 scores | UAT Cycle 2, two blind raters (Known gap 1) |

Details are in the Testing Documentation and the Release Readiness Report.

### 6.3 Operating limits

PDFs must be unencrypted, contain at least one slide, be at most 50 MiB and have at most 100 pages. The planned presentation duration can be set from 1 to 30 minutes, and the audience description can contain up to 500 characters. Recording is capped at 30 minutes. A rehearsal processed after Stop can upload at most 25,000,000 bytes of audio. Each phone can send up to 2 hours of audio for transcription per day (KST); past that, the recording stays on the phone and the app says to try again tomorrow. Server data from installations inactive for 30 days is deleted.

## 7. User Interface Requirements

How the app is used from first run to Q&A: the four main flows and how screens connect (Figure 1), the main screens (Figure 2), and what each screen does with allowed inputs, blocked inputs and failures.

### 7.1 App flow

**First run.** A fresh install opens an eight-page tutorial, then a consent dialog that cannot be dismissed (**Privacy policy** or **Allow uploads**). **Home** is a carousel of presentations and includes a seven-slide sample deck about Seoul. A language toggle on the first screen and on Home switches the interface and AI results between English and Korean, and a theme toggle switches between light and dark.

**Setup and recording.** Importing a PDF opens **Setup**, for choosing an audience (Students, Teachers, Colleagues, Clients, General public, or Not sure; long-press Not sure for a custom audience) and a target time. Saving opens the rehearsal screen. While recording, each finished slide is uploaded and analyzed in the background, so feedback for most slides is ready when recording stops. If the phone is offline or live upload is unavailable, the rehearsal is processed after Stop instead.

**Stop and review.** Feedback is viewed after Stop. A live rehearsal opens **Overall Review**, where any slide still being analyzed fills in as soon as it is ready. A rehearsal processed after Stop opens **Processing**, where the recording can already be played; **Overall Review** opens when analysis finishes. After three minutes it opens anyway with the results available so far and says the review can be refreshed later. **Overall Review** leads to **Overall feedback**, **Slide feedback** for each slide and **Listen back**; swiping down goes back to the slides, where any slide can be redone; swiping up opens **Audience Q&A**, which shows questions once more than half the slides are recorded (the same rule as the overall score).

**Retakes.** Confirming a redo starts a new recording. If there is an earlier take of the same slide, **Compare takes** opens. Listen to **Old take** or **New take**, then choose **Keep old take** or **Keep new take** and return to rehearsal.

![Screen flow in the final build, grouped by the four flows above](assets/reqspec/app-flow.png)

*Figure 1. Screen flow in the final build.*

### 7.2 App screens

<p align="center"><img src="assets/reqspec/app-screens-v2.png" alt="Twelve screens of the final app" width="560"></p>

*Figure 2. Main screens of the final app.*

The table below lists, for each screen, the allowed inputs and their results, and how the app handles blocked inputs and failures. Quoted text is the exact on-screen wording.

| Screen | Allowed input and result | Not allowed or failure |
| --- | --- | --- |
| **Tutorial and consent** | Swipe through the eight tutorial pages. **Privacy policy** opens the policy; **Allow uploads** opens Home. | The consent dialog cannot be dismissed with Back or by tapping outside; nothing can be uploaded until **Allow uploads**. |
| **Home** | Swipe between presentations and tap one to open it. Pull up to import a PDF. Pull down and hold to delete; the dialog "Delete “title”?" lists the rehearsals it removes, with **Delete** or **Cancel**. Hold a presentation to choose its icon. Switch language or theme. Long-press the OutLoud wordmark for **Withdraw upload consent**, which deletes the online data and shows the consent dialog again, and for **Diagnostics: on/off**. | A file that is not a PDF, or is encrypted, empty, over 50 MiB or over 100 pages, is rejected with the reason and the library is unchanged. The last presentation cannot be deleted ("Keep at least one presentation"). If deletion cannot finish, "Deletion incomplete" offers **Retry** or **Later**, and the data stays until deletion finishes. If withdrawing consent fails: "Could not delete your online data. Check your connection and try again." |
| **Setup** | Set a target time from 1 to 30 minutes on the dial, and choose an audience or write one of up to 500 characters (with a counter). **Save** opens the rehearsal screen. | Values outside these limits are refused: "Use a time from 1–30 minutes and an audience of at most 500 characters." Offline, choices are kept on the phone: "Saved on this phone. Tap Save to retry syncing." |
| **Rehearse and recording** | Start recording, swipe between slides, open each slide's key points, and tap **Stop** to save. Back asks **Stop and save**, **Discard** (confirmed a second time) or **Keep recording**. Recording stops at 30 minutes. | With microphone access off, recording does not start, and a dialog offers **Open settings** or **Back to presentation**. **Review** is off until recording stops. Offline, recording continues and the rehearsal is processed after Stop. Key points that cannot be prepared show a reason, such as "AI cues are unavailable offline" (the app calls key points cues), and recording still works. If saving fails, an error is shown and the screen returns to idle. After an interruption, recoverable audio is kept: "Interrupted recording recovered. Review the saved audio before keeping it." |
| **Processing** | Play the recording in **Listen back** while the transcript is pending. **Overall Review** opens when analysis finishes. | After three minutes, **Overall Review** opens with the results available so far: "Showing the results available so far. You can refresh the review later." Past 2 hours of transcribed audio in a day: "You've reached today's AI limit. Your recording is saved on this phone; try again tomorrow." A recording over 25,000,000 bytes is not uploaded: "Audio exceeds 25,000,000 bytes. It stays playable locally; make a shorter new recording to upload." |
| **Overall Review** | Tap a slide tile to open its **Slide feedback**, or hold it to peek; open **Overall feedback** or **Listen back**; swipe up for **Audience Q&A**; swipe down to go back (to the slides right after a rehearsal, otherwise to Home). | A skipped slide opens a page marked **Not recorded**. The overall score appears only once more than half the slides are recorded; until then it asks to record more than half the slides, and while slides are still being graded it shows "Scoring…". |
| **Overall feedback** | Read the whole-talk feedback, one point at a time in order of priority. | Until more than half the slides are recorded, it asks to record more than half the slides for an overall score. |
| **Listen back** | Play the kept takes in slide order, with the transcript lit as it plays, line by line or as the full transcript; filler words are underlined. | While a transcript is pending, the audio still plays. |
| **Slide feedback** | Play a quoted excerpt from its moment in the recording. Accept a suggested transcript correction, or restore the original sentence. | If transcription failed, **Try again**; if feedback failed, **Retry feedback**. Earlier results stay available. |
| **Compare takes** | Play **Old take** or **New take**, then **Keep old take** or **Keep new take**. | Leaving before choosing asks "Discard new take?", noting "Your old take will stay selected." |
| **Audience Q&A** | Tap the microphone and answer out loud; replay the answer and read its review; answer the follow-up. | Before more than half the slides are recorded: "Audience questions open once more than half the slides are recorded. N of M slides recorded so far." An answer with no speech shows **No answer heard**: "We didn’t hear an answer. Record it again and speak clearly." A very short answer: "Answer for at least 8 seconds." |
| **Every screen** | **Report a problem** opens a form that attaches the screen, device, Android version, app version and time. | **Send report** stays off until the form is filled in. If sending fails: "Could not send the report. Check your connection and try again." |

## 8. Future Work and Removed Criteria

### 8.1 Future work

Two features are left for after the final release.

- **Attach a rehearsal script.** Store a written script next to the transcript, to compare what was planned with what was said.
- **Share rehearsal material.** Send a recording or its feedback to chosen people, such as a teammate or an instructor. This would need user accounts, which OutLoud does not have.

### 8.2 Removed acceptance criteria

The following acceptance criteria were removed for the final build.

- **A separate AI summary of what was said on each slide** (US-03). Per-slide feedback already shows which key points were covered, so we put the effort into feedback quality instead.
- **A slide checklist before a retry, and comparing two rehearsals' transcripts and feedback side by side** (US-07). Redoing a slide became a new take inside the same rehearsal, compared in Compare takes. Showing both takes' transcripts and feedback side by side remains an idea for later.
