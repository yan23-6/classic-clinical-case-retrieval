# 查询索引结构

SQLite是可重建的运行时索引，不是事实源。事实源是项目中B01—B08确认后的 `cases.normalized.jsonl` 与 `discussions.reviewed.jsonl`。

主要表：

- `chapters`：章节号、主题、PDF页范围和印刷页范围；
- `cases`：案例来源、患者筛选字段、临床原文、综合辨证、治法方药及疗效；
- `case_terms`：已确认的病因、病位、病机、综合辨证词、治法和方剂组件；
- `herbs`：首诊药物原名、数字剂量、单位和特殊用法；原页无数字剂量时保持空值；
- `discussions`：已确认的题目、答案、页码和疑词状态；
- `discussion_keywords`：人工确认的问题关键词；
- `case_fts`、`discussion_fts`：全文召回层；
- `source_files`、`metadata`：输入文件哈希、构建时间和数据数量。

`case_terms.evidence_type` 区分原书明确字段与归一映射。全文命中只表示文本出现，不等于模型推断成立。
