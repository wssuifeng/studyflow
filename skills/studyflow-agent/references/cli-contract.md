# StudyFlow Agent CLI Contract · Cumulative Compatibility Notes

This file includes historical compatibility sections from earlier Skill/app versions. Version labels below describe when a capability was introduced, not the latest installed build or a promise that it is available. The actual executable's `version`, `capabilities`, and `system.schema` are authoritative for each task.

## CLI versus desktop Engine boundary

StudyFlow exposes named CLI commands and Engine calls through the verified executable. Check `capabilities[].name` for the exact named command. For Engine calls confirm `engine_call` and match `engine_capabilities[].method` and `kind`. For example, `course detail --id <id> --format json` is a named command. `course.detail` is an Engine method used via `call --method course.detail --file <absolute-request.json> --format json`. Keep requests UTF-8 and follow each command's file boundary. Never treat a method name as a shell subcommand.

When needed, inspect `call --method system.schema --format json` under `methods[method]`. The schema can cover only a subset of advertised methods. Missing fields require command help or a matching current contract. Do not invent requests. An absent optional summary key alone cannot prove that a specific operation is unavailable. See [focused practice](english-practice-v7.md) for example checks.

## Invocation

Use [session entry](entry-workflow.md) to verify the received argv and explicit root. In command examples replace `studyflow` with that whole prefix. A CLI explicitly provided for a development task must stay separate from the installed session. A PowerShell example with `$cliArgv` already parsed and verified is shown below.

```powershell
$env:STUDYFLOW_WORKSPACE = $approvedDataRoot
$exe = $cliArgv[0]
$cliArgs = @($cliArgv | Select-Object -Skip 1)
& $exe @cliArgs version --format json
```

Use a process-local environment. Check the exit code, parse JSON, require `ok=true` and inspect the action result (`valid`, `blocked`, `can_apply` or equivalent). An advertised capability can still fail at runtime. Keep diagnostic codes and next actions, omit sensitive fields.

Use `--format json` for advertised automation commands. Some commands including `authoring-workspace` have their own syntax and return JSON without `--format`. Check their help. `init` has text-only output. Never run init on healthy existing data. Verify initialization with JSON doctor. Human-readable text is not a machine contract.

## Read-only discovery envelope

Read the common fields from each JSON response. Additional fields vary by command and installed version.

```json
{
  "ok": true,
  "protocol_version": "1.2",
  "workspace": {
    "root": "...",
    "exists": true
  },
  "database": {
    "driver": "sqlite",
    "managed_by_app": true,
    "status": "not_checked"
  },
  "capabilities": [],
  "next_action": "..."
}
```

`doctor` reports `healthy` and workspace diagnostics. Additional governance and database metadata vary by build. Do not include connection details in reports. Business writes require both `healthy=true` and `workspace.writable=true`. `governance_ready=false` can be normal for app-data.

`version` reports `app_version`. The native build additionally reports `runtime: "rust"`. The doctor response describes current filesystem and database availability.

`capabilities` reports a list of capability objects:

```json
{"name": "assignment_queue", "command": "studyflow assignment queue --format json", "kind": "read"}
```

For `today` use the current date or `--date YYYY-MM-DD` when supported. `status` is a legacy alias. The `today` response can include `date`, `primary_task`, `current_course`, `courses`, `tasks`, and `queue_counts`.

## Queue contract

Prefer the [scoped summary and context](closed-loop-contract.md) for routine navigation. The following legacy full-data form may include learner answers. Request it only when necessary and authorized.

```text
studyflow assignment queue --full --format json
```

Returns `waiting_review`, `needs_revision`, `waiting_retest`, and `items`. Each item includes at least:

- `id`
- `kind`, `label`, `status`
- `exercise_id`, `exercise_title`
- `course_id`, `course_title`
- `lesson_id`, `lesson_title`, `markdown_path`
- `plan_line_id`, `plan_line`
- `parent_submission_id`, `attempt_number`, `attempt_kind`
- `source`, `answer_text`, `review_count`, `context`
- `next_action`

Queue contains only leaf submissions. When a correction or retest child exists, the parent is not returned again.

## Review contract

