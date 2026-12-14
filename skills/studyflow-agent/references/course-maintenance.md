# Course replacement and current-learning reset

Use for explicitly authorized course maintenance, not learner simulation or grading. Discover actual installed capabilities first; do not infer availability from repository version.

## 1. Replace content, keep course identity

1. Read `course detail --id <id> --format json` within scope. Check plan, mode, `content_revision`, active study and draft impact. Validate the whole candidate. Preserve stable IDs for the same meaning only. Do not overwrite a different question under a reused ID or import a duplicate.
2. On 1.8.32, `progress_policy` defaults to `preserve` for preview and apply. Prefer a preservation preview. If reset was explicitly requested, preview that policy before applying it. On releases without this option, confirm the actual behavior first. Legacy revisions that reset progress require authorization for that impact. Do not send unsupported flags.

```text
studyflow course update-preview --id <id> --file <absolute-package.json> --expected-revision <n> --progress-policy preserve --format json
```

3. Check `progress_policy`, `can_apply`, `preserve_conflicts`, `active_study_session`, `revised_exercise_ids`, additions, removals, order, draft and frozen evidence impact. Require a matching policy, `can_apply=true`, a valid preview hash and authorization for the effects. Check any conflicts before proceeding. If blocked, inconsistent or unclear, stop that apply. Explain the affected items, adjust the candidate and preview again, or leave the conflicting change unpublished. Never automatically fall back to reset. Compatible active material can refresh on next read with position, drafts and notes preserved. Revised unanswered questions in an active general course may receive fresh database IDs. Do not generalize this to all English rounds.
4. If the user already authorized reset of the identified course and the impact is unchanged, proceed without asking again. Otherwise obtain that authorization before choosing reset. For a policy change use a **new** `--progress-policy reset` preview and its hash, never the preserve hash. Check the resulting impact and protect unsaved editor input. Material changes, changed learning state or a broader scope require a fresh preview and reassessment of authorization. Do not force the learner to finish old tasks.
5. Apply only an allowed preview, with the same course, file bytes, expected revision and policy. Replace `<policy>` with the previewed `preserve` or `reset` value.

```text
studyflow course update-apply --id <id> --file <absolute-package.json> --expected-revision <n> --progress-policy <policy> --preview-hash <hash> --idempotency-key <stable-key> --format json
studyflow course readback-check --course <id> --format json
```

6. Compare the returned revision and actual round, learning and queue effects to the preview. `no_active_round` means the next open reads latest, not passed. An unchanged package or replay is not another reset. Preserve the exact payload/key on an [uncertain write](closed-loop-contract.md#uncertain-outcomes). Do not start a round just to verify a revision.

Where advertised, targeted `course import-package --id <course-id>` accepts the same file, revision, preview hash, policy and idempotency arguments as update-apply. The Engine equivalents are `course.update.preview` and `course.update.apply` with `course_id`, `path`, `expected_revision`, `progress_policy` and, for apply, `preview_hash` and `idempotency_key`. Never use ordinary new-course import to bypass a blocked preview.

## 2. Reset current learning on an already-published course

Use this operation when the request concerns current learning only, including a course already published but still showing old material. Do not fabricate a content change or replay an old publication to trigger reset.

- Preview: `course reset-learning --id <id> --dry-run --format json` (read-only, no lease or write).
- Execute: `course reset-learning --id <id> --confirm --state-hash <state_hash> --content-hash <content_hash> --idempotency-key <stable-key> --format json`.
- Engine equivalents: `course.learning.reset.preview` with course_id; `.apply` with course_id, expected_state_hash, expected_content_hash, idempotency_key and confirm=true.
- This explicitly resets current reading, answers, training and completion, opens latest material from the start, and removes sealed rounds from actionable assignment queues. It retains historical answers, errors and notes; those are not carried into the new learning as success.
- Concurrent state/content changes require a fresh preview and renewed confirmation, not silently replacing the expected hashes. Unknown write outcome requires original-payload retry, never a new key. Late old-window saves are rejected; preserve/export unsaved local editor input before confirming.
- Use the existing authorization for the specified course and reset purpose when it covers the previewed effects. Keep all other courses unchanged. No synthetic submissions or automatic grading. Read back the course and affected queue after success without opening a round.

## 3. Physical deletion only on explicit request

Never use deletion to work around a preview conflict. For a requested replacement have valid packages ready. Check the exact scope using `workspace purge-courses --id <id> --dry-run --format json`, inspect all affected counts, including documents and reviews. Export a [consistency backup](cli-contract.md#workspace-exportimport-contract-s4) outside the active workspace and collaboration records, verify it via `workspace.validate`, and obtain confirmation of the dry run before `workspace purge-courses --id <id> --confirm --backup <backup.zip> --format json`. Repeat --id for an explicitly authorized set. Omitting --id targets all courses. Use it only for a separately authorized whole-course-library cleanup, with the same backup and confirmation guards. Plan lines, schema and settings remain. Stop on lease or write failures. Deletion removes course-owned answers/reviews/training/error records and changes identity on reimport; read inventory/dependencies and preserve personal notes. Do not directly edit SQL or delete workspace files.

The legacy course.study.restart (study_session_id, not course_id) is not this maintenance path. In the modern desktop opt-in, restart.preview includes reset_current_state=true and returns expected_state_hash; restart confirmation carries both that flag and hash. Without the flag the historical evidence-free behavior remains for older callers.
