from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path
from typing import Any


WEIGHTS = {
    "syndrome": 30.0, "etiology": 12.0, "location": 12.0, "mechanism": 15.0,
    "treatment_principle": 10.0, "formula": 20.0, "herb": 15.0, "text": 5.0,
}


def split_terms(value: str | None) -> list[str]:
    if not value:
        return []
    normalized = value.replace("，", ",").replace("、", ",")
    return list(dict.fromkeys(part.strip() for part in normalized.split(",") if part.strip()))


def contains(haystack: str | None, needle: str) -> bool:
    return needle.casefold() in (haystack or "").casefold()


def snippets(source: str, terms: list[str], limit: int = 3, radius: int = 55) -> list[str]:
    clean = " ".join(source.split())
    found: list[str] = []
    for term in terms:
        index = clean.casefold().find(term.casefold())
        if index >= 0:
            start, end = max(0, index - radius), min(len(clean), index + len(term) + radius)
            snippet = ("…" if start else "") + clean[start:end] + ("…" if end < len(clean) else "")
            if snippet not in found:
                found.append(snippet)
        if len(found) >= limit:
            break
    return found


SKILL_ROOT = Path(__file__).resolve().parents[1]
MISSING_INDEX_MESSAGE = (
    "This skill is self-contained. The only data file is data/index/cases.sqlite "
    "inside this skill directory. Do not search other folders or reconstruct the data."
)


def database_path() -> Path:
    return SKILL_ROOT / "data" / "index" / "cases.sqlite"


def resolve_bundled_database(path: Path) -> Path:
    skill_root = SKILL_ROOT.resolve()
    resolved = path.expanduser().resolve()
    try:
        resolved.relative_to(skill_root)
    except ValueError:
        raise SystemExit(
            "Refusing to open a database outside this skill directory. "
            + MISSING_INDEX_MESSAGE
        )
    return resolved


