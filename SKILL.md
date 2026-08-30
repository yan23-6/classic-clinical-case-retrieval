---
name: classic-clinical-case-retrieval
description: Search the verified cases and teaching discussions from 《经典临证思维案例实训》 by symptoms, syndrome, etiology, location, mechanism, formula, herb, chapter, sex, or age. Use for historical case retrieval and teaching analysis; do not use it to diagnose a real patient or prescribe treatment.
---

# 经典临证案例检索

This package is self-contained. Query only the bundled SQLite index with `scripts/search_cases.py`. The only data file is `data/index/cases.sqlite`.

Stay inside this skill directory. If the index is missing, stop; do not search other folders or try to reconstruct the data.

## Workflow

1. Identify whether the request is for cases or teaching discussions.
2. Run the search script from this skill directory with explicit structured fields when available. Use `--text` only for unstructured wording.
3. Present a small number of results with case ID, chapter, source pages, matched fields, and relevant source excerpts.
4. Clearly label normalized matches and full-text matches. Never describe them as verbatim source statements.
5. If results are insufficient, say that this book does not provide enough evidence. Do not invent a syndrome, missing dose, formula component, or answer.

For query construction and ranking, read [references/retrieval-rules.md](references/retrieval-rules.md). For the database fields, read [references/schema.md](references/schema.md). For any request resembling real-patient diagnosis or treatment, read [references/diagnostic-boundaries.md](references/diagnostic-boundaries.md) before answering.

## Commands

Run from this skill directory:

```powershell
python scripts/search_cases.py --formula 桑菊饮 --top-k 5
python scripts/search_cases.py --text 发热,咳嗽 --syndrome 风热 --include-snippets
python scripts/search_cases.py --mode discussions --text 玉女煎 --include-answer
```

The default discussion response hides answers. Add `--include-answer` only when the user requests the answer or teaching explanation.

The corpus contains historical educational material. Cite it as literature evidence, not contemporary medical advice.
