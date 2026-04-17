"""
协同进化编排器 - CoEvoSkills Algorithm 1 + 规则进化

核心逻辑:
  1. 初始化上下文 C = (brief, meta_skill)
  2. 循环 N 轮:
     a. producer.design() / producer.improve() -> ppt_config
     b. evaluator.evaluate() -> feedback
     c. 记录规则使用效果
     d. 追踪 best_config
     e. if passed -> 返回
     f. if stagnant -> 先尝试规则进化, 再算法替代
     g. else -> 继续进化
  3. 返回 best_config + 进化日志 + 规则变异历史

参数:
  N = max_rounds     (默认 5)
  T = threshold      (默认 7.5)
  B = context_cap    (默认 10 条)
  停滞窗口 = 3
  停滞阈值 = 0.3
"""

import copy
import time
import json
import os
import random
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

from coevo.producer import ProducerAgent, _slide_type
from coevo.evaluator import EvaluatorAgent, EvaluatorFeedback
from coevo.rules_engine import EvolvableRulesEngine, RuleMutation


@dataclass
class EvolutionRound:
    """单轮进化记录"""
    round_num: int
    score: float
    passed: bool
    severity: str
    theme: str
    slide_count: int
    layout_types: List[str]
    dimensions: Dict[str, int]
    improvements: List[str] = field(default_factory=list)
    duration_ms: int = 0


