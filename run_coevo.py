#!/usr/bin/env python3
"""
CoEvoSkills PPT 协同进化 - CLI 入口

用法:
  python run_coevo.py --brief "AI产品路演" --scenario product
  python run_coevo.py --brief "年终总结" --scenario summary --provider template
  python run_coevo.py --brief "论文答辩" --scenario academic --theme deep_ocean
  python run_coevo.py --list-scenarios
"""

import argparse
import json
import sys
import os


def main():
    parser = argparse.ArgumentParser(
        description="CoEvoSkills PPT 协同进化系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
场景列表:
  product     - 产品路演/产品发布
  business    - 商务汇报/工作总结
  academic    - 论文答辩/开题报告
  work_report - 述职报告
  company     - 公司介绍
  marketing   - 营销策划
  personal    - 个人简历/自我介绍
  training    - 培训课件
  tech        - 技术分享/网络科技
  summary     - 年终总结/总结汇报

示例:
  python run_coevo.py --brief "AI产品路演" --scenario product
  python run_coevo.py --brief "2026年终总结" --scenario summary --rounds 3
        """,
    )
    parser.add_argument("--brief", type=str, help="PPT主题/需求简报")
    parser.add_argument("--scenario", type=str, default="product",
                        help="场景类型 (默认: product)")
    parser.add_argument("--theme", type=str, default=None,
                        help="指定主题 (deep_ocean/sunset/forest/corporate/minimal)")
    parser.add_argument("--family", type=str, default=None,
                        help="指定模板族 (elegant/geometric/bold/minimalist/tech)")
    parser.add_argument("--no-commit", action="store_true",
                        help="跳过 git 自动提交")
    parser.add_argument("--provider", type=str, default="template",
                        help="内容提供者 (template/claude/openai)")
    parser.add_argument("--api-key", type=str, default=None,
                        help="LLM API密钥 (provider非template时需要)")
    parser.add_argument("--rounds", type=int, default=5,
                        help="最大进化轮次 (默认: 5)")
    parser.add_argument("--threshold", type=float, default=7.5,
                        help="通过阈值 (默认: 7.5)")
    parser.add_argument("--output", type=str, default=None,
                        help="输出PPT文件路径")
    parser.add_argument("--log", type=str, default=None,
                        help="进化日志输出路径 (JSON)")
    parser.add_argument("--list-scenarios", action="store_true",
                        help="列出所有可用场景")

    args = parser.parse_args()

    # 列出场景
    if args.list_scenarios:
        from coevo.skills import list_scenarios
        print("\n可用场景:\n")
        for s in list_scenarios():
            print(f"  {s['key']:12s} - {s['desc']}")
        print()
        return

    # 必须指定brief
    if not args.brief:
        parser.error("请使用 --brief 指定PPT主题")

    # 导入模块
    from coevo.producer import ProducerAgent
    from coevo.evaluator import EvaluatorAgent
    from coevo.orchestrator import CoEvoOrchestrator

    # 创建组件
    producer = ProducerAgent(provider=args.provider, api_key=args.api_key)
    evaluator = EvaluatorAgent(provider=args.provider, api_key=args.api_key,
                                threshold=args.threshold)
    orchestrator = CoEvoOrchestrator(
        producer=producer, evaluator=evaluator,
        max_rounds=args.rounds, threshold=args.threshold,
        provider=args.provider, api_key=args.api_key,
    )

    # 运行协同进化
    print(f"[CoEvo] Starting: brief='{args.brief}' scenario={args.scenario}")
    result = orchestrator.evolve(
        brief=args.brief,
        scenario=args.scenario,
        theme=args.theme,
        family=args.family,
    )

    # 生成PPT (归档路径)
    from coevo.archiver import OutputArchiver
    output_path = args.output or OutputArchiver.archive_path(
        scenario=args.scenario,
        family=result["best_config"].get("family", "elegant"),
        score=result["best_score"],
        converged=result.get("converged", False),
        rounds=result["total_rounds"],
    )
    try:
        orchestrator.generate_ppt(output_path=output_path)
        print(f"[CoEvo] PPT saved: {output_path}")
    except Exception as e:
        print(f"[CoEvo] PPT generation error: {e}")

    orchestrator.print_report()

    # 保存进化日志 (归档)
    log_path = args.log or OutputArchiver.archive_log(scenario=args.scenario)
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"[CoEvo] Log saved: {log_path}")

    # Git 自动提交
    if not args.no_commit:
        from coevo.git_utils import auto_commit
        commit_msg = auto_commit(
            work_dir=os.path.dirname(__file__),
            scenario=args.scenario,
            family=result["best_config"].get("family", "elegant"),
            score=result["best_score"],
            rounds=result["total_rounds"],
            converged=result.get("converged", False),
            output_path=output_path,
            log_path=log_path,
        )
        print(f"[CoEvo] Git: {commit_msg}")

    # 返回状态码
    sys.exit(0 if result.get("converged") else 1)


if __name__ == "__main__":
    main()
