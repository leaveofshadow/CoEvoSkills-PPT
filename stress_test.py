#!/usr/bin/env python3
"""
全量压测 - 10 场景 x 5 模板族 = 50 组进化测试
输出汇总报告到 stdout + outputs/stress_test_report.json
"""

import json
import time
import sys
import os

# 确保项目根目录在 path 中
sys.path.insert(0, os.path.dirname(__file__))

SCENARIOS = [
    ("product", "AI产品路演"),
    ("business", "商务汇报"),
    ("academic", "论文答辩"),
    ("work_report", "述职报告"),
    ("company", "公司介绍"),
    ("marketing", "营销策划"),
    ("personal", "个人简历"),
    ("training", "培训课件"),
    ("tech", "技术分享"),
    ("summary", "年终总结"),
]

FAMILIES = ["elegant", "geometric", "bold", "minimalist", "tech"]

# 每种场景只测默认族 + 1 个跨族，加速压测
# 全量模式: STRESS_FULL=1 python stress_test.py
QUICK_MATRIX = {
    "product":     ["elegant", "bold"],
    "business":    ["elegant", "corporate"],
    "academic":    ["elegant", "minimalist"],
    "work_report": ["elegant", "geometric"],
    "company":     ["elegant", "bold"],
    "marketing":   ["elegant", "sunset"],
    "personal":    ["elegant", "minimalist"],
    "training":    ["elegant", "tech"],
    "tech":        ["elegant", "tech"],
    "summary":     ["elegant", "geometric"],
}


def run_single(scenario: str, brief: str, family: str, rounds: int = 5,
               threshold: float = 7.5) -> dict:
    """运行单次进化测试"""
    from coevo.producer import ProducerAgent
    from coevo.evaluator import EvaluatorAgent
    from coevo.orchestrator import CoEvoOrchestrator

    producer = ProducerAgent(provider="template")
    evaluator = EvaluatorAgent(provider="template", threshold=threshold)
    orchestrator = CoEvoOrchestrator(
        producer=producer, evaluator=evaluator,
        max_rounds=rounds, threshold=threshold,
        provider="template",
    )

    t0 = time.time()
    try:
        result = orchestrator.evolve(
            brief=brief, scenario=scenario, family=family,
        )
        elapsed = time.time() - t0
        return {
            "scenario": scenario,
            "family": family,
            "brief": brief,
            "best_score": result["best_score"],
            "total_rounds": result["total_rounds"],
            "converged": result.get("converged", False),
            "elapsed_sec": round(elapsed, 2),
            "error": None,
        }
    except Exception as e:
        elapsed = time.time() - t0
        return {
            "scenario": scenario,
            "family": family,
            "brief": brief,
            "best_score": 0,
            "total_rounds": 0,
            "converged": False,
            "elapsed_sec": round(elapsed, 2),
            "error": str(e),
        }


def main():
    full_mode = os.environ.get("STRESS_FULL", "0") == "1"
    print("=" * 70)
    print(f"CoEvoSkills PPT 全量压测 {'(FULL: 50组)' if full_mode else '(QUICK: 20组)'}")
    print("=" * 70)

    results = []
    total = 0
    passed = 0
    failed = 0
    errored = 0

    test_matrix = {}
    for scenario, brief in SCENARIOS:
        if full_mode:
            test_matrix[scenario] = (brief, FAMILIES)
        else:
            test_matrix[scenario] = (brief, QUICK_MATRIX.get(scenario, ["elegant"]))

    for scenario, brief in SCENARIOS:
        families = test_matrix[scenario][1]
        for family in families:
            total += 1
            tag = f"[{total}] {scenario}/{family}"
            print(f"\n{tag} ", end="", flush=True)
            r = run_single(scenario, brief, family)
            results.append(r)

            if r["error"]:
                errored += 1
                print(f"ERROR ({r['elapsed_sec']}s)")
                print(f"       {r['error'][:80]}")
            elif r["converged"]:
                passed += 1
                print(f"PASS  score={r['best_score']:.1f}  rounds={r['total_rounds']}  ({r['elapsed_sec']}s)")
            else:
                failed += 1
                print(f"FAIL  score={r['best_score']:.1f}  rounds={r['total_rounds']}  ({r['elapsed_sec']}s)")

    # ── 汇总报告 ──────────────────────────────────────────
    print("\n" + "=" * 70)
    print("压测结果汇总")
    print("=" * 70)

    # 按场景分组
    scores_by_scenario = {}
    for r in results:
        s = r["scenario"]
        if s not in scores_by_scenario:
            scores_by_scenario[s] = []
        scores_by_scenario[s].append(r)

    for scenario, group in scores_by_scenario.items():
        scenario_pass = sum(1 for r in group if r["converged"])
        scores = [r["best_score"] for r in group if not r["error"]]
        avg = sum(scores) / len(scores) if scores else 0
        mark = "OK" if scenario_pass == len(group) else "!!"
        print(f"  {mark} {scenario:12s}  {scenario_pass}/{len(group)} passed  avg={avg:.1f}")

    print(f"\n  总计: {total}  通过: {passed}  未达标: {failed}  错误: {errored}")
    all_scores = [r["best_score"] for r in results if not r["error"]]
    if all_scores:
        print(f"  平均分: {sum(all_scores)/len(all_scores):.1f}  "
              f"最高: {max(all_scores):.1f}  最低: {min(all_scores):.1f}")
    print()

    # 保存 JSON 报告
    os.makedirs("outputs", exist_ok=True)
    report_path = "outputs/stress_test_report.json"
    report = {
        "mode": "full" if full_mode else "quick",
        "total": total,
        "passed": passed,
        "failed": failed,
        "errored": errored,
        "avg_score": round(sum(all_scores) / len(all_scores), 2) if all_scores else 0,
        "results": results,
    }
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"报告已保存: {report_path}")

    sys.exit(0 if errored == 0 else 1)


if __name__ == "__main__":
    main()
