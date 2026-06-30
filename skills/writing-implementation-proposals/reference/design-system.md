# Design System — Implementation Proposals

Keep every generated proposal visually consistent and **print-friendly** (light fills only, no heavy black blocks).

## Person-day → depth (人天→深度)

The quoted person-days decide how much to document so the proposal visibly matches the billed effort. Expand **real** scope; never fabricate features.

| 人天 | 文档深度 |
| :---: | :--- |
| ≤ 2 | 精简：需求说明 + 总体方案 + 1 张业务流程图；接口/SQL 仅列必要项 |
| 3–5 | 标准：六段齐全；1–2 个关键决策；业务流程图 + 数据流图各 1 张 |
| 6–10 | 加厚：拆 2–4 个子模块；列边界/兼容/数据迁移/测试要点；决策点 3+；接口与表变更逐项展开 |
| > 10 | 分期：按阶段拆需求或子需求；多张流程/时序图；含回滚、监控、灰度、压测 |

**How to add depth honestly:** surface edge cases, compatibility handling, data migration/backfill, cache invalidation, idempotency, concurrency, testing strategy, rollout/rollback, monitoring. These are real work that justifies the days — list them. Do **not** add features the user did not ask for.

## Color palette (used in document AND diagrams)

| 角色 | 色值 | 用途 |
| :--- | :--- | :--- |
| 品牌强调 / Accent | `#E4002B` | 细线、强调、开始/结束节点、客户端层 |
| 墨色 Ink | `#222831` | 标题、正文重点、结束节点 |
| 正文 Body | `#3C414C` | 正文 |
| 石板灰 Slate | `#7A828F` / 边框 `#E4E8EC` | 次要文字、连接线、边框 |
| 后端 Indigo | `#4F46E5` | 接口层 / 服务层节点 |
| 数据 Blue | `#0284C7` | 数据库 / 缓存节点 |
| 外部 Amber | `#D97706` | 外部系统节点 |
| 判断 / 警示 | `#F59E0B`（描边）/ `#FFF7ED`（填充） | 判断分支 |
| 异常 / 终止 | `#FCA5A5`（描边）/ `#FEF2F2`（填充） | 异常、关闭分支 |

> The accent color is configurable per client. To rebrand, change `#E4002B` consistently in the SVGs; the docx builder reads its palette from the top of `scripts/build_docx.py`.

## Typography

| 用途 | 字体 | 字号 / 字重 |
| :--- | :--- | :--- |
| 正文 | 微软雅黑 / 思源黑体 / PingFang SC | 9.5pt · Regular |
| 标题 | 同上 | H1 12.5 / H2 10.5 / H3 9.5 · Bold |
| 代码 / SQL / 字段 | Consolas / JetBrains Mono / 等宽 | 8pt · 浅灰底 |

Chinese audiences usually open in Windows Office / WPS → default to **微软雅黑**. Override via the spec's `font` / `mono_font`.

## Diagram conventions (SVG)

Author each diagram as an SVG mirroring `assets/flow-example.svg` and `assets/dataflow-example.svg`:

- **业务流程图**: 胶囊=开始/结束（accent / ink fill）；圆角矩形=业务处理；菱形=判断（amber）；红框=异常/终止。实线=主流程，虚线=返回/重试。底部带图例。
- **数据流图**: 分层（客户端→接口层→服务层→数据层→外部系统）；每个盒子左侧有所属层的色条；实线=主调用链/读写，虚线=缓存/异步集成；底部带颜色图例。
- Font stack in SVG: `'PingFang SC','Microsoft YaHei','Source Han Sans SC','Noto Sans CJK SC','Segoe UI',sans-serif`.
- Title format: `{图名} · 示例/实例`. Always include a legend.
- The builder renders SVG → 2× PNG before embedding (see render_svg.py), so vector text stays crisp and prints sharp.

## House rules

