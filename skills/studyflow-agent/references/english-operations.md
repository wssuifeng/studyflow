# English operations

Check `engine_capabilities` for each method and its `kind` on the selected CLI. Use `system.schema` for request fields and `call --method <method> --file <absolute-request.json> --format json` for Engine calls. Authoring permission does not cover learner actions.

## Authoring versus learning

- Use [course packages](course-packages.md) for `/6` word and sentence drills. For new `/8` mixed practice in `english` mode and legacy `/7` in `general` mode, see [focused practice](english-practice-v7.md). When `content.practice_groups` is absent, check methods and matching samples. Preview reading and listening groups with `practice.author.preview`.
- For an existing round, read `course.study.get` within scope. `course.study.open` **writes** and accepts optional `plan_line_id` for actual course membership. Resuming uses the captured scope. A `scope_notice` does not migrate prior answers or errors. Interpret historical work against its frozen targets and checker.
- An update may refresh compatible material in an active round. Follow [course maintenance](course-maintenance.md) for preview and readback. Prefer `preserve` when supported. Stop on conflicts. `reset` requires explicit authorization.

## Training and retries

`course.english.get` returns input structure, original input and item state without answer targets. For training writes use `study_session_id`, controlled IDs, returned versions (`expected_version` or `expected_versions` where required) and stable idempotency keys. Never supply `matched=true`, fabricate a learner attempt or use the ordinary whole-course answer endpoint for English drills.

- Under `course.english`, `save/check/reveal/submit/navigate` cover drafts, local matching, assistance, whole-course confirmation and position. `course.english.request-review` serves supported disputes. Its presence does not create a new review option in the training UI.
- Group `save` and `confirm` under `practice.reading.*` or `practice.listening.*` are learner writes, as is `practice.essay.submit`. Keep them out of author preview.
- `course.english.retest-get`, `course.english.retest-save` and `course.english.retest-check` use a real `task_id`. Pass the latest returned `expected_version` for each save and final check. Original-item retests freeze the source and checker, retain parent/child history and are immutable once completed. Further practice needs a new task. Error-driven new sentences follow the [supplemental publication contract](english-remediation.md) on supported `/4` or `/5` packages.

On uncertain writes read back first. Reuse the original JSON and key only for the same request. On `VERSION_CONFLICT` reread and preserve local input. Never force an overwrite or purge and rebuild to bypass an active round.

## Bounded errors

1. `mistakes.notebooks` lists plan/domain notebook IDs without answers. Query `mistakes.summary` then `mistakes.list` with `notebook_id` or `plan_line_id` plus `domain` (`general` or `english`). Optional filters include `course_id`, ISO `since`/`until`, `archived` and, for English, `objective_id` and `view=training_errors|review_queue`.
2. Set `limit` to 1–100. Continue with the opaque `next_cursor` only for the identical scope. Restart pagination after filter changes.
3. Read `mistakes.context` only for selected identifiers. Keep the same scope, use the returned `expected_version` when available and bound the frozen question, attempts, feedback and original input with `limit` and `cursor`.

English `failed_attempts` and `failed_rounds` respect time filters. Unfiltered summary rounds count distinct rounds across the range. Do not sum item-rounds. List fields `lifetime_failed_attempts` and `lifetime_failed_rounds` retain lifetime counts. Agent-accepted mismatches remain in raw history and are excluded from `valid_error_evidence`.

For authorized manual review selection (`mistakes.english.review.select`) or a no-hint original-item retest (`mistakes.retest.request`), use the scoped identifier, returned version and stable key. Frequency alone never triggers selection. Repeating a request preserves an active task and replays a completed publication receipt. Logical archive uses `mistakes.archive.preview` and `mistakes.archive.apply` with explicit scope, inspected `preview_hash` and stable key. Active review tasks are protected and original evidence remains.

## Pronunciation and listening assets

`audio.dictionary.lookup` uses the frozen `study_session_id` and `exercise_id`, optional `word_index` and requested `accent=en-US|en-GB`. It checks target/reference visibility before returning a controlled pronunciation address. Provider failure need not block text training. A URL or `accent_verified=false` cannot establish audible playback or accent. The bounded process-local metadata cache offers no permanent offline audio.

Dictionary lookup cannot create [listening assets](english-practice-v7.md#course-audio). Check `content.speech_generation`, `speech.job.start`, `speech.job.preview` and `speech.asset.adopt` separately. TTS and adoption need explicit authorization. Verify configuration and playback independently.

## 训练交互与旧版兼容

### 词句训练（1.8.2 起，`/6`）

`/6` 继承 [/5 小节与本地解析](course-experience-v5.md)，新增 `sentence_parts` 和可不同词数的完整 `accepted_answers`。新即时训练只用 `local_exact`。历史 `agent` 数据仍可在原 `target` 和可接受答案范围内本地检查，保留已有待审和已通过答案。检查返回 `error_count`。默认连续两错或 `Ctrl+Semicolon` 显示解析，正确后隐藏。

- `Ctrl+Quote` 朗读整句，`Ctrl+Shift+Quote` 朗读当前词。默认进入项和检查后各朗读一次。听音可在作答前解析冻结目标，文本答案仍需通过或显式提示。听音不能证明已查看文字解析或已掌握。
- 所选词典口音失败，可在同一受控词典换另一口音试一次并告知用户，保留原偏好。两次失败再试本机英文声音即时朗读。可枚举声音不代表播放成功，遇到 `synthesis-failed` 等错误如实说明未播放。
- `Ctrl+Period` 暂跳或正确后下一项，`Ctrl+Comma` 上一项。词位齐全时 `Enter` 可从当前词检查，`Space` 仍移至下一词。自动保存期间可继续输入，切题前等待在途请求和最新输入确认。
- 整课确认前只读回查。若有空白、暂跳或未通过项，学习端先 `navigate` 到第一缺项，暂不 `submit`。服务端仍校验全课。明确返回 `COURSE_INCOMPLETE` 后允许退出，不按未知保存结果持续锁定。

### 旧版提示与词典元数据

1.8.1 的 `Ctrl+Quote` 和 `Ctrl+Semicolon` 分别显示当前词和整句提示，保留编辑器并记录辅助证据。快捷键避开笔记、IME 和重复按键。键音是独立的本地反馈，可由用户选用本地短音频。课程包和公共仓库不得包含第三方键音或私人路径。

旧版 lookup 即时返回发音地址和课程辅助信息，后台有界获取音标与释义，按词去重并短缓存失败。`metadata_status` 可为 `loading`、`ready`、`unavailable`、`deferred`、`not_requested`。后台失败不阻塞训练保存。不得把用户输入当标准答案展示。

1.8.5 的 `audio.dictionary.metadata` 兼容接口只读冻结项的逐词辅助信息，不播放音频、不等待服务商 HTTP。缺失音标允许留空，返回值不认证口音或整句转写。现行训练界面不自动调用该接口、轮询 IPA 或显示状态重试条。作者按[英语制课规则](english-course-authoring.md)核对音标、语境短义和词性，独立短语不预设后续句法角色。

### Legacy evidence-free restart (1.8.5)

The compatibility path uses `course.study.restart.preview` and `course.study.restart` without `reset_current_state`. Browsing alone may be eligible. Any saved input (even an empty draft), text reveal, check, completed training or uncertain write blocks abandonment. Pass the preview's `expected_training_version`, `expected_version` and `expected_content_hash` unchanged with the `study_session_id` and a stable idempotency key. Preview grants no restart permission. Follow the maintenance procedure above for current resets.
