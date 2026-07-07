"""
evaluate.py
------------
A small retrieval-quality evaluation harness. Defines a fixed set of
test questions, each tagged with the source document that should be
retrieved (ground truth), runs each question through the full RAG
pipeline, and reports:

  - Hit-rate@k: did the expected source document appear anywhere in the
    top-k retrieved chunks?
  - Mean Reciprocal Rank (MRR): how high up was the first correct source,
    averaged across all questions.
  - The generated answer for each question, for qualitative inspection.

Results are written to reports/eval_results.md.

Run with:
    python src/evaluate.py
"""

from __future__ import annotations

import datetime
import os
import sys
from dataclasses import dataclass

# Allow running this file directly (`python src/evaluate.py`) as well as
# importing it as part of the `src` package.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.rag_pipeline import answer_question, get_backend

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_PATH = os.path.join(BASE_DIR, "reports", "eval_results.md")

TOP_K = 4


@dataclass
class EvalCase:
    question: str
    expected_source: str  # filename in data/sample_docs/ that should be retrieved


# Ground-truth test set derived from the sample corpus.
EVAL_CASES: list[EvalCase] = [
    EvalCase(
        "How many days of PTO do employees get in their first two years?",
        "pto_leave_policy.md",
    ),
    EvalCase(
        "How many weeks of paid parental leave does the primary caregiver get?",
        "pto_leave_policy.md",
    ),
    EvalCase(
        "Which days of the week are the company-wide anchor days for hybrid employees?",
        "remote_work_policy.md",
    ),
    EvalCase(
        "How many business days per year can an employee work from a foreign country without extra approval?",
        "remote_work_policy.md",
    ),
    EvalCase(
        "What password manager does the company require employees to use?",
        "security_policy.md",
    ),
    EvalCase(
        "How quickly must a lost or stolen company device be reported?",
        "security_policy.md",
    ),
    EvalCase(
        "How many approvals does a pull request touching motion-planning code require?",
        "engineering_practices.md",
    ),
    EvalCase(
        "How often does AuroraOS ship a new release to the fleet?",
        "engineering_practices.md",
    ),
    EvalCase(
        "What is the maximum fleet size AuroraOS supports per warehouse site?",
        "auroraos_product_overview.md",
    ),
    EvalCase(
        "What response time does the Enterprise support tier guarantee for a Severity 1 fleet-down issue?",
        "customer_support_sla.md",
    ),
]


def run_evaluation() -> str:
    backend = get_backend()  # load once, log which backend is active

    total = len(EVAL_CASES)
    hits = 0
    reciprocal_ranks: list[float] = []
    rows: list[str] = []
    qualitative: list[str] = []

    for i, case in enumerate(EVAL_CASES, start=1):
        result = answer_question(case.question, top_k=TOP_K)
        retrieved_sources = [s.source for s in result.sources]

        rank = None
        for idx, src in enumerate(retrieved_sources, start=1):
            if src == case.expected_source:
                rank = idx
                break

        hit = rank is not None
        hits += int(hit)
        reciprocal_ranks.append(1.0 / rank if hit else 0.0)

        rows.append(
            f"| {i} | {case.question} | {case.expected_source} | "
            f"{', '.join(retrieved_sources)} | {'YES' if hit else 'no'} | "
            f"{rank if rank else '-'} |"
        )

        qualitative.append(
            f"### Q{i}: {case.question}\n\n"
            f"- **Expected source:** `{case.expected_source}`\n"
            f"- **Retrieved sources (top-{TOP_K}):** {', '.join(retrieved_sources)}\n"
            f"- **Retrieval hit:** {'YES' if hit else 'no'} (rank {rank if rank else 'not found'})\n"
            f"- **Generated answer ({result.backend_name}):** {result.answer}\n"
        )

    hit_rate = hits / total
    mrr = sum(reciprocal_ranks) / total

    report_lines = [
        "# Retrieval Evaluation Results",
        "",
        f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}",
        "",
        f"Generation backend used: `{backend.name}`",
        "",
        "## Summary",
        "",
        f"- **Test questions:** {total}",
        f"- **Hit-rate@{TOP_K}:** {hits}/{total} = {hit_rate:.1%}",
        f"  (fraction of questions where the correct source document appeared "
        f"anywhere in the top-{TOP_K} retrieved chunks)",
        f"- **Mean Reciprocal Rank (MRR):** {mrr:.3f}",
        "  (average of 1/rank of the first correct source; 1.0 = always ranked first)",
        "",
        "## Per-question results",
        "",
        "| # | Question | Expected source | Retrieved sources (top-k, ranked) | Hit? | Rank |",
        "|---|----------|------------------|-------------------------------------|------|------|",
        *rows,
        "",
        "## Qualitative answer samples",
        "",
        *qualitative,
    ]

    report = "\n".join(report_lines)

    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"Hit-rate@{TOP_K}: {hits}/{total} = {hit_rate:.1%}")
    print(f"MRR: {mrr:.3f}")
    print(f"Full report written to: {REPORT_PATH}")

    return report


if __name__ == "__main__":
    run_evaluation()
