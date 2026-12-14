# Structured course packages

On the selected CLI inspect `capabilities` for `content.course_package_schemas`, `content.learning_modes`, `content.schema_block_types` and the required `course_package_validate` or `course_package_import` command. Keep unsupported features in draft. Use legacy Markdown import only for applicable old content or clients.

## Choose a package

| Task | Schema and mode | Contract |
|---|---|---|
| New general course | Use a supported general schema. For sections or local references see [the `/5` example](../examples/course-package-v5.json) in `general` mode. For a basic course see [the `/1` example](../examples/course-package.json) with no mode field. | The `/5` sample uses a placeholder reference for `q1`. Replace it with a complete answer, reasoning and criteria before teaching. |
| New focused or mixed English practice | [studyflow.course-package/8](../examples/course-package-v8.json) with `course.learning_mode: "english"` | `READING_GROUP`, `LISTENING_GROUP` and `ESSAY` have their own fields. Only word and sentence drills use the `/6` `english` object. |
| Existing focused courses | [studyflow.course-package/7](../examples/course-package-v7.json) with `general` (default) | Keep legacy mode and history. Successful validation does not authorize migration. |
| English word and sentence drills | [studyflow.course-package/6](../examples/english-course-package-v6.json) with `english` | Extends `/5` with `sentence_parts` and complete `accepted_answers` that may vary in word count. New immediate checks use `local_exact`. `/2`–`/5` variants still require equal word counts. |

See [focused practice](english-practice-v7.md) for group fields, previews and adopted audio. If `content.practice_groups` is missing, verify each feature against methods, schema and a matching sample. Never downgrade a new mixed course to `/7` or change an existing course's mode in place.

## Workflow

1. Confirm the workspace and `doctor` result. Check the intended plan and course within scope. Create a missing plan only when authorized.
2. Prepare UTF-8 JSON using the appropriate sample. Keep private packages outside the public source repository. Exclude arbitrary media URLs, frontend layout, assessment results and lifecycle statuses.
3. `course validate-package --file <absolute-package.json> --format json` validates without creating a service, workspace, files or database. Check exit status, JSON, `ok`, `valid`, mode, title and counts. Review teaching and actual rendering separately. `course quality-check` supplies advisories only.
4. For an authorized new MAIN course, `course import-package --file <absolute-package.json> --format json` validates and registers the whole course in one transaction. Check exit status and JSON. Use [supplemental publication](english-remediation.md) for SUPPLEMENT courses.
5. Read back `course detail --id <returned-id>` and `plan detail --id <plan-id>`. Verify revision, order, blocks, question counts and plan linkage. Use `today` if relevant. `course study-open` writes learning state. Never open a round or create answers to check publication.

The importer writes immutable portable Markdown with structured metadata and a linear fallback under `content/course-packages/<package_id>/<content_hash>/` in the data workspace. Do not edit generated files.

## Replays and revisions

- Identical content and `package_id` return `created=false` and the existing course ID. Ordinary import rejects changed content under the same ID (`COURSE_PACKAGE_CONFLICT`) and an existing title (`COURSE_ALREADY_EXISTS`). Do not rename or duplicate a course to bypass these checks.
- `COURSE_PACKAGE_BUSY` means another publisher is active. Retry the same input after it finishes. Inspect uncertain outcomes before retrying. Never delete data or reset the workspace to resolve a conflict.
- For authorized in-place revisions follow [course maintenance](course-maintenance.md) for `course.update.preview` and `course.update.apply`. Prefer `preserve` when supported. Inspect the preview for conflicts and stop if blocked. Never switch to `reset` without explicit authorization.

A round captures content blocks and exercise references. Use preview and readback to check whether a compatible update refreshes the active round. Historical answers retain their original context. For notebook excerpts the service verifies the quotation against the frozen `source_study_id`, lesson ID and optional `source_block_id`. Never invent notes or infer mastery.

## Shape

