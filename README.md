# 经典临证案例检索 Skill

本 Skill 将《经典临证思维案例实训》中已经逐页复核的历史医案和教学讨论题整理为可查询的 SQLite 数据包。它适合文献检索、案例比较、方药线索查找和教学练习，不用于现实患者诊断、开方或剂量建议。

## 能做什么

- 按症状或原文词语查找相关案例；
- 按章节、性别、年龄筛选案例；
- 按综合辨证、病因、病位、病机、治法查找案例；
- 按方剂或单味药材查找使用过它们的历史案例；
- 检索书中的问题讨论，默认隐藏答案，也可以按需显示参考答案；
- 返回案例 ID、章节和 PDF 页码，便于继续核对原书；
- 区分原书明确字段、归一结果和普通全文命中，减少把系统匹配误当成原文结论的风险。

当前数据包含54章、391个案例和619道教学讨论题。数据库还包含3,696条案例术语记录、3,535条首诊药物记录和3,091条已确认讨论关键词。

## 最简单的使用方式

安装到支持 Agent Skills 的智能体后，可以直接用自然语言提问，例如：

- “在这本书里查找使用桂枝汤的案例，列出章节、辨证和原书页码。”
- “查找包含麻黄的咳嗽案例，只返回最相关的5例。”
- “找出与风热、咳嗽、痰黄相关的历史案例，并说明命中了哪些原文证据。”
- “从书中找4道关于玉女煎的讨论题，先不要显示答案。”
- “显示刚才这些题目的原书参考答案，并标出来源页。”
- “查找第47章的产后病案例。注意，这只是文献学习，不要给现实患者开方。”

宿主智能体负责理解自然语言并调用查询脚本；Skill 本身不是独立聊天程序，也不保存多轮会话状态。

## 命令行使用

运行要求：Python 3.10或更高版本。日常查询只使用 Python 自带的 `sqlite3` 等标准库，不需要安装 OCR、OpenCV、NumPy 或 ONNX Runtime。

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
- `source.pdf_pages` 或 `source_pages` 是原始 PDF 页码；
- `matched_evidence` 表示具体命中的查询字段；
- `source_snippets` 只是确认文本中的局部片段；
- `unmatched_query_terms` 表示没有命中的附加词，不应被智能体静默忽略；
- 结果中的方剂和剂量只属于对应历史案例，不能套用于现实患者。

如果没有结果，应明确说明本书证据不足。不得根据相似案例补写缺失辨证、处方组成或剂量。

## 安装与发布

`SKILL.md` 中声明的正式名称是 `classic-clinical-case-retrieval`。为了兼容要求“目录名必须与 Skill 名一致”的智能体，发布或安装时，顶层目录应使用这个名称，而不是项目中的工作目录名 `medical-case-skill`。

推荐发布结构：

