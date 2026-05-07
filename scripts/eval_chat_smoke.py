import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from pathlib import Path
from typing import Dict, Any, List

import httpx


BASE_URL = "http://localhost:8000"
REPORT_JSON_PATH = Path("storage/eval/chat_smoke_report.json")
REPORT_MD_PATH = Path("storage/eval/chat_smoke_report.md")


TEST_CASES = [
    {
        "id": "smoke_health",
        "method": "GET",
        "url": "/health",
        "payload": None,
        "expected_keywords": ["redis"],
    },
    {
        "id": "smoke_policy_return",
        "method": "POST",
        "url": "/chat",
        "payload": {
            "session_id": "smoke_policy_001",
            "message": "我签收商品 3 天了，不想要了，可以退货吗？"
        },
        "expected_keywords": ["7天", "退货"],
    },
    {
        "id": "smoke_order_query",
        "method": "POST",
        "url": "/chat",
        "payload": {
            "session_id": "smoke_order_001",
            "message": "帮我查一下订单 OD20250001，手机号 13800000001"
        },
        "expected_keywords": ["OD20250001", "蓝牙耳机", "已发货"],
    },
    {
        "id": "smoke_return_fsm_start",
        "method": "POST",
        "url": "/chat",
        "payload": {
            "session_id": "smoke_return_001",
            "message": "我要退货"
        },
        "expected_keywords": ["订单号", "手机号"],
    },
]


def normalize_text(text: str) -> str:
    return (
        text
        .replace(" ", "")
        .replace("\\n", "")
        .replace("\n", "")
        .replace("\t", "")
    )


def contains_keywords(text: str, keywords: List[str]) -> bool:
    normalized_text = normalize_text(text)

    for keyword in keywords:
        normalized_keyword = normalize_text(keyword)

        if normalized_keyword not in normalized_text:
            return False

    return True


def request_case(client: httpx.Client, case: Dict[str, Any]) -> Dict[str, Any]:
    url = BASE_URL + case["url"]

    if case["method"] == "GET":
        resp = client.get(url)
    else:
        resp = client.post(url, json=case["payload"])

    text = resp.text
    passed = resp.status_code == 200 and contains_keywords(text, case["expected_keywords"])

    return {
        "id": case["id"],
        "status_code": resp.status_code,
        "passed": passed,
        "expected_keywords": case["expected_keywords"],
        "response_preview": text[:500],
    }


def main():
    REPORT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)

    results = []

    with httpx.Client(timeout=30, trust_env=False) as client:
        for case in TEST_CASES:
            try:
                result = request_case(client, case)
            except Exception as e:
                result = {
                    "id": case["id"],
                    "status_code": None,
                    "passed": False,
                    "expected_keywords": case["expected_keywords"],
                    "response_preview": str(e),
                }

            results.append(result)

    total = len(results)
    passed = sum(1 for item in results if item["passed"])

    summary = {
        "total": total,
        "passed": passed,
        "pass_rate": round(passed / total, 4) if total else 0,
    }

    report = {
        "summary": summary,
        "details": results,
    }

    REPORT_JSON_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    md_lines = []
    md_lines.append("# Chat 端到端冒烟评测报告\n")
    md_lines.append("## Summary\n")
    md_lines.append(f"- Total: {summary['total']}")
    md_lines.append(f"- Passed: {summary['passed']}")
    md_lines.append(f"- Pass Rate: {summary['pass_rate']}")
    md_lines.append("\n## Details\n")

    for item in results:
        md_lines.append(f"### {item['id']}")
        md_lines.append(f"- Status Code: {item['status_code']}")
        md_lines.append(f"- Passed: {item['passed']}")
        md_lines.append(f"- Expected Keywords: {item['expected_keywords']}")
        md_lines.append(f"- Response Preview: {item['response_preview']}")
        md_lines.append("")

    REPORT_MD_PATH.write_text(
        "\n".join(md_lines),
        encoding="utf-8"
    )

    print("Chat smoke eval finished.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"JSON report: {REPORT_JSON_PATH}")
    print(f"Markdown report: {REPORT_MD_PATH}")


if __name__ == "__main__":
    main()
