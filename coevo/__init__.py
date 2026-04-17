"""
CoEvoSkills PPT 协同进化系统 v2.0

基于 CoEvoSkills (arXiv:2604.01687v2) 的协同进化验证架构。
生产者智能体设计PPT，评估者智能体评估质量，循环进化直至收敛。

核心算法 (Algorithm 1):
  Input:  需求简报 I, 场景 S, 进化轮次 N=5, 通过阈值 T=7.5
  Loop:   Producer.design() → Evaluator.evaluate() → if passed: done
          else: diagnose feedback → accumulate context → Producer.improve()
  Output: best_config (最优PPT配置)
"""