```text
classic-clinical-case-retrieval/
├── SKILL.md
├── README.md
├── FINAL_REPORT.md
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

常见安装位置包括：

| 环境 | 推荐目录 |
|---|---|
| Codex | `~/.codex/skills/classic-clinical-case-retrieval/` |
| Claude Code | 项目 `.claude/skills/classic-clinical-case-retrieval/` 或用户级对应目录 |
| Cursor | `.cursor/skills/classic-clinical-case-retrieval/` 或 `.agents/skills/...` |
| Gemini CLI | `.gemini/skills/classic-clinical-case-retrieval/` 或 `.agents/skills/...` |
| OpenCode | `.opencode/skills/classic-clinical-case-retrieval/` |

不同环境是否允许智能体自动执行 Python，需要在各自的权限设置中确认。

## Git 或 ZIP 到底应该包含什么

如果目标只是“安装并使用 Skill”，只提交上面列出的 `classic-clinical-case-retrieval/` 目录。当前未压缩约9.3 MiB，压缩后约3.2 MiB。不要把以下项目构建内容放进 Skill 运行包：

- `distillation/.venv/`；
- 原始扫描 PDF；
- `distillation/ocr/`、`raw/`、`normalized/` 和 `review/`；
- `tmp/` 临时页图；
- `__pycache__/`、`*.pyc`；
- 本机绝对路径、编辑器缓存或系统环境文件。

如果目标是“让下一位维护者可以从确认数据重建数据库”，应另建开发或归档仓库，保留项目根目录文档、`distillation/manifest.json`、确认后的规范 JSONL、复核报告、构建与验证脚本以及 `requirements.txt`。仍然不要提交 `.venv`；需要 OCR 时按依赖清单重新创建环境。原始 PDF 是否进入仓库，应根据版权、授权和仓库策略决定，通常更适合作为单独受控档案保存，并通过 manifest 中的 SHA-256 校验身份。

### 方案A：建立独立 Git 仓库

最清楚的做法是把本目录作为一个独立仓库发布，并把远程仓库命名为 `classic-clinical-case-retrieval`。仓库根目录直接放 `SKILL.md`，不要再嵌套一层整个蒸馏项目。

```powershell
Set-Location 'D:\anlizhengliu\medical-case-skill'
git init
git add .
git status --short
git commit -m "Release classic clinical case retrieval skill"
```

提交前确认 `git status` 中没有 `__pycache__`、`*.pyc`、`.venv`、PDF、OCR 文件或临时页图。当前 `.gitignore` 已排除常见缓存和虚拟环境，但不能替代提交前检查。

克隆到智能体环境时，应显式使用正确的目标目录名，例如：

```powershell
git clone <仓库地址> "$HOME\.codex\skills\classic-clinical-case-retrieval"
```

其他智能体只需要把目标路径替换成前表对应的 Skills 目录。

### 方案B：生成 ZIP 运行包

如果已经建立 Git 仓库，推荐从已提交文件生成 ZIP。这样不会误带未跟踪缓存：

```powershell
git archive --format=zip `
  --prefix=classic-clinical-case-retrieval/ `
  --output=classic-clinical-case-retrieval.zip `
  HEAD
```

解压后第一层必须是 `classic-clinical-case-retrieval/`，其下直接出现 `SKILL.md`。不要把整个 `D:\anlizhengliu` 压进去，也不要生成 `medical-case-skill/medical-case-skill/SKILL.md` 这样的双重目录。

发布前最少检查以下四项：

1. `SKILL.md` 存在，且 `name` 为 `classic-clinical-case-retrieval`；
2. `data/index/cases.sqlite` 存在且大小不为0；
3. `python scripts/search_cases.py --formula 桑菊饮 --top-k 1` 能返回结果；
4. 解压后的顶层目录名称与 `SKILL.md` 中的名称一致。

## 已知限制

- 当前是关键词和结构字段检索，不是向量语义检索；
- SQLite 已建立 FTS5 表，但当前查询脚本尚未真正调用 FTS，而是对当前小型语料做确定性字符串匹配；
- 讨论题模式目前只可靠使用 `--text`、`--formula`、`--herb` 和 `--include-answer`，章节等其他过滤条件尚未接通；
- 尚无按 `case_id` 返回完整案例详情的独立命令；
- 没有独立的答题评分、多轮会话记忆或外部医学知识联动接口。

这些限制不影响基础案例和题目检索，但在宣称“完整对话式知识系统”之前需要继续完善。

## 数据维护原则

SQLite 是可重建索引，不是最高事实源。发现错误时，应先修改有复核依据的规范 JSONL，再重建实体、关系和 SQLite，不能直接改数据库来掩盖上游问题。更多细节见 [数据版本](references/data-version.md)、[检索规则](references/retrieval-rules.md)、[数据库结构](references/schema.md) 和 [医学边界](references/diagnostic-boundaries.md)。

项目的技术、数据和交付总结见 [最终报告](FINAL_REPORT.md)。
