"""
可进化规则引擎 - CoEvoSkills Meta-Skill 层

设计规则本身也是进化的对象:
  - 主题规则: 可以发现新配色组合
  - 布局规则: 可以发现新的页面序列模式
  - API模式: 可以发现新的参数组合和调用约定
  - 场景映射: 可以发现新的场景-规则关联

规则进化遵循 CoEvoSkills 的协同进化机制:
  1. Producer 使用当前规则生成配置
  2. Evaluator 评估配置质量
  3. 如果配置质量停滞，规则本身成为进化目标
  4. Producer 提议规则修改 (RuleMutation)
  5. Evaluator 独立验证规则修改的效果
  6. 只有带来质量提升的规则修改才会被采纳

规则版本追踪:
  rules_v0 → rules_v1 → ... → rules_vN
  每个 version 记录变更原因和效果
"""

import copy
import json
import os
import random
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime


# ============================================================
# 主题规则 (可进化)
# ============================================================

@dataclass
class ThemeRule:
    """主题配色规则"""
    name: str
    primary: str
    accent: str
    bg_dark: str
    mood: str              # 情感标签: professional/creative/calm/energetic/minimal
    fit_scenarios: List[str] = field(default_factory=list)
    score_history: List[float] = field(default_factory=list)

    def record_usage(self, score: float):
        self.score_history.append(score)

    def avg_score(self) -> float:
        return sum(self.score_history) / len(self.score_history) if self.score_history else 0.0


# 初始主题规则 (来自 design_system.py)
DEFAULT_THEME_RULES = {
    "deep_ocean": ThemeRule(
        name="deep_ocean", primary="#1B2A4A", accent="#00D4AA",
        bg_dark="#0B1420", mood="professional",
        fit_scenarios=["product", "academic", "tech", "business"],
    ),
    "sunset": ThemeRule(
        name="sunset", primary="#2D1B69", accent="#FF6B35",
        bg_dark="#1A0F3E", mood="creative",
        fit_scenarios=["marketing", "summary", "product"],
    ),
    "forest": ThemeRule(
        name="forest", primary="#1B4332", accent="#D4A373",
        bg_dark="#0D2818", mood="calm",
        fit_scenarios=["training", "academic", "personal"],
    ),
    "corporate": ThemeRule(
        name="corporate", primary="#1B365D", accent="#C4A35A",
        bg_dark="#0F1F38", mood="professional",
        fit_scenarios=["business", "work_report", "company"],
    ),
    "minimal": ThemeRule(
        name="minimal", primary="#2C2C2C", accent="#FF3366",
        bg_dark="#1A1A1A", mood="minimal",
        fit_scenarios=["personal", "tech", "product"],
    ),
}


# ============================================================
# 布局序列规则 (可进化)
# ============================================================

@dataclass
class LayoutSequenceRule:
    """场景布局序列规则"""
    scenario: str
    sequences: List[List[str]] = field(default_factory=list)  # 多种可选序列
    min_slides: int = 5
    max_slides: int = 12
    score_history: List[float] = field(default_factory=list)

    def pick_sequence(self) -> List[str]:
        if not self.sequences:
            return ["cover", "section", "data", "timeline", "end"]
        # 优先选择历史评分高的序列
        if self.score_history and len(self.score_history) == len(self.sequences):
            best_idx = self.score_history.index(max(self.score_history))
            return copy.deepcopy(self.sequences[best_idx])
        return copy.deepcopy(random.choice(self.sequences))

    def add_sequence(self, sequence: List[str], score: float = 0.0):
        if sequence not in self.sequences:
            self.sequences.append(sequence)
            self.score_history.append(score)