```text
studyflow review write \
  --submission <id> \
  --summary <short-summary> \
  --file <review-markdown> \
  --decision PASSED|REVISION_REQUIRED|RETEST_REQUIRED \
  --next-action <next-step> \
  --idempotency-key <stable-key> \
  --format json
```

Successful output contains `review_id`, `submission_id`, `decision`, `next_action`, and `needs_revision`. A review is accepted only for a currently `WAITING_REVIEW` submission. Reusing an idempotency key with changed content returns `IDEMPOTENCY_KEY_CONFLICT`.

## Legacy follow-up submission contract

These are answer writes, separate from [retest publication](closed-loop-contract.md#actual-retest). Only use them for explicitly authorized handling of supplied answers or authorized isolated tests under the applicable protocol. The following `submission retest` form is for legacy attempts only. Its `--parent` argument cannot carry a modern `retest_task_id`. For a published task the learner uses the course editor with that ID. Never generate learner evidence or bypass a required task ID.

```text
studyflow submission revise --parent <id> --file <answer.md> --format json
studyflow submission retest --parent <id> --file <answer.md> --format json
```

The output contains a new `submission_id`, its `parent_submission_id`, `attempt_number`, `attempt_kind`, `status`, `source`, and `next_action`. CLI-created follow-ups use source `AGENT_CLI`; parent records remain immutable. Reusing an idempotency key with a different parent, attempt type, or answer returns `IDEMPOTENCY_KEY_CONFLICT`.

## Legacy Markdown course import

Use only for existing Markdown lessons or a specifically requested compatible route. New structured courses follow [course packages](course-packages.md). Check the installed command help for legacy syntax and obtain authorization before creating a missing plan.

```text
studyflow plan list --format json
studyflow plan create --name "计划名称" --format json
studyflow course import --file <lesson.md> --format json
```

Course Markdown requires `course`, `lesson`, and `plan_line` Front Matter. The source file is not rewritten by import. Import `--file` is a filesystem path relative to the CLI process working directory; pass an absolute workspace-contained path if the process runs from a separate source checkout. Do not confuse it with `document read --path`, which is workspace-relative.

Keep ordered lessons in one course with the same plan and distinct titles. Include `exercises` for practice. Keep scheduling, provenance and Agent instructions out of the learner body. Check plan linkage, order, `knowledge_total`, `exercise_total` and requested scheduling by readback. Reimporting a registered path cannot append exercises. Use [course maintenance](course-maintenance.md) for supported revisions.


## Workspace export/import contract (S4)

Export only to an authorized backup location outside the collaboration records. Restoration is a separate authorized operation. Before import verify the archive, intended target and [workspace lease](closed-loop-contract.md#plans-notes-and-workspace). Select the target explicitly for that restore process. Never change roots during routine discovery.

```text
studyflow workspace export --output <backup.zip> --format json
studyflow workspace import --file <backup.zip> --target <explicitly-approved-target> --format json
```

`workspace export` returns a JSON result containing the archive path, workspace root, schema revision, database metadata and declared Markdown file count. Check the manifest for `database/studyflow.db`, declared Markdown members and any packaged audio assets supported by this version. Verify the assets needed for restoration.

`workspace import` validates the manifest format, schema revision, safe relative paths, archive member set, database size/SHA-256 and Markdown size/SHA-256 before atomically switching the target. If the target already exists, the prior directory is retained under a generated backup name; failed validation must not replace the original target.

Agents must:

1. never copy or edit `.studyflow/studyflow.db` directly;
2. import into a new or explicitly selected workspace directory;
3. after an authorized restore, repeat [entry checks](entry-workflow.md) for the approved target in a separate process;
4. run a read-only command such as `today` before writing new state;
5. never place database passwords in commands, manifests or reports.

This contract currently covers the managed SQLite/Markdown desktop workspace, not formal MySQL production backup/restore.

## Exit and error behavior

- Exit code `0` means the command completed and stdout must parse as JSON when `--format json` is used.
- Check both output streams on nonzero exit. Common errors include `ok: false`, `error_code`, `message` and `next_action`. Native authoring tools can return nested `error.code` and `error.message`.
- Never treat a non-empty stdout or a human-readable message as success.
- Never expose, copy, or log database passwords.

## Shared detail commands (S1)

```text
studyflow plan detail --id <plan-id> --format json
studyflow course detail --id <course-id> --format json
studyflow submission get --id <submission-id> --format json
studyflow document read --path <workspace-relative.md> --format json
```

Course detail returns ordered `lessons`, separate reading `progress` and exercise `latest_submission` / `draft`. Submission get returns a `submission` object with the original answer, context, parent/children, reviews and next action. Neither read command mutates an answer or infers mastery. Document read rejects absolute paths, parent traversal, out-of-workspace real paths and non-Markdown files.


## Whole-course answers (app 1.3.0)

CLI `course answers get/save/submit` correspond to Engine `course.answers.get`, `course.answers.draft.save`, `course.answers.submit`; they are different syntaxes. See [batch contract](course-answers.md) for payload and retry rules. UI writes are course-level; review queues/history remain per exercise.


## Study rounds (additive capability)

Inspection uses `course study-detail` for an existing ID. Opening or resuming writes state and requires authorization. The legacy `--new-version` path requires a closed round. `course study-open --id <id> --idempotency-key <key> [--new-version] --format json` returns `study` (id, revision, content_hash, progress_version, source_changed), frozen lessons and derived course status. `course study-detail --study-id <id> --format json` is read-only. Current course answer writes accept `study_session_id` inside the JSON object. Queue items include frozen `study_context` or explicit `LEGACY_UNVERSIONED`; `batches` reports course submission grouping and reviewed counts. Read available capabilities before using these methods on older installations.


## Personal notes and write diagnostics (app 1.4.0)

CLI `course notes-get/notes-save` correspond to Engine `course.notes.get/save`; syntax is different. See [notes contract](study-notes.md) for per-round ownership, text files, versions and replay. Private notes never create review work.

Doctor includes actual filesystem/database write probes. Safe failure codes include `DATABASE_READ_ONLY`, `WORKSPACE_READ_ONLY`, `DATABASE_LOCKED`, `DATABASE_CONSTRAINT_ERROR`, `DATABASE_DISK_FULL` and `WORKSPACE_DISK_FULL`. A diagnostic ID locates safe logs; if logs cannot be written, `diagnostic_unavailable` explains that limitation without disclosing SQL/answers. An uncertain write uses its original request key after recovery.

## Continuous plan notebook (1.5.0)

Additive CLI commands: `plan notebook-get --id` and `plan notebook-save --id --file --expected-version --idempotency-key`. Discover first and read [the notebook contract](plan-notebooks.md) only for an authorized note task. JSON block lists replace under optimistic version control; they do not submit answers or start a course round.

## Structured packages (Core/app 1.6.0)

`course validate-package` is side-effect-free; `course import-package` registers a complete validated course in one transaction. See [course package contract](course-packages.md) for limits, replay and component fields. `course detail` and frozen study details include optional `content_blocks`; legacy clients may use `rendered_html`. Physical deletion has a separate [destructive maintenance procedure](course-maintenance.md). Never use it to publish a revision.

## Notebook format 2

Discover `plan_notebook_read/apply`. `plan notebook-read` is paged and range/ID-addressed; `plan notebook-apply` accepts atomic operations with CAS/immutable sources. See [plan-notebooks.md](plan-notebooks.md). The earlier `notebook-save` section describes format1 compatibility only; it cannot overwrite a format2 notebook.


## Read-only workspace discovery boundary

Read queries must not initialize a database, create workspace directories, take a write lease or migrate a schema. On a missing database, expect `WORKSPACE_NOT_INITIALIZED` and confirm the intended data root; do not fix a path problem by running `init` in an arbitrary cwd. Existing incompatible schemas return `SCHEMA_UPGRADE_REQUIRED` or `NEWER_SCHEMA_UNSUPPORTED` without modification. `version/capabilities/system.schema` remain available before initialization. `doctor` may perform its documented bounded temporary writability probe, but does not initialize a database; a healthy read is not proof that a later write can succeed.

This boundary applies to direct CLI read commands and `call` read capabilities. Explicit `init` and the desktop's controlled first-start path remain write operations. Confirm the actual installed build: changing a repository Skill or building a candidate CLI does not update an existing installation.