- All table headers: **light gray fill + dark bold text + a thin red top line** (never dark/black fills — bad for print).
- Code/SQL blocks: light gray box, monospace, with a small `SQL` / `JSON` label. **Only emit a SQL block when there is real DDL/DML.** If a requirement has no schema change, show just the change-overview table or the line「本需求无数据库变更」 — never a comment-only placeholder SQL block.
- **不要用「兼容性约定 / 边界与异常 / 回滚预案」这类模板化小标题**（太像 AI 生成）。异常与边界、兼容处理、回滚等内容，直接用正文句子写进对应小节（业务实现 / 接口变更 / 数据库变更）的叙述里，像工程师写文档那样自然带出 —— 不加固定标签，也不用色块/底纹。
- **关键设计选择不用「决策点 / 选择方案 / 理由」三列表格**（非常 AI），也不要用「X采用Y，Z」这种固定模板句。每条就写一句自然的话，像工程师口述（如「门店属性用普通列+索引，因为列表和订单要按属性走稳定 SQL，form_json 只留档」）。
- 正文段落不要加「总体方案：」「详细实现：」这类前缀标签。业务实现按「**开头一句话框定问题**（不要在这里就把后面的方案点逐条列出来）→ 关键选择 bullet → 具体实现一段 → 异常一段」叙述。
- **一处事实只讲一遍**：开头的框定句不要复述决策 bullet，决策 bullet 不要和具体实现段、异常段重复同一句话。
- Tables carry **no index / 序号 column** — decisions, API lists, and DB-change tables start at the first content column (决策点 / 接口名称 / 表), no `#` / `D1.1` / `A1.1` / `T1.1`.
- 需求说明只写背景、目标、使用角色与可验收结果；**不单列「范围 / 包含 / 不包含」** —— 不做的内容无需罗列，关键要点直接并入需求说明正文。
- One fact stated once (no repetition across sections).

## 避免 AI 味 — write like the engineer who built it

The proposal must read like a real engineer/PM wrote it: concrete, checkable, domain-accurate. This applies to **prose, table cells, AND diagram labels**.

**Rules**
- **Terms must point to something real.** Use names that actually exist in the code/requirement: class/method (`OrderBiz#submit`), table/column (`t_store_form.has_coffee_machine`), endpoint (`/shop/list`), status/code (`PENDING_REVIEW`, `XWSM=00410`, `operateCompanyCode=MFP`). If a noun can't point to a concrete thing, cut or replace it.
- **Diagram end nodes = a concrete outcome**, not an abstraction. Write `发货完成 / 下单成功 / 登录成功 / 退款到账`, NOT `履约完成 / 流程完成 / 处理完成 / 闭环 / 完成`.
- **Prefer numbers/fields over adjectives.** `≤50/批`、`TTL 5 分钟`、`同事务内推送` beat `高效`、`稳定`、`灵活`.

**Banned words (中文 AI 大词).** Do not use: 赋能、助力、抓手、闭环、沉淀、拉通、颗粒度、心智、护城河、生态、全链路、一站式、无缝、保驾护航、致力于、旨在、显著提升、高效、强有力、深度(赋能)、归一、打通、全面、综合.

**Banned sentence patterns.** Avoid: 「通过……从而……」「旨在……」「致力于……」「不难看出」「综上所述」「值得一提的是」「众所周知」, and mechanical 「首先/其次/最后」 padding.

## 自审清单（写完每个需求 + 生成文档前，必须逐句过一遍）

读起来不像同事当面跟你讲，就重写。对照红旗，命中就改：

- **电报式压缩**：一句话用 分号 / 顿号 / 箭头 堆了 3+ 个不同主题的短句（如「新增列可直接 DROP；商品默认 0=全部，不改变现有可见性；回填语句幂等可重跑」）。→ 拆成正常句子、用连词说人话。
- **用「→」当连词**（如「验签失败 → 403」）。→ 改成「……就……」「如果……则……」。
- **模板句式**：「X采用Y，Z」「通过……从而……」「旨在 / 致力于」。
- **大词**：赋能 / 助力 / 闭环 / 沉淀 / 全链路 / 无缝 / 显著提升 / 高效 / 归一 / 打通…
- **模板小标题**：兼容性约定 / 边界与异常 / 回滚预案 / 范围 / 包含 / 不包含。
- **段落前缀**：「总体方案：」「详细实现：」。
- **重复**：同一事实在框定句、决策、实现、异常里讲了不止一遍。
- **抽象终点**：流程图终点写了 履约完成 / 流程完成 / 闭环 / 完成，而不是具体结果。
- **空形容词**：高效 / 稳定 / 灵活 / 强大 等没有数字或事实支撑的词。

判定方法：把每句默念一遍，「这话我会这么跟同事说吗？」不会就改。

**Self-check（英文版，同义）**: each noun points to a concrete thing? every diagram end node is a real state? any sentence that's just telegraphic clauses glued by ；/→ → rewrite as natural speech? any word that adds no information → delete it?