# 初始布局序列规则
DEFAULT_LAYOUT_RULES = {
    "product": LayoutSequenceRule(
        scenario="product",
        sequences=[
            ["cover", "problem", "solution", "data", "comparison", "team", "timeline", "end"],
            ["cover", "section", "problem", "solution", "data", "comparison", "timeline", "end"],
            ["cover", "problem", "quote", "solution", "data", "comparison", "team", "end"],
        ],
    ),
    "business": LayoutSequenceRule(
        scenario="business",
        sequences=[
            ["cover", "section", "data", "comparison", "section", "timeline", "quote", "end"],
            ["cover", "data", "solution", "comparison", "timeline", "end"],
        ],
    ),
    "academic": LayoutSequenceRule(
        scenario="academic",
        sequences=[
            ["cover", "section", "problem", "solution", "data", "timeline", "quote", "end"],
            ["cover", "section", "problem", "solution", "data", "comparison", "timeline", "end"],
        ],
    ),
    "summary": LayoutSequenceRule(
        scenario="summary",
        sequences=[
            ["cover", "section", "data", "solution", "quote", "section", "timeline", "end"],
            ["cover", "data", "solution", "timeline", "quote", "end"],
        ],
    ),
    "tech": LayoutSequenceRule(
        scenario="tech",
        sequences=[
            ["cover", "section", "problem", "solution", "comparison", "data", "end"],
            ["cover", "problem", "solution", "data", "comparison", "quote", "end"],
        ],
    ),
}

# 其他场景使用默认规则
for _sc in ["work_report", "company", "marketing", "personal", "training"]:
    DEFAULT_LAYOUT_RULES.setdefault(_sc, LayoutSequenceRule(
        scenario=_sc,
        sequences=[
            ["cover", "section", "data", "solution", "timeline", "end"],
            ["cover", "data", "solution", "timeline", "quote", "end"],
        ],
    ))


# ============================================================
# API 调用模式规则 (可进化)
# ============================================================

@dataclass
class APIPatternRule:
    """API参数组合规则"""
    name: str
    description: str
    parameter_hints: Dict[str, Any] = field(default_factory=dict)
    score_history: List[float] = field(default_factory=list)


# 初始 API 模式
DEFAULT_API_PATTERNS = {
    "comparison_highlight": APIPatternRule(
        name="comparison_highlight",
        description="对比页高亮列: 产品场景高亮'我们'列(索引2), 竞品对比高亮col1",
        parameter_hints={
            "product": {"highlight_col": 2},
            "default": {"highlight_col": 1},
        },
    ),
    "quote_dark_mode": APIPatternRule(
        name="quote_dark_mode",
        description="引用页: 深色主题用dark=True, 浅色主题用dark=False",
        parameter_hints={
            "deep_ocean": {"dark": True},
            "sunset": {"dark": True},
            "forest": {"dark": True},
            "corporate": {"dark": False},
            "minimal": {"dark": True},
        },
    ),
    "data_metrics_count": APIPatternRule(
        name="data_metrics_count",
        description="数据页指标数量: 推荐4个(完整), 最少3个",
        parameter_hints={"recommended": 4, "minimum": 3},
    ),
    "stat_count": APIPatternRule(
        name="stat_count",
        description="问题页统计数量: 推荐3个",
        parameter_hints={"recommended": 3},
    ),
}


# ============================================================
# 规则变异 (Rule Mutation)
# ============================================================

@dataclass
class RuleMutation:
    """规则变异记录"""
    mutation_type: str        # "theme" | "layout_sequence" | "api_pattern" | "scenario_mapping"
    target: str               # 目标规则名
    action: str               # "add" | "modify" | "swap" | "reorder"
    before: Any               # 变更前
    after: Any                # 变更后
    reason: str               # 变更原因
    round_num: int = 0
    score_delta: float = 0.0  # 变更带来的分数变化
    accepted: bool = False


# ============================================================
# 可进化规则引擎
# ============================================================

