# English focused practice and speech generation

## Choose the course format

- **New focused or mixed practice** uses `studyflow.course-package/8` with `course.learning_mode: "english"`. Order lessons and exercises for the learner. Use separate `READING_GROUP`, `LISTENING_GROUP` or `ESSAY` exercises, alone or mixed. The [mixed sample](../examples/course-package-v8.json) combines reading, translation and writing.
- **Word and sentence drills** can stay on [the `/6` contract](../examples/english-course-package-v6.json). In `/8`, keep the `/6` `english` object with `local_exact` on spelling, word-form, translation and rewriting items. Essays require written review.
- **Legacy `/7`** uses [the original `general` contract](../examples/course-package-v7.json). The focused view preserves the original mode, frozen round and submissions. On 1.8.26 the plan opens the first or last active item and follows the authored order.

If `/8` or `english` is unavailable, stop at a draft for new focused practice and report the gap. Never downgrade to `/7` or change mode in place. Reauthor legacy material as a separate `/8` draft with a new `package_id`, reusing applicable adopted audio. Retain the original course and history. For authorized updates follow [course maintenance](course-maintenance.md).

## Check support for each exercise type

1. Check `content.course_package_schemas`, `content.learning_modes` and `engine_capabilities[].method` in `capabilities`. Inspect request fields in `system.schema.methods`. Missing `content.practice_groups` proves neither support nor rejection. On 1.8.32 both `capabilities.content` and `system.schema.content` can omit it while reading preview works.
2. Run `course validate-package --file <package.json>` on a matching synthetic sample. Test reading and listening separately with `practice.author.preview`. In both linked `/7` and `/8` examples, `lesson_id=visit`, `exercise_id=notice` tests **reading only**. It cannot verify listening, captions or playback.
3. Check `content.practice_groups.cloze` (`schema`, `kinds`) and `content.practice_groups.listening_captions` when present. If absent, verify each requested feature with a matching fixture and preview. Mark unknowns pending and keep the draft unpublished if a required feature is missing or unverified.

## Exercise fields

| Type | Fields | Authoring check |
|---|---|---|
| `READING_GROUP` | `reading.title`, `paragraphs` (`id`, `text`), `questions` (`id`, `prompt`, `evidence`, `explanation` and answer fields) | Evidence IDs must resolve to paragraphs in this passage. |
| `LISTENING_GROUP` | `listening.title`, `audio`, `transcript`, `questions` (`id`, `prompt`, `explanation` and answer fields) | Use one adopted audio file per group. Keep the transcript in its own field. |
| `ESSAY` | `title`, `prompt`, optional `requirements`, `essay.suggested_words` (`[min,max]`) and `essay.points` (required writing points) | Length is guidance. Omit `review_reference` unless needed. If supplied, include a nonempty `answer`, `explanation` and `criteria` per the [reference contract](course-experience-v5.md). |

Each group allows up to 20 questions. Use four `options` with a `correct_option_id` local to that question, or supported `parts` and `blanks`. Legacy `/7` uses multiple choice for reading and allows single-word listening blanks. Use unrelated teaching examples. Keep answers, transcripts and evidence out of prompts and teaching blocks.

For cloze, interleave fixed `{"text":"Bring your "}` and `{"blank_id":"b1"}` fragments in `parts`. List each blank once in display order in `blanks`, e.g. `{"id":"b1","accepted":["ticket"]}`. On supported `/8` builds, check reading blanks and listening phrases against the passage or recording. List complete alternatives. Comparison applies Unicode NFKC, trims outer whitespace and ignores case. `THE LIBRARY` matches `the library`. Extra punctuation or a missing or extra word needs its own accepted form. Put sentence punctuation in fixed text.

## Author preview

Pass `package`, `lesson_id` and `exercise_id` to `practice.author.preview` for `READING_GROUP` or `LISTENING_GROUP`. Use temporary synthetic `answers` only to inspect results. Do not open a learner round. The method can be listed as `kind=read` yet return `read_only=false`. Do not infer writes, UI state or progress from that flag.

Preview JSON is not a rendering receipt. In 工作区 → 题组预览, select the file and inspect content, options, explanations and audio. `ESSAY` has no group preview. Validate the package and test editing, saving, submission and feedback only with an authorized desktop fixture. For older `course quality-check` warnings about `REFERENCE_MISSING`, check local group answers and explanations inside the group.

## Course audio

[Dictionary pronunciation](english-operations.md) serves drills. Listening uses adopted audio. Check `content.speech_generation` and the specific `speech.*` methods. Discovery proves neither provider setup nor audible output. Obtain separate authorization for synthesis and asset adoption.

1. In 工作区 → 语音生成, choose Step Plan or a compatible non-streaming Audio Speech endpoint. Enter credentials only in the desktop form. Read profile metadata with `speech.profile.list` or `speech.profile.get`.
2. Start authorized TTS with `speech.job.start`, a UUID `job_id`, `profile_id`, `expected_profile_version` and either `text` or `segments`. Each segment has `text` and optional `voice`. Use WAV with consistent sampling for multiple segments. Supply `instruction` only if supported.
3. Poll `speech.job.get` with the same UUID and workspace only after exit 0 and a successful JSON registration receipt. On 1.8.32 both start and get are writes. For `OBJECT_NOT_FOUND`, check registration, workspace, UUID, profile version and WAV selection. After interruption reconcile the request and provider record before any billable retry. Reuse the original UUID and parameters so completed segments can be reused.
4. Use `speech.job.preview` with the existing `job_id` for audition. After approval call `speech.asset.adopt` for that job, copy `audio` to `listening.audio` and validate the package. Course snapshots resolve the asset by SHA-256 and format. Workspace backups include adopted audio.

## Current-sentence captions

When `/8` listening captions are confirmed, place optional `captions` beside `transcript` in `listening`. Use ordered cues such as `{"start":0,"end":1.75,"text":"Meet at the library."}` in seconds from the start of the adopted file. Use one sentence or turn per cue, within the audio, with gaps allowed and no overlaps. Limits are 200 cues, 1,200 characters per cue and 20,000 characters total. Keep the transcript for post-answer review.

`content.speech_generation.segmented_captions` covers generation only. For supported multi-segment WAV synthesis, use one sentence per segment. Copy the returned `speech.asset.adopt` captions to `listening.captions` only with the matching audio and confirmed package support. Times follow WAV concatenation boundaries. For existing recordings use reviewed times or omit the field.

Where supported, request `captions: true` and `audio: true` in separate `practice.author.preview` calls. Check local playback, wording and timing with 当前句 in desktop preview. Captions start hidden. `/7` and untimed `/8` may show estimates from the transcript.

## Essay feedback

For authorized review, use `assignment.summary` with `role=agent`, then `assignment.context` for the selected `ESSAY`. Address task fulfillment, organization and coherence, vocabulary and expression, and grammar and mechanics in four sections of `review.write.detail_markdown`. Anchor `issues` to exact excerpts and give the next revision action. Include a model passage in feedback if useful. Review the exact `submission_id`. A learner revision creates a child submission and preserves the earlier draft and feedback.
