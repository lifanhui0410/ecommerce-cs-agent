import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from pathlib import Path
from typing import Dict, Any, List

from app.rag import get_rag_engine


EVAL_PATH = Path("data/eval/rag_eval.jsonl")
REPORT_JSON_PATH = Path("storage/eval/rag_eval_report.json")
REPORT_MD_PATH = Path("storage/eval/rag_eval_report.md")


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            rows.append(json.loads(line))

    return rows


def keyword_hit(text: str, keywords: List[str]) -> bool:
    if not keywords:
        return True

    return any(keyword in text for keyword in keywords)


def reciprocal_rank(results: List[Dict[str, Any]], expected_source: str) -> float:
    for idx, item in enumerate(results, start=1):
        if item.get("source") == expected_source:
            return 1.0 / idx

    return 0.0


def main():
    REPORT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)

    rows = load_jsonl(EVAL_PATH)
    rag = get_rag_engine()

    details = []

    hit_at_1 = 0
    hit_at_3 = 0
    keyword_success = 0
    strict_success = 0
    mrr_sum = 0.0

    for row in rows:
        query = row["query"]
        expected_source = row["expected_source"]
        expected_keywords = row.get("expected_keywords", [])

        results = rag.search(query, top_k=3)

        top_sources = [item["source"] for item in results]
        top_text = "\n".join([item["text"] for item in results])

        cur_hit_at_1 = len(results) > 0 and results[0]["source"] == expected_source
        cur_hit_at_3 = expected_source in top_sources
        cur_keyword_hit = keyword_hit(top_text, expected_keywords)
        cur_strict_success = cur_hit_at_3 and cur_keyword_hit
        cur_mrr = reciprocal_rank(results, expected_source)

        hit_at_1 += int(cur_hit_at_1)
        hit_at_3 += int(cur_hit_at_3)
        keyword_success += int(cur_keyword_hit)
        strict_success += int(cur_strict_success)
        mrr_sum += cur_mrr

        details.append({
            "id": row["id"],
            "query": query,
            "category": row.get("category"),
            "expected_source": expected_source,
            "expected_keywords": expected_keywords,
            "top_sources": top_sources,
            "top_results": [
                {
                    "source": item["source"],
                    "chunk_id": item["chunk_id"],
                    "score": item.get("rerank_score", item.get("retrieval_score", 0)),
                    "text_preview": item["text"][:120].replace("\n", " ")
                }
                for item in results
            ],
            "hit_at_1": cur_hit_at_1,
            "hit_at_3": cur_hit_at_3,
            "keyword_hit": cur_keyword_hit,
            "strict_success": cur_strict_success,
            "rr": cur_mrr,
        })

    n = len(rows)

    summary = {
        "total": n,
        "hit_at_1": round(hit_at_1 / n, 4) if n else 0,
        "hit_at_3": round(hit_at_3 / n, 4) if n else 0,
        "keyword_success": round(keyword_success / n, 4) if n else 0,
        "strict_success": round(strict_success / n, 4) if n else 0,
        "mrr": round(mrr_sum / n, 4) if n else 0,
    }

    report = {
        "summary": summary,
        "details": details
    }

    REPORT_JSON_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    md_lines = []
    md_lines.append("# RAG Top-3 召回评测报告\n")
    md_lines.append("## Summary\n")
    md_lines.append(f"- Total: {summary['total']}")
    md_lines.append(f"- Hit@1: {summary['hit_at_1']}")
    md_lines.append(f"- Hit@3: {summary['hit_at_3']}")
    md_lines.append(f"- Keyword Success: {summary['keyword_success']}")
    md_lines.append(f"- Strict Success: {summary['strict_success']}")
    md_lines.append(f"- MRR: {summary['mrr']}")
    md_lines.append("\n## Details\n")

    for item in details:
        md_lines.append(f"### {item['id']} {item['query']}")
        md_lines.append(f"- Expected Source: {item['expected_source']}")
        md_lines.append(f"- Top Sources: {item['top_sources']}")
        md_lines.append(f"- Hit@1: {item['hit_at_1']}")
        md_lines.append(f"- Hit@3: {item['hit_at_3']}")
        md_lines.append(f"- Keyword Hit: {item['keyword_hit']}")
        md_lines.append(f"- Strict Success: {item['strict_success']}")
        md_lines.append("")

    REPORT_MD_PATH.write_text(
        "\n".join(md_lines),
        encoding="utf-8"
    )

    print("RAG eval finished.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"JSON report: {REPORT_JSON_PATH}")
    print(f"Markdown report: {REPORT_MD_PATH}")


if __name__ == "__main__":
    main()
