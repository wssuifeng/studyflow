# Closed-loop CLI contract

## Discovery and transport

Follow [session entry](entry-workflow.md) and the [CLI contract](cli-contract.md) for transport. Use `call --method <method> --file <request.json> --format json` with the current schema and UTF-8 request files. No learner action follows from authoring or review permission.

## Queue and batch context

`assignment.summary`: role=agent/learner/all, optional plan_line_id/course_id/status/cursor, limit=1..100, history=true for passed history. Agent actions: REVIEW, PUBLISH_RETEST. Learner actions: REVISE, RETEST. A summary contains IDs/status/version/next action, no answer or teaching body. `assignment.context` accepts submission_ids (1..100); its items reference contexts by ID, so each frozen knowledge-point material appears once. The old assignment queue (--full) remains opt-in for compatibility; do not read it for routine navigation.

Use `role=agent` and limit the query to the requested scope. Review only a current `WAITING_REVIEW` leaf. Read the selected `submission get --id <id> --format json` including history, parent and versions. Use its frozen `study_context` and the matching question, batch and reference. `course detail` and live Markdown may have changed. Never substitute them for the submitted context. If `LEGACY_UNVERSIONED` leaves the basis uncertain, disclose the gap and defer the affected judgment. A waiting review need not block other coursework.

## Structured review

`review.write` accepts existing fields plus `issues`: array of objects with **quote, location, reason, guidance, next_action**. Quote must be an actual substring of the target original answer. Do not invent an error or a quotation. Review PASSED with issues is refused. Original answer, frozen question, correction and new retest remain separate evidence. A stale or already reviewed answer cannot be reviewed again with a new key.

Give the specific issue, reason, correction or guidance and next action. Use `review.write` for structured issues and reference fields. See [review references](course-experience-v5.md) and the [named CLI form](cli-contract.md#review-contract). Keep the payload, decision and stable key together for retries. `REVISION_REQUIRED` sends the learner back to correct the same task in the course editor. Feedback history remains read-only. After each write, read back the relevant submission and scoped queue. Record the returned ID, decision and next action. One item passing cannot establish whole-course completion or mastery.

## Actual retest

For a new general-course retest, `RETEST_REQUIRED` records a decision. Feedback explains why and what comes next. It cannot create a question. Confirm the scoped `PUBLISH_RETEST` action, current parent, frozen context and pending `WAITING_RETEST_TASK` state before publication. If a task already exists, report its ID and state. Do not publish a second question. When authorized and supported, use `review.retest.publish` with `parent_submission_id`, `title`, `prompt`, `objective`, `idempotency_key` and optional `requirements`, `agent_reference`. See the [request example](../examples/retest-task.json). The question is immutable at publication. A changed second question is refused. Keep `agent_reference` out of learner feedback.

Verify the returned task and queue. The learner answers in the course editor using `retest_task_id`. Do not submit an answer or regrade the parent. Preserve existing unversioned history. For English original-item practice follow [English operations](english-operations.md).

## Safe course revision

Use [course maintenance](course-maintenance.md) for the full preview, policy, apply and readback contract. Historical submissions keep their frozen context. Determine the active round from the actual preview and readback.

## Plans, notes and workspace

`plan.edit`: plan_line_id, expected_version, idempotency_key, operation, values. UPDATE edits name/priority/status/focus_course_id; REORDER requires all course_ids; SCHEDULE needs course_id/date and optional start_time/end_time; RESCHEDULE and CANCEL_SCHEDULE reference schedule_id. Dates do not mark learning completed. `plan.schedule.list` reads arrangements.

`plan.notebook.search`: plan_line_id, query and optional course_id/lesson_id. `plan.notebook.export` returns UTF-8 Markdown; `course.source.read` returns read-only frozen study_session_id/lesson_id/optional block_id, never opens a new round.

`workspace.export`, `workspace.validate`, `workspace.restore` accept a backup path; restore also target_root. Restoration into a running workspace is refused by a cross-process lease. Default to a new directory; original directory is preserved. The desktop confirms switching only after tool-window save coordination. Do not treat SQLite online backup as a license to rename an active database.

## Uncertain outcomes

ENGINE_TIMEOUT/ENGINE_UNCONFIRMED/CONNECTION_FAILED means a write may have committed. Preserve the original payload/key and inputs. Read back or retry the exact same payload; never generate a fresh key to retry an uncertain write. ENGINE_BUSY explicitly means that request was not dispatched. IDEMPOTENCY_KEY_CONFLICT is a changed request; IDEMPOTENCY_UNVERIFIABLE is legacy history without a verifiable payload hash and requires readback, not false success. Historical branching returns SUBMISSION_BRANCH_CONFLICT. Resolve only with explicit authorization using submission.resolve-branch, parent_submission_id, child_submission_id and audit reason; no record is deleted.

For `INVALID_STATE_TRANSITION` refresh the submission and queue. For read-only, disk, lock, constraint or internal failures stop the affected writes. Report the diagnostic and next action, then recheck health after repair. A save can commit despite a timeout. Preserve local input, use UI retry or export if available and never promise that leaving without saving rolls back a transaction. A recovery cache is best effort. Without a replay-safe key and a confirmed outcome, reconcile before any new write.

## English and errors

Follow [English operations](english-operations.md) for frozen training, scoped mistakes and original-item retests, [remediation](english-remediation.md) for new supplemental material, and [focused practice](english-practice-v7.md) for listening assets or essay review. Discover each method independently.


## Legacy evidence-free restart (compatibility only)

For current replacement/reset use [course maintenance](course-maintenance.md), which permits existing answers with explicit authorization. The following is only the old call shape without reset_current_state, retained for compatibility; its empty-round guard must not be used to deny authorized maintenance.

1. `course.study.restart.preview` with study_session_id. Read can_restart, blocked_reasons, expected_version and expected_content_hash. It does not acquire a writer lease or close the round.
2. The desktop coordinates all editors; do not use CLI to bypass unsaved/uncertain input in open windows. A CLI actor cannot inspect unsubmitted editor memory, so request desktop confirmation rather than inferring safety from low reading percent.
3. `course.study.restart` uses study_session_id, expected_version, expected_content_hash and a stable idempotency_key. Include expected_training_version where required by the [English contract](english-operations.md). Any draft (including empty), answer-write receipt, submission or English training record blocks restart. A changed version/source rejects without ending the old round.
4. Success returns the new frozen round; the old has study_status ABANDONED, is_current=false, retained notes and immutable history. It does not mean passed or mastered. Late old writes are rejected.
5. Uncertain response: preserve/retry original payload and key. Do not create another round with a new key. No automatic restart/cleanup to make new course formatting visible.