class EvolvableRulesEngine:
    """
    可进化规则引擎 - 管理所有可进化的设计规则

    核心思路:
      1. 初始规则来自 design_system.py 和人工经验
      2. 每次 PPT 生成后，记录规则使用效果
      3. 当 PPT 进化停滞时，触发规则进化
      4. 规则变异只有在下一轮 PPT 评估中带来提升才被采纳
    """

    def __init__(self):
        self.themes: Dict[str, ThemeRule] = copy.deepcopy(DEFAULT_THEME_RULES)
        self.layout_sequences: Dict[str, LayoutSequenceRule] = copy.deepcopy(DEFAULT_LAYOUT_RULES)
        self.api_patterns: Dict[str, APIPatternRule] = copy.deepcopy(DEFAULT_API_PATTERNS)
        self.mutations: List[RuleMutation] = []
        self.version: int = 0

    def get_theme_for_scenario(self, scenario: str) -> str:
        """根据场景获取最优主题"""
        candidates = [
            (name, rule) for name, rule in self.themes.items()
            if scenario in rule.fit_scenarios
        ]
        if not candidates:
            candidates = list(self.themes.items())

        # 优先选择历史评分最高的
        candidates.sort(key=lambda x: x[1].avg_score(), reverse=True)
        return candidates[0][0]

    def get_layout_sequence(self, scenario: str) -> List[str]:
        """根据场景获取最优布局序列"""
        if scenario in self.layout_sequences:
            return self.layout_sequences[scenario].pick_sequence()
        # 回退: 使用默认序列
        return ["cover", "section", "data", "solution", "timeline", "end"]

    def get_api_hint(self, pattern_name: str, context: str = "default") -> Any:
        """获取API参数提示"""
        if pattern_name in self.api_patterns:
            hints = self.api_patterns[pattern_name].parameter_hints
            return hints.get(context, hints.get("default"))
        return None

    def record_theme_usage(self, theme_name: str, score: float):
        """记录主题使用效果"""
        if theme_name in self.themes:
            self.themes[theme_name].record_usage(score)

    def record_sequence_usage(self, scenario: str, sequence: List[str], score: float):
        """记录布局序列使用效果"""
        if scenario in self.layout_sequences:
            rule = self.layout_sequences[scenario]
            seq_key = str(sequence)
            for i, seq in enumerate(rule.sequences):
                if str(seq) == seq_key:
                    if i < len(rule.score_history):
                        rule.score_history[i] = max(rule.score_history[i], score)
                    else:
                        rule.score_history.append(score)
                    return
            # 新序列，记录
            rule.add_sequence(sequence, score)

    # ============================================================
    # 规则变异策略
    # ============================================================

    def propose_theme_mutation(self) -> Optional[RuleMutation]:
        """提议主题变异: 调整场景-主题映射"""
        # 找出评分最低的主题-场景组合
        worst_theme = None
        worst_score = float('inf')
        for name, rule in self.themes.items():
            avg = rule.avg_score()
            if 0 < avg < worst_score:
                worst_score = avg
                worst_theme = name

        if worst_theme is None:
            return None

        # 建议交换场景映射
        theme = self.themes[worst_theme]
        old_scenarios = copy.deepcopy(theme.fit_scenarios)

        # 从其他主题借一个场景
        for name, other in self.themes.items():
            if name != worst_theme and other.fit_scenarios:
                borrowed = other.fit_scenarios[0]
                if borrowed not in theme.fit_scenarios:
                    theme.fit_scenarios.append(borrowed)
                    return RuleMutation(
                        mutation_type="theme",
                        target=worst_theme,
                        action="modify",
                        before=old_scenarios,
                        after=copy.deepcopy(theme.fit_scenarios),
                        reason=f"Theme '{worst_theme}' avg score {worst_score:.1f}, borrowed scenario '{borrowed}' from '{name}'",
                    )
        return None

    def propose_layout_mutation(self, scenario: str) -> Optional[RuleMutation]:
        """提议布局序列变异: 添加新序列"""
        if scenario not in self.layout_sequences:
            return None

        rule = self.layout_sequences[scenario]
        if not rule.sequences:
            return None

        # 基于现有序列变异
        base = copy.deepcopy(rule.sequences[0])
        mutation_type = random.choice(["insert", "swap", "reorder"])

        if mutation_type == "insert":
            # 在中间位置插入一个 quote 或 section
            insert_pos = random.randint(1, len(base) - 2)
            insert_layout = random.choice(["quote", "section"])
            base.insert(insert_pos, insert_layout)

        elif mutation_type == "swap":
            # 交换两个相邻布局
            pos = random.randint(1, len(base) - 3)
            base[pos], base[pos + 1] = base[pos + 1], base[pos]

        elif mutation_type == "reorder":
            # 打乱中间段落
            if len(base) > 4:
                middle = base[1:-1]
                random.shuffle(middle)
                base = [base[0]] + middle + [base[-1]]

        old_sequences = copy.deepcopy(rule.sequences)
        if str(base) not in [str(s) for s in rule.sequences]:
            rule.add_sequence(base)
            return RuleMutation(
                mutation_type="layout_sequence",
                target=scenario,
                action="add",
                before=old_sequences,
                after=copy.deepcopy(rule.sequences),
                reason=f"Added new layout sequence variant for '{scenario}' via {mutation_type}",
            )
        return None

    def propose_api_mutation(self) -> Optional[RuleMutation]:
        """提议API模式变异"""
        # 随机调整一个参数提示
        pattern_name = random.choice(list(self.api_patterns.keys()))
        pattern = self.api_patterns[pattern_name]

        old_hints = copy.deepcopy(pattern.parameter_hints)

        if pattern_name == "data_metrics_count":
            # 尝试不同的推荐数量
            new_count = random.choice([3, 4, 5])
            pattern.parameter_hints["recommended"] = new_count
        elif pattern_name == "comparison_highlight":
            # 尝试不同的高亮列
            for key in pattern.parameter_hints:
                pattern.parameter_hints[key]["highlight_col"] = random.randint(1, 3)

        return RuleMutation(
            mutation_type="api_pattern",
            target=pattern_name,
            action="modify",
            before=old_hints,
            after=copy.deepcopy(pattern.parameter_hints),
            reason=f"Adjusted API pattern '{pattern_name}' parameters",
        )

    def apply_mutation(self, mutation: RuleMutation, accepted: bool):
        """应用或回滚变异"""
        mutation.accepted = accepted
        self.mutations.append(mutation)
        self.version += 1

        if not accepted:
            # 回滚变异
            if mutation.mutation_type == "theme" and mutation.target in self.themes:
                self.themes[mutation.target].fit_scenarios = mutation.before
            elif mutation.mutation_type == "layout_sequence" and mutation.target in self.layout_sequences:
                self.layout_sequences[mutation.target].sequences = mutation.before
            elif mutation.mutation_type == "api_pattern" and mutation.target in self.api_patterns:
                self.api_patterns[mutation.target].parameter_hints = mutation.before

    def get_mutation_report(self) -> List[Dict]:
        """获取变异历史报告"""
        return [
            {
                "type": m.mutation_type,
                "target": m.target,
                "action": m.action,
                "reason": m.reason,
                "accepted": m.accepted,
                "score_delta": m.score_delta,
                "round": m.round_num,
            }
            for m in self.mutations
        ]

    def save(self, path: str):
        """保存当前规则状态"""
        state = {
            "version": self.version,
            "themes": {
                name: {
                    "fit_scenarios": t.fit_scenarios,
                    "avg_score": t.avg_score(),
                    "usage_count": len(t.score_history),
                }
                for name, t in self.themes.items()
            },
            "layout_sequences": {
                name: {
                    "sequences": s.sequences,
                    "min_slides": s.min_slides,
                    "max_slides": s.max_slides,
                }
                for name, s in self.layout_sequences.items()
            },
            "api_patterns": {
                name: {
                    "hints": p.parameter_hints,
                    "description": p.description,
                }
                for name, p in self.api_patterns.items()
            },
            "mutations": self.get_mutation_report(),
        }
        os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load(self, path: str):
        """加载规则状态"""
        if not os.path.exists(path):
            return
        with open(path, "r", encoding="utf-8") as f:
            state = json.load(f)

        self.version = state.get("version", 0)

        for name, data in state.get("themes", {}).items():
            if name in self.themes:
                self.themes[name].fit_scenarios = data.get("fit_scenarios", self.themes[name].fit_scenarios)

        for name, data in state.get("layout_sequences", {}).items():
            if name in self.layout_sequences:
                self.layout_sequences[name].sequences = data.get("sequences", self.layout_sequences[name].sequences)

        for name, data in state.get("api_patterns", {}).items():
            if name in self.api_patterns:
                self.api_patterns[name].parameter_hints = data.get("hints", self.api_patterns[name].parameter_hints)
