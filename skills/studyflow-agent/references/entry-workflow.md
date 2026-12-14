# 首次进入与会话恢复

从软件复制的接入信息进入。顺序为安装版 Skill → 三项预检 → 协作区恢复 → 具体任务。启动信息只提供定位和参数，业务规则按[安装入口](../SKILL.md#task-routing)分流。

## 1. 锁定运行位置

- 使用本次接入信息中的安装版 `SKILL.md`、CLI 绝对路径、完整 `cli_argv` 和明确的数据根。保留参数的顺序与边界，按数组启动进程，不拼接命令字符串，不重复追加可执行文件。命令示例中的 `studyflow` 代表这个调用前缀。
- 消息若有 Markdown 转义，先还原显示文本再解析 JSON。首个参数应与明确的 CLI 绝对路径一致。若有歧义，用已获准且可确定的可执行文件和显式根核对 `call --method system.installation --format json`，不能凭猜测改路径。没有可靠入口时报告缺项，请用户重新复制软件接入信息。不要搜索 PATH、公共 Skill、其他磁盘或候选数据目录。
- 只在本次进程及其子进程设置 `STUDYFLOW_WORKSPACE`，不使用 `setx`。安装目录存放 CLI 与 Skill。课程、学习及批改数据只经 CLI 访问。作者档案和治理文件留在获授权资料区。个别命令要求根内输入时，仅按该契约传入必要的文件。禁止根据当前目录或历史摘要猜测数据根。

## 2. 只做三项预检

依次在原调用前缀后追加 `version --format json`、`capabilities --format json`、`doctor --format json`。每项检查退出码为 0、stdout 可解析为 JSON、`ok=true`，并核对绝对 `workspace.root` 与指定数据根一致。按系统路径规则比较，不能只比较末级目录。路径不符立即停止该根上的业务操作，报告期望与实测值，不切换数据根。

记录 `app_version`、`protocol_version`、`healthy` 和 `workspace.writable`。写入 StudyFlow 业务数据要求后两项均为 true。只读、缺字段或探针失败时保留诊断，按 [Windows 诊断](windows-cli-runtime.md)处理，禁止自行初始化、提权或绕锁。`workspace.governance_root` 不用于定位协作区，`governance_ready=false` 单独出现不阻断业务。

完整接入信息无需重复发现。仅在定位有疑点、用户要求核对安装或环境发生变化时查 `system.installation`。它的 `workspace` 是路径字符串，另核对 `skill_path`、`cli_argv`、`agent_ready`、`agent_workspace_entry_status` 和 `agent_workspace_entry_path`。与明确配置冲突时报告差异，不自动改用另一份副本。程序、数据根或运行状态变化后重新预检。

## 3. 恢复协作区

- `found` 直接读取给定的 `AGENTS.md`，以其目录为协作根。入口失效或不可读时报告具体路径，保留已有文件和指针，不另建空库冒充恢复成功。
- 若状态表明入口不可用，先报告实际状态与原因。明确缺失或未提供协作入口时，依次使用用户明确指定的协作根、`~/.studyflow-agent/workspace.json` 中的有效指针。只读咨询无须建目录。确需首次建档且已获授权时，按[工作区结构](workspace-structure.md)在指定资料父目录或用户主目录下建专用 `StudyFlow-Agent-Workspace`，补缺并登记指针，不覆盖历史，不在数据根、安装目录或源码仓库建档。
- 按该项目 `AGENTS.md` 读 `INDEX.md`、`state/current.md`、`state/goals.md`、`state/decisions.md`、当前阶段、活动计划、最近会话和与任务相关的最近学习与批改记录。阶段目标及队列以项目指定的阶段文件为准。任务资料根另按用户给出的说明、索引及任务指针读取，不递归扫历史或相邻目录。
- 可变的软件状态以本轮 CLI 回执为准。只在任务需要时读取 `today`、计划、课程、学习证据或队列。查看进度不新开学习轮。用于规划或制课的学习事实按[工作区结构](workspace-structure.md)登记最小证据，不复制作答正文或私人笔记。

## 4. 进入已选任务

简报核验结果、协作区现状和必要缺口。有具体任务时直接说明将做的事项，按[任务路由](../SKILL.md#task-routing)执行，沿用有效授权。没有明确任务时才列菜单。不要打印全量能力或提前读取所有专项文档。

- 按本次 `capabilities` 回执核对命名命令的 `capabilities[].name` 和 Engine 方法的 `engine_capabilities[].method`。字段和请求格式按需核对 `system.schema` 和命令帮助，详见 [CLI 契约](cli-contract.md)。
- 制课时核对同一 CLI 返回的 `authoring_workspace_query`、`authoring_workspace_coverage`、`authoring_workspace_audit`、`authoring_workspace_select`、`authoring_workspace_link` 和 `course_quality_check`。复用本轮有效 JSON，无需重复跑同一检查。发现缺失报告 CLI 版本及具体能力名。受影响的动作按专项允许的人工路径处理或停在草稿，未运行的工具不记通过。
- 作者命令一律显式传 `authoring-workspace --root <获授权作者资料根>`。`query/coverage/audit` 只读，`select/link` 写作者资料。该根可由授权指定为协作根或其子目录，也可为另一处资料目录，不从数据根推导。`course quality-check` 单独接收候选包和可选回执，不套用 `--root`。核对能力不等于执行所有工具。

## 菜单

只列出CLI和工作区都能支持的事项；能力缺失要标注，不编造操作：

1. **继续计划课程编写/修订**：从活动计划定位下一课、对应目标与已登记参考，先做草稿和审核，再按授权发布。
2. **编写或调整学习计划**：依据用户目标、有限阶段、已存学习证据和参考资料更新计划；目标变化需用户定义/确认。
3. **查看学习进度或批改记录**：有对应能力时读取指定范围；处理批改必须针对真实提交并获得用户明确要求，不能代学习者作答。
4. **新增/调整学习目标**：记录目标原文、日期、可观察完成条件和依据；不把“学过/无错题”推断为掌握。
5. **登记或使用参考资料**：保存用户提供的原件或稳定来源信息，记录本次实际阅读范围和用途。

菜单末尾可询问：“这次想先做哪一项？是否有新的参考资料需要加入（可给文件或来源路径）？”用户已经指定任务时不再重复询问。

## 收尾与状态回写

有实质进展时更新`state/current.md`、`INDEX.md`和一条session记录；新建/更改目标、计划、参考使用、课程发布、学习读取或批改时，同时更新其专属登记/回执文件。状态摘要保持短，详细证据进入对应记录。只读咨询且没有新增事实或决定时不必造日报。

任务状态分别标注草稿、已结构校验、内容已审核、真实呈现已检查、CLI已发布、学习记录已回读、批改已回执、用户已验收。任一状态不得替代其他状态。细节见[工作区结构与记录规范](workspace-structure.md)。
