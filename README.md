# 经典临证案例检索 Skill

本仓库是一份可直接使用的检索包：把目录放到支持 Agent Skills 的环境后，即可查询《经典临证思维案例实训》中已复核的历史医案和教学讨论题。适合文献检索、案例比较、方药线索查找和教学练习，不用于现实患者诊断、开方或剂量建议。

克隆下来就能用。查询只读取本目录内的 `data/index/cases.sqlite`，不依赖仓库外的任何文件。

## 能做什么

- 按症状或原文词语查找相关案例；
- 按章节、性别、年龄筛选案例；
- 按综合辨证、病因、病位、病机、治法查找案例；
- 按方剂或单味药材查找使用过它们的历史案例；
- 检索书中的问题讨论，默认隐藏答案，也可以按需显示参考答案；
- 返回案例 ID、章节和来源页码；
- 区分原书明确字段、归一结果和普通全文命中，减少把系统匹配误当成原文结论的风险。

当前数据包含54章、391个案例和619道教学讨论题。数据库还包含3,696条案例术语记录、3,535条首诊药物记录和3,091条已确认讨论关键词。

## 安装

需要 Python 3.10 或更高版本。查询只使用标准库，没有第三方依赖。

顶层目录名必须是 `classic-clinical-case-retrieval`（与 `SKILL.md` 中的 `name` 一致）。把本仓库克隆到对应环境的 Skills 目录即可：

| 环境 | 推荐目录 |
|---|---|
| Cursor | `~/.cursor/skills/classic-clinical-case-retrieval/` |
| Codex | `~/.codex/skills/classic-clinical-case-retrieval/` |
| Claude Code | 项目 `.claude/skills/classic-clinical-case-retrieval/` 或用户级对应目录 |
| Gemini CLI | `.gemini/skills/classic-clinical-case-retrieval/` 或 `.agents/skills/...` |
| OpenCode | `.opencode/skills/classic-clinical-case-retrieval/` |

```powershell
git clone <仓库地址> "$HOME\.cursor\skills\classic-clinical-case-retrieval"
```

安装后确认 `data/index/cases.sqlite` 存在。不同环境是否允许智能体自动执行 Python，需要在各自的权限设置中确认。

## 最简单的使用方式

安装后可以直接用自然语言提问，例如：

- “在这本书里查找使用桂枝汤的案例，列出章节、辨证和原书页码。”
- “查找包含麻黄的咳嗽案例，只返回最相关的5例。”
- “找出与风热、咳嗽、痰黄相关的历史案例，并说明命中了哪些原文证据。”
- “从书中找4道关于玉女煎的讨论题，先不要显示答案。”
- “显示刚才这些题目的原书参考答案，并标出来源页。”
- “查找第47章的产后病案例。注意，这只是文献学习，不要给现实患者开方。”

宿主智能体负责理解自然语言并调用查询脚本；Skill 本身不是独立聊天程序，也不保存多轮会话状态。

## 命令行使用

在 Skill 根目录运行：

```powershell
python scripts/search_cases.py --formula 桑菊饮 --top-k 5
python scripts/search_cases.py --chapter 咳嗽 --herb 麻黄 --top-k 5
python scripts/search_cases.py --text 发热,咳嗽 --syndrome 风热 --include-snippets
python scripts/search_cases.py --sex 女 --age 6 --age-tolerance 2 --top-k 10
```

讨论题模式：

```powershell
python scripts/search_cases.py --mode discussions --text 玉女煎 --top-k 5
python scripts/search_cases.py --mode discussions --text 玉女煎 --include-answer --top-k 5
```

常用参数：

| 参数 | 用途 |
|---|---|
| `--text` | 症状、舌脉、检查或其他原文词语 |
| `--chapter` | 章节编号或章节标题；当前仅案例模式可靠支持 |
| `--sex` | 性别硬过滤 |
| `--age` | 年龄硬过滤，可配合 `--age-unit` 和 `--age-tolerance` |
| `--syndrome` | 综合辨证 |
| `--etiology` | 病因 |
| `--location` | 病位 |
| `--mechanism` | 病机 |
| `--principle` | 治法 |
| `--formula` | 方剂 |
| `--herb` | 药材 |
| `--include-snippets` | 返回命中词附近的原文片段 |
| `--include-answer` | 在讨论题模式显示原书答案 |
| `--top-k` | 返回数量，允许1至50 |

查询结果是 JSON，便于智能体继续整理成表格、摘要或带出处的回答。

## 如何理解结果

- `case_id` 或 `question_id` 是稳定标识；
- `source.pages` 或 `source_pages` 是索引中保存的原书页码；
- `matched_evidence` 表示具体命中的查询字段；
- `source_snippets` 只是确认文本中的局部片段；
- `unmatched_query_terms` 表示没有命中的附加词，不应被智能体静默忽略；
- 结果中的方剂和剂量只属于对应历史案例，不能套用于现实患者。

如果没有结果，应明确说明本书证据不足。不得根据相似案例补写缺失辨证、处方组成或剂量。

## 仓库内容

```text
classic-clinical-case-retrieval/
├── SKILL.md
├── README.md
├── .gitignore
├── agents/
│   └── openai.yaml
├── references/
│   ├── data-version.md
│   ├── diagnostic-boundaries.md
│   ├── retrieval-rules.md
│   └── schema.md
├── scripts/
│   └── search_cases.py
├── data/
│   ├── build-manifest.json
│   └── index/
│       └── cases.sqlite
└── tests/
    └── retrieval-queries.jsonl
```

本仓库就是运行包。智能体和查询脚本都不得到本目录之外寻找数据。

## 已知限制

- 当前是关键词和结构字段检索，不是向量语义检索；
- SQLite 已建立 FTS5 表，但当前查询脚本尚未真正调用 FTS，而是对当前小型语料做确定性字符串匹配；
- 讨论题模式目前只可靠使用 `--text`、`--formula`、`--herb` 和 `--include-answer`，章节等其他过滤条件尚未接通；
- 尚无按 `case_id` 返回完整案例详情的独立命令；
- 没有独立的答题评分、多轮会话记忆或外部医学知识联动接口。

这些限制不影响基础案例和题目检索。

## 数据维护原则

对本仓库而言，`data/index/cases.sqlite` 就是查询用的数据。版本信息见 [数据版本](references/data-version.md)。检索规则、库结构和医学边界见 [检索规则](references/retrieval-rules.md)、[数据库结构](references/schema.md) 和 [医学边界](references/diagnostic-boundaries.md)。