class CoEvoOrchestrator:
    """协同进化编排器 - 管理完整进化循环"""

    def __init__(self, producer: ProducerAgent = None,
                 evaluator: EvaluatorAgent = None,
                 max_rounds: int = 5,
                 threshold: float = 7.5,
                 provider: str = "template",
                 api_key: str = None):
        self.producer = producer or ProducerAgent(provider=provider, api_key=api_key)
        self.evaluator = evaluator or EvaluatorAgent(provider=provider, api_key=api_key,
                                                      threshold=threshold)
        self.max_rounds = max_rounds
        self.threshold = threshold
        self.provider = provider
        self.api_key = api_key

        # 可进化规则引擎
        self.rules = EvolvableRulesEngine()

        # Best snapshot tracking (Algorithm 1, Lines 25-26)
        self.best_config: Optional[Dict] = None
        self.best_score: float = 0.0

        # 进化日志
        self.evolution_log: List[EvolutionRound] = []

    def evolve(self, brief: str, scenario: str = "product",
               theme: str = None, family: str = None) -> Dict[str, Any]:
        """
        运行协同进化循环 (Algorithm 1)。

        Returns:
            dict with keys: best_config, best_score, log, total_rounds, converged
        """
        self.best_config = None
        self.best_score = 0.0
        self.evolution_log = []

        # 初始设计 (Algorithm 1, Line 7) - 使用规则引擎选择主题
        if theme is None:
            theme = self.rules.get_theme_for_scenario(scenario)
        config = self.producer.design(brief, scenario, theme, family=family)
        print(f"\n[CoEvo] Round 0: Initial design ({len(config['slides'])} slides, theme={config['theme']})")

        for round_num in range(1, self.max_rounds + 1):
            t_start = time.time()

            # Step 1: 评估 (Algorithm 1, Line 10)
            feedback = self.evaluator.evaluate(config)

            # Step 1.5: 记录规则使用效果
            self.rules.record_theme_usage(config.get("theme", ""), feedback.overall_score)
            seq = [_slide_type(s) for s in config.get("slides", [])]
            self.rules.record_sequence_usage(scenario, seq, feedback.overall_score)

            # Step 2: 记录本轮
            round_record = EvolutionRound(
                round_num=round_num,
                score=feedback.overall_score,
                passed=feedback.passed,
                severity=feedback.severity,
                theme=config.get("theme", ""),
                slide_count=len(config.get("slides", [])),
                layout_types=[_slide_type(s) for s in config.get("slides", [])],
                dimensions=copy.deepcopy(feedback.dimensions),
                improvements=feedback.suggestions[:3],
            )

            print(f"[CoEvo] Round {round_num}: "
                  f"score={feedback.overall_score:.1f} "
                  f"({'PASS' if feedback.passed else 'FAIL'}) "
                  f"severity={feedback.severity} "
                  f"weakest={feedback.weakest_dimension}")

            # Step 3: 更新 best snapshot (Algorithm 1, Lines 25-26)
            if feedback.overall_score > self.best_score:
                self.best_score = feedback.overall_score
                self.best_config = copy.deepcopy(config)
                print(f"[CoEvo]   ^ New best: {self.best_score:.1f}")

            # Step 4: 检查是否通过 (Algorithm 1, Lines 23-24)
            if feedback.passed:
                round_record.duration_ms = int((time.time() - t_start) * 1000)
                self.evolution_log.append(round_record)
                print(f"[CoEvo] [PASS] Converged at round {round_num}!")
                return self._build_result(converged=True, rounds=round_num)

            # Step 5: 检测停滞 → 先尝试规则进化, 再算法替代
            scores = [r.score for r in self.evolution_log[-3:]] + [feedback.overall_score]
            if self._is_stagnant(scores):
                # 5a: 尝试规则进化 (evolve rules before config)
                mutated = self._try_rule_evolution(scenario, round_num)
                if mutated:
                    print(f"[CoEvo]   [!] Score stagnant, evolving rules first")
                else:
                    print(f"[CoEvo]   [!] Score stagnant, triggering algorithm substitution")
                    config = self._algorithm_substitution(config, feedback)
            else:
                # Step 6: 正常改进 (Algorithm 1, Lines 17-20)
                config = self.producer.improve(config, feedback.to_dict())

            round_record.duration_ms = int((time.time() - t_start) * 1000)
            self.evolution_log.append(round_record)

        # 达到最大轮次，返回 best_config
        print(f"[CoEvo] Max rounds ({self.max_rounds}) reached. Best score: {self.best_score:.1f}")
        return self._build_result(converged=False, rounds=self.max_rounds)

    def _is_stagnant(self, scores: List[float], threshold: float = 0.3) -> bool:
        """检测分数停滞 — 需要至少2轮历史且分数无实质变化"""
        if len(scores) < 2:
            return False
        # 使用最近2-3轮的分数
        recent = scores[-3:] if len(scores) >= 3 else scores[-2:]
        score_range = max(recent) - min(recent)
        # 停滞条件: 分数差 < 阈值 且 未通过阈值
        return score_range < threshold and max(recent) < self.threshold

    def _try_rule_evolution(self, scenario: str, round_num: int) -> bool:
        """尝试规则进化 - 当PPT进化停滞时进化规则本身"""
        mutation = None
        rand = random.random()

        if rand < 0.4:
            mutation = self.rules.propose_layout_mutation(scenario)
        elif rand < 0.7:
            mutation = self.rules.propose_theme_mutation()
        else:
            mutation = self.rules.propose_api_mutation()

        if mutation:
            mutation.round_num = round_num
            # 预采纳: 下一轮评估后根据分数变化决定是否保留
            self.rules.apply_mutation(mutation, accepted=True)
            print(f"[CoEvo]     Rule evolved: {mutation.mutation_type}/{mutation.action} on {mutation.target}")
            print(f"[CoEvo]     Reason: {mutation.reason}")
            return True
        return False

    def _algorithm_substitution(self, config: Dict, feedback: EvaluatorFeedback) -> Dict:
        """算法替代 - 强制切换设计策略"""
        config = copy.deepcopy(config)

        # 换一个完全不同的主题
        from coevo.producer import ALL_THEMES
        current = config.get("theme", "deep_ocean")
        config["theme"] = [t for t in ALL_THEMES if t != current][0]

        # 根据最弱维度强制改进
        weakest = feedback.weakest_dimension
        slides = config["slides"]

        if weakest == "innovation":
            # 在中间插入一个引用页
            mid = len(slides) // 2
            slides.insert(mid, {
                "layout": "quote",
                "data": {"quote": "创新是引领发展的第一动力。", "author": "", "source": "", "dark": True}
            })
        elif weakest == "hierarchy":
            # 在中间添加section分隔
            if len(slides) > 4:
                mid = len(slides) // 2
                slides.insert(mid, {
                    "layout": "section",
                    "data": {"section_num": "02", "title": "深入探讨", "subtitle": ""}
                })
        elif weakest == "readability":
            # 确保data页有足够指标
            for s in slides:
                if s.get("layout") == "data":
                    metrics = s.get("data", {}).get("metrics", [])
                    while len(metrics) < 4:
                        metrics.append({"value": "N/A", "label": "待补充", "change": ""})
                    s["data"]["metrics"] = metrics

        config["slides"] = slides
        return config

    def _build_result(self, converged: bool, rounds: int) -> Dict:
        """构建最终结果"""
        return {
            "best_config": self.best_config,
            "best_score": self.best_score,
            "converged": converged,
            "total_rounds": rounds,
            "rules_version": self.rules.version,
            "rule_mutations": self.rules.get_mutation_report(),
            "log": [
                {
                    "round": r.round_num,
                    "score": r.score,
                    "passed": r.passed,
                    "severity": r.severity,
                    "theme": r.theme,
                    "slide_count": r.slide_count,
                    "layouts": r.layout_types,
                    "dimensions": r.dimensions,
                    "improvements": r.improvements,
                    "duration_ms": r.duration_ms,
                }
                for r in self.evolution_log
            ],
        }

    def generate_ppt(self, config: Dict = None, output_path: str = "output.pptx") -> str:
        """用最优配置生成PPT文件"""
        config = config or self.best_config
        if not config:
            raise ValueError("没有可用的PPT配置")

        from generator import PitchDeckGenerator

        gen = PitchDeckGenerator(
            theme=config.get("theme", "deep_ocean"),
            title=config.get("brief", "Presentation"),
            family=config.get("family"),
        )

        for slide_def in config.get("slides", []):
            # 组合格式: {"template": "...", "regions": {...}}
            if "template" in slide_def:
                gen.add_composed(
                    template=slide_def["template"],
                    regions=slide_def.get("regions"),
                    style=slide_def.get("style"),
                )
                continue

            # 传统格式: {"layout": "...", "data": {...}}
            layout = slide_def.get("layout", "")
            data = slide_def.get("data", {})

            if layout == "cover":
                gen.add_cover(**data)
            elif layout == "problem":
                gen.add_problem(**data)
            elif layout == "solution":
                gen.add_solution(**data)
            elif layout == "data":
                gen.add_data(**data)
            elif layout == "team":
                gen.add_team(**data)
            elif layout == "timeline":
                gen.add_timeline(**data)
            elif layout == "comparison":
                gen.add_comparison(**data)
            elif layout == "quote":
                gen.add_quote(**data)
            elif layout == "section":
                gen.add_section(**data)
            elif layout == "chart":
                gen.add_chart(**data)
            elif layout == "image_hero":
                gen.add_image_hero(**data)
            elif layout == "process":
                gen.add_process(**data)
            elif layout == "funnel":
                gen.add_funnel(**data)
            elif layout == "cycle":
                gen.add_cycle(**data)
            elif layout == "pyramid":
                gen.add_pyramid(**data)
            elif layout == "matrix":
                gen.add_matrix(**data)
            elif layout == "end":
                gen.add_end(**data)

        gen.save(output_path)
        return output_path

    def print_report(self):
        """打印进化报告"""
        if not self.evolution_log:
            print("[CoEvo] No evolution log available.")
            return

        print("\n" + "=" * 60)
        print("CoEvoSkills 协同进化报告")
        print("=" * 60)

        for r in self.evolution_log:
            status = "[PASS]" if r.passed else "[FAIL]"
            print(f"\n  Round {r.round_num}: {r.score:.1f} {status}")
            print(f"    Theme: {r.theme}")
            print(f"    Slides: {r.slide_count} pages ({len(set(r.layout_types))} layouts)")
            dims = " | ".join(f"{k}={v}" for k, v in r.dimensions.items())
            print(f"    Dims: {dims}")
            if r.improvements:
                for imp in r.improvements[:2]:
                    print(f"    → {imp}")

        print(f"\n  Best Score: {self.best_score:.1f}")
        print(f"  Converged: {'Yes' if self.evolution_log and self.evolution_log[-1].passed else 'No'}")
        if self.rules.mutations:
            print(f"\n  Rule Evolutions (v{self.rules.version}):")
            for m in self.rules.mutations:
                print(f"    [{m.mutation_type}] {m.target}: {m.action} - {m.reason[:60]}")
        print("=" * 60)