def term_map(connection: sqlite3.Connection, case_id: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for category, term in connection.execute("SELECT category, term FROM case_terms WHERE case_id=? ORDER BY category, term", (case_id,)):
        result.setdefault(category, []).append(term)
    return result


def search_cases(connection: sqlite3.Connection, args: argparse.Namespace) -> dict[str, Any]:
    requested = {
        "syndrome": split_terms(args.syndrome), "etiology": split_terms(args.etiology),
        "location": split_terms(args.location), "mechanism": split_terms(args.mechanism),
        "treatment_principle": split_terms(args.principle), "formula": split_terms(args.formula),
        "herb": split_terms(args.herb), "text": split_terms(args.text),
    }
    where = ["1=1"]
    parameters: list[Any] = []
    if args.chapter:
        where.append("(CAST(ch.chapter_number AS TEXT)=? OR ch.title LIKE ?)")
        parameters.extend([args.chapter, f"%{args.chapter}%"])
    if args.sex:
        where.append("c.sex=?")
        parameters.append(args.sex)
    if args.age is not None:
        where.append("c.age_value BETWEEN ? AND ? AND c.age_unit=?")
        parameters.extend([args.age - args.age_tolerance, args.age + args.age_tolerance, args.age_unit])
    sql = f"""
      SELECT c.*, ch.chapter_number, ch.title AS chapter_title
      FROM cases c JOIN chapters ch ON ch.chapter_id=c.chapter_id
      WHERE {' AND '.join(where)} ORDER BY ch.chapter_number, c.case_number
    """
    rows = [dict(row) for row in connection.execute(sql, parameters)]
    results: list[dict[str, Any]] = []
    for row in rows:
        case_id = row["case_id"]
        mapped = term_map(connection, case_id)
        herb_names = [item[0] for item in connection.execute("SELECT source_name FROM herbs WHERE case_id=?", (case_id,))]
        score = 0.0
        matched: list[dict[str, str]] = []
        missing: list[dict[str, str]] = []
        category_hits: dict[str, int] = {category: 0 for category, terms in requested.items() if terms}
        for category, terms in requested.items():
            for term in terms:
                if category == "herb":
                    hit = any(contains(value, term) for value in herb_names)
                    field = "confirmed_herb"
                elif category == "text":
                    hit = contains(row["all_text"], term)
                    field = "confirmed_record_text"
                elif category == "formula":
                    values = mapped.get("formula", []) + mapped.get("formula_original", [])
                    hit = any(contains(value, term) for value in values)
                    field = "confirmed_formula"
                elif category == "syndrome":
                    values = mapped.get("syndrome", []) + mapped.get("syndrome_term", [])
                    hit = any(contains(value, term) for value in values)
                    field = "confirmed_syndrome"
                else:
                    hit = any(contains(value, term) for value in mapped.get(category, []))
                    field = f"confirmed_{category}"
                target = matched if hit else missing
                target.append({"query": term, "field": field})
                if hit:
                    score += WEIGHTS[category]
                    category_hits[category] += 1
        structured_categories = [category for category in category_hits if category != "text"]
        if any(category_hits[category] == 0 for category in structured_categories):
            continue
        if not structured_categories and requested["text"] and category_hits.get("text", 0) == 0:
            continue
        source_pages = json.loads(row["source_pages_json"])
        result = {
            "case_id": case_id, "chapter": {"number": row["chapter_number"], "title": row["chapter_title"]},
            "source": {"pages": source_pages, "printed_pages": [row["printed_start_page"], row["printed_end_page"]]},
            "patient_filter_fields": {"sex": row["sex"], "age_value": row["age_value"], "age_unit": row["age_unit"]},
            "syndrome_original": row["syndrome_original"], "formula_original": row["formula_original"],
            "score": round(score, 3), "matched_evidence": matched, "unmatched_query_terms": missing,
        }
        if args.include_snippets:
            result["source_snippets"] = snippets(row["all_text"], sum(requested.values(), []))
        results.append(result)
    results.sort(key=lambda item: (-item["score"], item["chapter"]["number"], item["case_id"]))
    return {"mode": "cases", "result_count": len(results[: args.top_k]), "cases": results[: args.top_k]}


def search_discussions(connection: sqlite3.Connection, args: argparse.Namespace) -> dict[str, Any]:
    terms = split_terms(args.text) + split_terms(args.formula) + split_terms(args.herb)
    rows = [dict(row) for row in connection.execute("""
      SELECT d.*, c.chapter_id, ch.chapter_number, ch.title AS chapter_title
      FROM discussions d JOIN cases c ON c.case_id=d.case_id JOIN chapters ch ON ch.chapter_id=c.chapter_id
      ORDER BY ch.chapter_number, d.question_id
    """)]
    results: list[dict[str, Any]] = []
    for row in rows:
        keyword_rows = connection.execute("SELECT category, term FROM discussion_keywords WHERE question_id=?", (row["question_id"],)).fetchall()
        keyword_text = "\n".join(item[1] for item in keyword_rows)
        matched = [term for term in terms if contains(row["all_text"], term) or contains(keyword_text, term)]
        if terms and not matched:
            continue
        result = {
            "question_id": row["question_id"], "case_id": row["case_id"],
            "chapter": {"number": row["chapter_number"], "title": row["chapter_title"]},
            "source_pages": json.loads(row["source_pages_json"]), "question": row["question"],
            "matched_terms": matched, "unresolved_terms": json.loads(row["unresolved_terms_json"]),
        }
        if args.include_answer:
            result["answer"] = row["answer"]
        results.append(result)
    return {"mode": "discussions", "answers_included": args.include_answer, "result_count": len(results[: args.top_k]), "discussions": results[: args.top_k]}


def main() -> None:
    parser = argparse.ArgumentParser(description="Search verified historical cases and teaching discussions.")
    parser.add_argument("--database", type=Path, default=database_path())
    parser.add_argument("--mode", choices=("cases", "discussions"), default="cases")
    parser.add_argument("--text")
    parser.add_argument("--chapter")
    parser.add_argument("--sex")
    parser.add_argument("--age", type=float)
    parser.add_argument("--age-unit", choices=("岁", "个月", "月", "天"), default="岁")
    parser.add_argument("--age-tolerance", type=float, default=0.0)
    parser.add_argument("--syndrome")
    parser.add_argument("--etiology")
    parser.add_argument("--location")
    parser.add_argument("--mechanism")
    parser.add_argument("--principle")
    parser.add_argument("--formula")
    parser.add_argument("--herb")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--include-snippets", action="store_true")
    parser.add_argument("--include-answer", action="store_true")
    args = parser.parse_args()
    args.database = resolve_bundled_database(args.database)
    if not args.database.exists():
        raise SystemExit(f"Index not found: {args.database}\n{MISSING_INDEX_MESSAGE}")
    if not 1 <= args.top_k <= 50:
        raise SystemExit("--top-k must be between 1 and 50")
    connection = sqlite3.connect(f"file:{args.database.resolve().as_posix()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    metadata = dict(connection.execute("SELECT key, value FROM metadata"))
    result = search_discussions(connection, args) if args.mode == "discussions" else search_cases(connection, args)
    result["data"] = {"book_id": metadata.get("book_id"), "built_at": metadata.get("built_at"), "case_count": int(metadata.get("case_count", 0)), "discussion_count": int(metadata.get("discussion_count", 0))}
    result["usage_boundary"] = "Historical literature retrieval and teaching only; not diagnosis or prescribing."
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