- Required top-level fields are `schema`, `package_id`, `plan_line`, `course` and `lessons`. The [base sample](../examples/course-package.json) uses `schema: "studyflow.course-package/1"`. This general-only schema rejects `learning_mode` and English extensions.
- `course` requires `title`. Optional fields include `summary`, `subject` and `difficulty`. Summary belongs on the plan/path page.
- `lessons` contains 1–50 ordered objects with `id`, `title`, `blocks` and optional `exercises` for general courses. Each English lesson requires at least one exercise.
- IDs start with a lowercase letter and use lowercase letters, digits, underscores or hyphens, up to 64 characters. Lesson IDs are unique per course. Block and exercise IDs are unique within their lesson. Keep IDs stable for the same semantic content.
- `blocks` contains 1–80 objects per lesson with `id`, `type` and `title`. Unknown types and fields are rejected.
- `exercises` allows 0–100 per lesson and at most 500 per course. Each requires `id`, `title`, `prompt`. Optional fields include `requirements` and `type` (default `SHORT_ANSWER`, discover supported types). Use local exercise IDs in practice references. The importer maps them to registered exercises.
- Files are limited to 4 MiB. Missing references, duplicate JSON keys, uneven table rows, wrong field types and invalid versions reject the whole package.

| type | Additional fields | Teaching use |
|---|---|---|
| concept | `body` | Explain one coherent question using prose and rich text. |
| comparison | `columns: string[]`, `rows: string[][]` | Compare on shared dimensions with 2–6 columns and 1–50 rows. |
| steps | `items: [{title, body}]` | Ordered process, 1–20 steps. |
| example | `given`, `steps: [{title, body}]`, `conclusion` | Worked derivation with assumptions and reasoning. |
| callout | `body`, optional `tone: note / warning / tip` | A specific misconception, boundary or useful tip. |
| summary | `items: string[]` | 1–20 conclusions worth recalling. |
| practice | `exercise_ids: string[]` | Link to the existing same-round answer surface. |

Rich-text `body`, `given` and `conclusion` support Markdown fragments including code fences. HTML is sanitized. Titles, table cells and summary items are plain text. Do not supply CSS, SVG source, Vue templates, scripts, layout coordinates or fake interaction state.

## Authoring quality

Choose components for the learning task. Samples demonstrate fields and do not prescribe a layout. Keep essential reasoning visible and give meaningful constraints without revealing solutions in prompts or practice links. Keep timing, textbook page references, provenance and Agent instructions in external records. Follow [shared authoring](course-authoring.md), [presentation review](authoring-presentation.md#2-按理解任务展开概念) and [English authoring](english-course-authoring.md) for explanation order, prerequisite checks and independent practice.

## Compatible extensions

### `/2` English mode

`studyflow.course-package/2` adds optional `course.learning_mode` (default `general`). In an [English `/2` package](../examples/english-course-package.json) each exercise requires `english`. Apply the field rules for the selected schema. Do not add newer fields to old packages.

### `/3` Visible summary and folded detail

`studyflow.course-package/3` supports both modes and adds `details` to the seven base blocks. `/1` and `/2` reject it. See the [complete example](../examples/course-package-details.json).

```json
{"id":"binary-detail","type":"details","title":"位权为什么是二的幂","summary":"相邻两位的位权相差两倍。","body":"### 推导\n每一位只有 0 或 1，向高位进位后表示两个低位单位。"}
```

All five fields are required and nonempty. Limits are 200 characters for `title`, 3,000 for `summary` and 20,000 for `body`. No nested blocks or `default_open`. The UI starts closed with title and summary visible. Keep core definitions and exercise requirements outside folded details. Markdown fallback and export include all text. Concepts follow a linear layout by default. Use `comparison` for semantic comparisons.

### `/4` English progression

`studyflow.course-package/4` retains `/3` blocks and modes and introduces optional `english.progression` with required `chain_id` and `stage`. `/1`–`/3` reject it. Within each chain follow `vocabulary` → `chunk` → `pattern` → `variation` → `transfer`. A stage may repeat. Do not move backward within a chain.

### `/5` Sections and local references

`studyflow.course-package/5` retains the earlier modes and progression and adds controlled sections and `review_reference`. For field limits, reference versions, hint evidence and plan placement see [course experience](course-experience-v5.md).
