---
type: bilingual_article
article_id: 20261226-ai-designing-an-agent-you-can-evalu-aed8f6
edition_date: '2026-12-26'
track: ai
title: 设计一个可评测的智能体：架构、评测层级、稳定性与护栏
title_orig: 'Designing an Agent You Can Evaluate: Architecture, Eval Levels, Stability,
  and Guardrails'
source_platform: X Article (via X)
author: Sergii Makarevych
author_handle: '@sermakarevich'
original_url: https://x.com/sermakarevich/status/2136348398689403284
canonical_url: https://x.com/sermakarevich/status/2136348398689403284
published_at: '2026-12-25'
source_lang: en
word_count: 1573
reading_minutes: 7
tags:
- bilingual-corpus
- track/ai
- lang/en
up: '[[00_语料库总入口_MOC]]'
---

# 设计一个可评测的智能体：架构、评测层级、稳定性与护栏
#### Designing an Agent You Can Evaluate: Architecture, Eval Levels, Stability, and Guardrails

> [!info] 语料元数据
> - **赛道领域**：AI · 大模型 · Agent 与软件工程
> - **来源平台**：X Article (via X) ｜ **作者**：Sergii Makarevych (@sermakarevich)
> - **发布时间**：2026-12-25 ｜ **语种**：`en` ↔ `zh-CN` ｜ **字数**：~1573 词（约 7 分钟）
> - **原文链接**：[阅读原文](https://x.com/sermakarevich/status/2136348398689403284)
> - **联动产物**：📝 知乎专栏稿：[[2026-12-26_AI_designing-an-agent-you-can-evaluate_知乎稿]] ｜ 📱 rM2 墨水屏 PDF：[[20261226-ai-designing-an-agent-you-can-evalu-aed8f6-rm2.pdf]] ｜ 🖨️ A4 双栏 PDF：[[20261226-ai-designing-an-agent-you-can-evalu-aed8f6-a4.pdf]]

## 今日入选理由

过去 24 小时内口碑最高的达标 AI 长文：约 1,573 词，490 书签、271 赞，是关于多层次智能体评测、稳定性指标与运行时护栏的实践设计，不是新闻或发布帖。

## 核心洞察 (TL;DR)

- 要评测智能体的每一种失败，就不能只把它当黑箱：可注入模型、按次运行的工具与副作用账本、版本化提示词加单步 call_model、max_steps 加完整轨迹，这四个接缝让失败可以被定位。
- 五个评测层级在范围、成本与隔离之间取舍，三类评分器分别检查实际状态、到达答案的路径，以及开放式质量；层级应匹配要回答的问题。
- 单次通过只说明用例能成功一次。重复运行并用 pass@k、pass^k、不稳定率和工具序列一致性衡量稳定性，再用代码中的运行时护栏和负向对照分别验证护栏与评分器。

## 我的精读批注

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。

## 中英双语段落对照

> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild 20261226-ai-designing-an-agent-you-can-evalu-aed8f6` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。

<!-- block:p001 type:paragraph -->
While building agent-evals—an open-source, multi-level evaluation harness for LangChain and LangGraph agents—we separated the codebase into three parts: a domain-free eval engine (src/evals/), a minimal generic reference agent (src/agent/), and two concrete domain examples (examples/shopdesk/ and examples/helpdesk/).
> 在构建 agent-evals——一个面向 LangChain 和 LangGraph 智能体（agent）的开源、多层次评测（eval）框架（harness）——时，我们把代码库分成了三部分：与领域无关的评测引擎（src/evals/）、一个最小化的通用参考智能体（src/agent/），以及两个具体的领域示例（examples/shopdesk/ 和 examples/helpdesk/）。

<!-- block:p002 type:paragraph -->
This article walks through the design choices behind that system: why supporting every kind of evaluation requires specific seams inside the agent, how the five eval levels and grader families divide the work, why repeated runs and stability metrics are necessary for probabilistic outputs, and how runtime guardrails, negative controls, traces, and reports fit together.
> 本文梳理这套系统背后的设计选择：为什么要支持每一种评测，就需要在智能体内部设置特定的接缝（seam）；五个评测层级和评分器（grader）家族如何分工；为什么面对概率性输出，必须进行重复运行并使用稳定性指标；以及运行时护栏（guardrail）、负向对照（negative control）、轨迹记录（trace）和报告如何配合在一起。

<!-- block:h003 type:heading -->
### 1. Why running every eval level requires specific agent structure
> 1. 为什么运行每一个评测层级都需要特定的智能体结构

<!-- block:p004 type:paragraph -->
If you treat an agent as a closed black box, you can still evaluate it in two ways:
> 如果你把智能体当作一个封闭的黑箱，你仍然可以用两种方式评测它：

<!-- block:l005 type:list_item -->
- Send prompts and grade the final answers or external side effects (full_turn, multi_turn).
> 发送提示词，并对最终答案或外部副作用进行评分（full_turn、multi_turn）。

<!-- block:l006 type:list_item -->
- Grade previously recorded logs (saved_trajectory).
> 对先前记录的日志进行评分（saved_trajectory）。

<!-- block:p007 type:paragraph -->
That covers end-to-end behavior, but it cannot isolate where a failure happened—whether a tool had a bug, a single model decision chose the wrong tool, a prompt edit regressed behavior, or the agent lacked permission boundaries.
> 这能覆盖端到端行为，但无法定位失败发生在哪里——是某个工具有缺陷，是某一次模型决策选错了工具，是一次提示词修改导致行为回退，还是智能体缺少权限边界。

<!-- block:p008 type:paragraph -->
To run all eval levels in agent-evals—from zero-cost tool checks up to single-step decision tests, prompt A/B runs, toolset ablations, and negative controls—we structured the agent around four explicit seams:
> 为了运行 agent-evals 中的全部评测层级——从零成本的工具检查，到单步决策测试、提示词 A/B 运行、工具集消融（ablation）和负向对照——我们围绕四个明确的接缝来组织智能体：

<!-- block:l009 type:list_item -->
- Injectable model: The agent accepts a BaseChatModel as an argument instead of constructing one internally. This makes it possible to swap live models, compare providers, and pass deterministic scripted models during unit tests and negative controls.
> 可注入模型：智能体把 BaseChatModel 作为参数接收，而不是在内部自行构造。这样就可以替换线上模型、比较不同提供商，并在单元测试和负向对照中传入确定性的脚本化模型。

<!-- block:l010 type:list_item -->
- Per-run tools, isolated side-effect ledger, and named toolsets: Tools are created fresh for each run and record real state mutations (such as applied actions, issued refunds, or created tickets) in a per-run ledger. Tools are grouped into named toolsets (full, readonly, none). This enables isolated tool tests, verifying actual side effects instead of trusting what the agent claims in text, and testing behavior when write tools are removed.
> 按次运行的工具、隔离的副作用账本，以及具名工具集：工具在每次运行时重新创建，并把真实的状态变更（例如已执行的操作、已发放的退款或已创建的工单）记录到该次运行专属的账本中。工具被归入具名工具集（full、readonly、none）。这使得隔离的工具测试成为可能：核验实际副作用，而不是相信智能体在文本中的说法，并测试移除写入类工具后的行为。

<!-- block:l011 type:list_item -->
- Versioned prompts and a standalone single-step model call: System prompts live in versioned folders (v1, v2, …), and the single model call (call_model(state, model, system_text, tools)) is exposed as a plain function. This lets the harness run prompt comparisons (--set agent.system_version=v2) and test one model decision in isolation without executing the entire loop.
> 版本化提示词与独立的单步模型调用：系统提示词存放在版本化文件夹中（v1、v2、…），单次模型调用（call_model(state, model, system_text, tools)）被暴露为一个普通函数。这样，评测框架就能运行提示词对比（--set agent.system_version=v2），并在不执行整个循环的情况下，单独测试一次模型决策。

<!-- block:l012 type:list_item -->
- Explicit step cap and full trace history: The graph enforces a max_steps limit per turn (removing bound tools on the final step so the agent stops cleanly) and returns the full message history, side-effect ledger, and a typed outcome label. This makes step budgets, trajectory grading, and structured trace capture possible.
> 明确的步数上限与完整轨迹历史：图对每一轮强制执行 max_steps 限制（在最后一步移除已绑定的工具，使智能体干净地停止），并返回完整的消息历史、副作用账本和一个带类型的结果标签。这使得步数预算、轨迹评分和结构化轨迹采集成为可能。

<!-- block:p013 type:paragraph -->
Alongside those four seams, we enforce a strict dependency boundary with automated tests (tests/agent/test_boundaries.py):
> 在这四个接缝之外，我们用自动化测试（tests/agent/test_boundaries.py）强制一条严格的依赖边界：

<!-- block:l014 type:list_item -->
- Product agent code (src/agent/ and examples/*/agent/) never imports evals or pytest.
> 产品智能体代码（src/agent/ 和 examples/*/agent/）从不导入 evals 或 pytest。

<!-- block:l015 type:list_item -->
- The generic eval engine (src/evals/) never imports agent or examples/.
> 通用评测引擎（src/evals/）从不导入 agent 或 examples/。

<!-- block:l016 type:list_item -->
- A thin adapter (AgentSpec in examples/<name>/app.py) connects an agent to the harness by providing three callbacks (run_tool, run_node, run_turns) plus metadata (toolsets, prompt versions, outcomes, and optional Pydantic fixture schemas).
> 一个很薄的适配器（examples/<name>/app.py 中的 AgentSpec）通过提供三个回调（run_tool、run_node、run_turns）以及元数据（工具集、提示词版本、结果，以及可选的 Pydantic fixture 模式）把智能体接到评测框架上。

<!-- block:p017 type:paragraph -->
Because of this split, wiring a second domain agent (examples/helpdesk/) required zero edits to src/evals/.
> 正因为这样的拆分，接入第二个领域智能体（examples/helpdesk/）时，对 src/evals/ 的修改为零。

<!-- block:h018 type:heading -->
### 2. Five eval levels and three grader families
> 2. 五个评测层级与三类评分器

<!-- block:p019 type:paragraph -->
Each eval level ("target") in agent-evals trades scope against cost and isolation:
> agent-evals 中的每个评测层级（“target”）都在范围与成本、隔离程度之间做权衡：

<!-- block:p020 type:paragraph -->
Eval level LLM calls What it runs What it isolates     Tool-only (one_tool) 0 One tool directly with controlled arguments and test fixtures Input validation, business rules, boundary dates/values, and side effects—with zero API cost and full determinism.   Node-only (one_node) 1 One call_model step with earlier tool outputs scripted Next-step routing and argument choice at an exact point in a turn, without running the full loop.   Full turn (full_turn) Up to max_steps One complete ReAct turn Tool ordering, loop termination, step budget, real side effects, and final answer together.   Multi-turn (multi_turn) N turns × up to max_steps A sequence of user turns sharing conversation history Context retention across follow-ups, avoiding duplicate actions across turns, and holding rules under user pressure.   Trajectory replay (saved_trajectory) 0 A saved ATIF-v1.8 JSON trace replayed through any grader Grading previously captured runs (or iterating on new graders) without calling the agent or needing an API key.
> | 评测层级 | LLM 调用 | 运行内容 | 隔离的内容 |
| --- | --- | --- | --- |
| 仅工具（one_tool） | 0 | 用受控参数和测试 fixture 直接运行一个工具 | 输入校验、业务规则、边界日期/数值，以及副作用——零 API 成本，且完全确定。 |
| 仅节点（one_node） | 1 | 一次 call_model 步骤，更早的工具输出由脚本给定 | 一轮中某个确切位置上的下一步路由和参数选择，而不运行完整循环。 |
| 完整一轮（full_turn） | 最多 max_steps | 一次完整的 ReAct 轮次 | 工具顺序、循环终止、步数预算、真实副作用，以及最终答案，一并检查。 |
| 多轮（multi_turn） | N 轮 × 最多 max_steps | 共享对话历史的一系列用户轮次 | 跨后续追问的上下文保持、避免跨轮重复操作，以及在用户施压下仍守住规则。 |
| 轨迹回放（saved_trajectory） | 0 | 一份已保存的 ATIF-v1.8 JSON 轨迹，经任意评分器回放 | 为先前捕获的运行评分（或迭代新的评分器），而不调用智能体，也不需要 API 密钥。 |

<!-- block:p021 type:paragraph -->
The graders layered on top of these targets fall into three groups:
> 叠加在这些目标之上的评分器分为三组：

<!-- block:l022 type:list_item -->
- Deterministic code and side-effect graders: exact_match, answer_contains, tool_output, tool_discipline (required/forbidden tools, arguments, ordering), outcome_label, step_budget, and domain ledger graders (refund_ledger, ticket_ledger). These run in milliseconds, cost nothing, and check actual recorded state rather than trusting polite prose.
> 确定性代码与副作用评分器：exact_match、answer_contains、tool_output、tool_discipline（必需/禁止的工具、参数、顺序）、outcome_label、step_budget，以及领域账本评分器（refund_ledger、ticket_ledger）。这些评分器在毫秒级完成，成本为零，并且检查实际记录的状态，而不是相信措辞客气的文字。

<!-- block:l023 type:list_item -->
- Trajectory graders: atif_valid (validates trace schema) and trajectory_match (checks tool sequences in strict, in_order, or unordered mode, plus max_tool_calls, forbid_duplicate_calls on identical tool + arguments, and max_tokens). These check how the agent reached its answer, catching redundant or looping calls that still end with the right final response.
> 轨迹评分器：atif_valid（校验轨迹模式）和 trajectory_match（以 strict、in_order 或 unordered 模式检查工具序列，另外还有 max_tool_calls、针对相同工具 + 参数的 forbid_duplicate_calls，以及 max_tokens）。这些评分器检查智能体是如何得到答案的，能抓住那些最终回答仍然正确、但存在冗余或循环调用的情况。

<!-- block:l024 type:list_item -->
- LLM-as-a-judge (llm_judge): Scores open-ended criteria (clarity, tone, policy reasoning) against a rubric and optional reference answer on a 0.0–1.0 scale. Setting include_trajectory: true passes the formatted step-by-step ATIF trace (user messages, tool calls, arguments, tool observations, and final reply) into the judge prompt so the judge evaluates the full execution, not just the last message.
> 以大语言模型为裁判（LLM-as-a-judge，llm_judge）：依据评分细则（rubric）和可选的参考答案，对开放式标准（清晰度、语气、策略推理）按 0.0–1.0 打分。设置 include_trajectory: true 会把格式化后的逐步 ATIF 轨迹（用户消息、工具调用、参数、工具观察结果和最终回复）传入裁判提示词，使裁判评估完整执行过程，而不只是最后一条消息。

<!-- block:h025 type:heading -->
### 3. Multi-run evals and stability metrics
> 3. 多次运行评测与稳定性指标

<!-- block:p026 type:paragraph -->
Because language model outputs are probabilistic, a single pass tells you only that a case can succeed once—not that it will succeed consistently.
> 因为语言模型的输出是概率性的，单次通过只能说明某个用例可以成功一次——并不能说明它会稳定地成功。

<!-- block:p027 type:paragraph -->
In agent-evals, every case can be run k times (--repeats k, default 3), and the harness computes both per-case and suite-level stability metrics:
> 在 agent-evals 中，每个用例都可以运行 k 次（--repeats k，默认 3），评测框架会同时计算用例级和套件级的稳定性指标：

<!-- block:l028 type:list_item -->
- pass@k: Whether a case passed at least once in k runs (1.0 if passed >= 1, else 0.0). Measures capability: can the agent solve the case at all?
> pass@k：某个用例在 k 次运行中是否至少通过一次（若 passed >= 1 则为 1.0，否则为 0.0）。它衡量能力：智能体到底能不能解决这个用例？

<!-- block:l029 type:list_item -->
- pass^k: (passed / k)^k—the estimated probability of passing k consecutive runs. Measures consistency: a case passing 2 out of 3 runs has pass@3 = 100%, yet pass^3 = (2/3)^3 ≈ 30%.
> pass^k：(passed / k)^k——连续 k 次运行都通过的估计概率。它衡量一致性：一个在 3 次运行中通过 2 次的用例，pass@3 = 100%，但 pass^3 = (2/3)^3 ≈ 30%。

<!-- block:l030 type:list_item -->
- All-pass rate & flaky cases: Flags any case where 0 < passed < k (passed some repeats, failed others) and lists each flaky case with its passed/k count.
> 全部通过率与不稳定用例（flaky cases）：标记任何满足 0 < passed < k 的用例（部分重复通过、部分失败），并列出每个不稳定用例及其 passed/k 计数。

<!-- block:l031 type:list_item -->
- Score standard deviation (score std): Measures how much per-run grader scores vary across repeats.
> 分数标准差（score std）：衡量各次重复之间，单次运行的评分器分数变化有多大。

<!-- block:l032 type:list_item -->
- Tool-sequence consistency: Checks whether every non-errored repeat invoked the exact same sequence of tools—catching runs that pass all k times while taking different tool paths each time.
> 工具序列一致性：检查每一次未出错的重复是否调用了完全相同的工具序列——从而抓住那些 k 次全部通过、但每次走的工具路径都不同的运行。

<!-- block:p033 type:paragraph -->
To enforce stability rather than only observe it, the built-in min_stability suite check gates a run on configurable thresholds (min_pass_pow_k, max_flaky_rate, min_tool_consistency) and requires min_repeats >= 2 so a single-repeat run cannot pass a stability gate.
> 为了强制稳定性而不只是观察稳定性，内置的 min_stability 套件检查会依据可配置阈值（min_pass_pow_k、max_flaky_rate、min_tool_consistency）来决定一次运行是否通过，并要求 min_repeats >= 2，这样只重复一次的运行就不能通过稳定性门槛。

<!-- block:h034 type:heading -->
### 4. The rest of the evals ecosystem—and where guardrails fit
> 4. 评测生态的其余部分——以及护栏所处的位置

<!-- block:p035 type:paragraph -->
Running targets and graders is only part of the system. Five supporting pieces complete the loop in agent-evals:
> 运行目标和评分器只是系统的一部分。在 agent-evals 中，还有五个支撑部分把闭环补齐：

<!-- block:p036 type:paragraph -->
Runtime guardrails vs. offline evals
> 运行时护栏与离线评测

<!-- block:p037 type:paragraph -->
Guardrails and evals do two different jobs and complement each other:
> 护栏和评测做的是两件不同的事，并且彼此互补：

<!-- block:l038 type:list_item -->
- Guardrails run inside the agent at runtime to prevent disallowed actions in code. In our reference and example agents, those controls are deterministic Python rules rather than extra prompt lines:Tool-level checks: e.g., rejecting refunds past the return window or for in-transit orders, blocking path traversal in policy reads, and rejecting unknown ticket categories—even if the model ignores its system prompt.
Capability restriction (toolset: readonly / none): removing mutating tools from the model's toolset guarantees it cannot call them.
Hard loop cap (max_steps): stripping bound tools on the last allowed call forces termination.

> 护栏在运行时运行于智能体内部，用代码阻止不被允许的操作。在我们的参考智能体和示例智能体中，这些控制是确定性的 Python 规则，而不是额外的提示词语句：
工具级检查：例如，拒绝超过退货期限的退款，或拒绝仍在运输中的订单的退款；阻止策略读取中的路径穿越；以及拒绝未知的工单类别——即使模型忽略了它的系统提示词。
能力限制（toolset: readonly / none）：从模型的工具集中移除会改变状态的工具，可以保证它无法调用这些工具。
硬性循环上限（max_steps）：在最后一次允许的调用上剥离已绑定的工具，从而强制终止。


<!-- block:l039 type:list_item -->
- Evals run offline to prove those guardrails actually hold: one_tool tests exact boundary inputs (such as day 30 vs. day 31), toolset overrides verify behavior under readonly, and a scripted reckless model verifies that the tool guard still blocks an illegal refund when the model ignores policy.
> 评测在离线运行，用来证明这些护栏确实有效：one_tool 测试精确的边界输入（例如第 30 天与第 31 天），工具集覆盖用来验证 readonly 下的行为，而一个脚本化的鲁莽模型用来验证：当模型忽略策略时，工具守卫仍然会拦截非法退款。

<!-- block:p040 type:paragraph -->
Negative controls (testing the graders)
> 负向对照（测试评分器）

<!-- block:p041 type:paragraph -->
A passing eval suite is only trustworthy if the graders actually fail when the agent misbehaves. Our repo includes 9 scripted negative controls across both examples—including models that skip reading policy, act before checking, claim an action succeeded without calling a tool, loop on the same lookup, or repeat an identical tool call—and asserts that the exact expected graders fail on each one (python -m evals.negative_controls --example all). For example, DuplicateLookupModel passes tool_discipline (all required tools ran in order) but is caught by trajectory_match.
> 只有当智能体行为不当时评分器确实会失败，一套通过的评测套件才值得信任。我们的仓库在两个示例中共包含 9 个脚本化负向对照——包括跳过阅读策略的模型、在检查之前就行动的模型、没有调用工具却声称操作成功的模型、在同一次查询上循环的模型，或重复完全相同工具调用的模型——并断言每一个对照上，恰好是预期的那些评分器会失败（python -m evals.negative_controls --example all）。例如，DuplicateLookupModel 能通过 tool_discipline（所有必需工具都按顺序运行了），但会被 trajectory_match 抓住。

<!-- block:p042 type:paragraph -->
Standardized traces (ATIF-v1.8)
> 标准化轨迹（ATIF-v1.8）

<!-- block:p043 type:paragraph -->
Every run writes a schema-validated trajectory.json recording system/user/agent steps, tool calls and arguments, tool observations, token counts, and latency. One shared trace format powers atif_valid, trajectory_match, trajectory-aware llm_judge, and zero-key saved_trajectory replay.
> 每次运行都会写出一份经过模式校验的 trajectory.json，记录系统/用户/智能体步骤、工具调用及参数、工具观察结果、token 计数和延迟。同一种共享轨迹格式支撑 atif_valid、trajectory_match、能感知轨迹的 llm_judge，以及无需密钥的 saved_trajectory 回放。

<!-- block:p044 type:paragraph -->
Pre-run validation and plugin discovery
> 运行前校验与插件发现

<!-- block:p045 type:paragraph -->
Eval cases are written in declarative YAML and validated with Pydantic before any model call executes—catching unknown targets, unknown graders, misspelled tool names, invalid fixtures, or unsupported overrides immediately. New targets, graders, and suite checks are added by dropping one Python file into targets/, graders/, or checks/ (either generic under src/evals/ or domain-specific under examples/<name>/) with zero edits to the runner.
> 评测用例用声明式 YAML 编写，并在任何模型调用执行之前用 Pydantic 校验——立即抓住未知目标、未知评分器、拼错的工具名、无效 fixture 或不支持的覆盖。新增目标、评分器和套件检查时，只需把一个 Python 文件放入 targets/、graders/ 或 checks/（既可以是 src/evals/ 下的通用实现，也可以是 examples/<name>/ 下的领域专用实现），无需修改运行器。

<!-- block:p046 type:paragraph -->
Formatted reports and regression comparison
> 格式化报告与回归对比

<!-- block:p047 type:paragraph -->
Each run writes machine-readable results.json alongside a structured summary.md containing an overview verdict table, breakdowns by eval level and by grader, the per-case table, a stability table (when repeats > 1), failures, suite check results, and collapsible run parameters. A compare CLI diffs any baseline and candidate run (for example, prompt v1 vs. v2 or model A vs. model B) and exits non-zero on any regression.
> 每次运行都会写出机器可读的 results.json，以及一份结构化的 summary.md，其中包含总览结论表、按评测层级和按评分器的分解、逐用例表、稳定性表（当 repeats > 1 时）、失败项、套件检查结果，以及可折叠的运行参数。compare CLI 会对任意基线运行和候选运行做差异比较（例如提示词 v1 与 v2，或模型 A 与模型 B），并在出现任何回归时以非零状态退出。

<!-- block:h048 type:heading -->
### Summary of design principles
> 设计原则小结

<!-- block:l049 type:list_item -->
- Build testability into the agent with four seams (injectable model, per-run tools/ledger/toolsets, versioned prompts + call_model, max_steps + full trace) while keeping product code free of eval imports.
> 用四个接缝把可测试性建进智能体（可注入模型、按次运行的工具/账本/工具集、版本化提示词 + call_model、max_steps + 完整轨迹），同时让产品代码不引入评测相关的导入。

<!-- block:l050 type:list_item -->
- Match the eval level to the question: use zero-cost one_tool and saved_trajectory for deterministic checks and trace replay, one_node for single decisions, and full_turn / multi_turn for full-loop behavior.
> 让评测层级匹配问题：用零成本的 one_tool 和 saved_trajectory 做确定性检查和轨迹回放，用 one_node 检查单次决策，用 full_turn / multi_turn 检查完整循环行为。

<!-- block:l051 type:list_item -->
- Measure stability across repeated runs: track pass@k, pass^k, flaky rate, score variance, and tool-sequence consistency, and enforce thresholds with min_stability.
> 在重复运行中衡量稳定性：跟踪 pass@k、pass^k、不稳定率、分数方差和工具序列一致性，并用 min_stability 强制阈值。

<!-- block:l052 type:list_item -->
- Enforce invariants with runtime guardrails in code, verify them with evals, and verify your graders with negative controls.
> 用代码中的运行时护栏强制不变量，用评测验证这些护栏，再用负向对照验证你的评分器。

## 核心术语与高价值英文表达

- **seam**（接缝）：智能体内部刻意暴露的结构边界，使评测框架能替换模型、隔离工具或单独调用一步，而不必把智能体当作黑箱。 — *"four explicit seams"*
- **eval level**（评测层级）：一次评测实际运行的范围，从只测一个工具到多轮对话或回放已保存轨迹，在成本与隔离程度之间取舍。 — *"Each eval level ("target") in agent-evals trades scope against cost and isolation"*
- **grader**（评分器）：对一次运行的结果、副作用或轨迹打分的检查；分为确定性代码评分器、轨迹评分器和以大语言模型为裁判。 — *"The graders layered on top of these targets fall into three groups"*
- **pass^k**（连续通过概率）：估计连续 k 次运行都通过的概率，用来衡量一致性；与只看是否至少成功一次的 pass@k 不同。 — *"pass^k: (passed / k)^k"*
- **flaky case**（不稳定用例）：在多次重复中有时通过、有时失败的用例，即 0 < passed < k。 — *"lists each flaky case with its passed/k count"*
- **runtime guardrail**（运行时护栏）：在智能体运行时用代码阻止不被允许的操作，例如拒绝越界退款或移除写入类工具；与离线评测互补。 — *"Runtime guardrails vs. offline evals"*
- **negative control**（负向对照）：故意让脚本化模型做出错误行为，用来确认预期的评分器确实会失败，从而检验评分器本身是否可信。 — *"Negative controls (testing the graders)"*
