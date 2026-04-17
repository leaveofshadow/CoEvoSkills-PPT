"""
评估者智能体 - CoEvoSkills Surrogate Verifier

核心职责:
  1. 独立评估PPT配置质量 (5维度)
  2. 遵循信息隔离原则：只看PPT配置，不看生产者推理
  3. 生成详细诊断反馈 (失败测试+根因分析+改进建议)
  4. 支持测试升级 (Test Escalation)：每轮增加更严格的评估标准

评估维度 (0-10分):
  1. hierarchy    - 视觉层级 (信息架构的清晰度)
  2. readability  - 可读性 (内容丰富度和表达力)
  3. consistency  - 一致性 (设计完整性)
  4. innovation   - 创新性 (创意元素和惊喜感)
  5. scenario_fit - 场景匹配度 (与目标场景的契合程度)

v2: 差异化评分系统
  - 基线分从5开始，通过质量表现逐步提升
  - 内容质量评估 (文案长度、数据丰富度、叙事完整性)
  - 场景特定权重配置
  - 创新维度细化 (布局组合创意、内容惊喜度)
"""

import copy
import math
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


def _slide_type(slide: dict) -> str:
    """统一获取 slide 类型标识。传统→layout名，组合→'composed:template名'"""
    if "template" in slide:
        return f"composed:{slide['template']}"
    return slide.get("layout", "")


# ============================================================
# 场景维度权重 — 不同场景对各维度的重视程度不同
# ============================================================
SCENARIO_WEIGHTS = {
    "product":     {"hierarchy": 0.20, "readability": 0.20, "consistency": 0.15, "innovation": 0.20, "scenario_fit": 0.25},
    "business":    {"hierarchy": 0.25, "readability": 0.25, "consistency": 0.20, "innovation": 0.10, "scenario_fit": 0.20},
    "academic":    {"hierarchy": 0.20, "readability": 0.30, "consistency": 0.15, "innovation": 0.10, "scenario_fit": 0.25},
    "work_report": {"hierarchy": 0.25, "readability": 0.25, "consistency": 0.20, "innovation": 0.10, "scenario_fit": 0.20},
    "company":     {"hierarchy": 0.20, "readability": 0.20, "consistency": 0.20, "innovation": 0.15, "scenario_fit": 0.25},
    "marketing":   {"hierarchy": 0.15, "readability": 0.20, "consistency": 0.15, "innovation": 0.25, "scenario_fit": 0.25},
    "personal":    {"hierarchy": 0.15, "readability": 0.20, "consistency": 0.15, "innovation": 0.25, "scenario_fit": 0.25},
    "training":    {"hierarchy": 0.25, "readability": 0.30, "consistency": 0.20, "innovation": 0.10, "scenario_fit": 0.15},
    "tech":        {"hierarchy": 0.20, "readability": 0.25, "consistency": 0.15, "innovation": 0.20, "scenario_fit": 0.20},
    "summary":     {"hierarchy": 0.20, "readability": 0.25, "consistency": 0.20, "innovation": 0.10, "scenario_fit": 0.25},
}

# 场景期望的布局特征
SCENARIO_EXPECTED_LAYOUTS = {
    "product":     {"essential": ["problem", "solution"], "bonus": ["comparison", "team", "timeline", "process", "cycle"]},
    "business":    {"essential": ["data", "timeline"], "bonus": ["comparison", "section", "cycle", "matrix"]},
    "academic":    {"essential": ["problem", "solution"], "bonus": ["data", "timeline", "quote", "pyramid"]},
    "work_report": {"essential": ["data", "solution"], "bonus": ["timeline", "section", "process"]},
    "company":     {"essential": ["data", "team"], "bonus": ["timeline", "solution", "pyramid", "cycle"]},
    "marketing":   {"essential": ["problem", "solution"], "bonus": ["data", "timeline", "funnel", "process"]},
    "personal":    {"essential": ["data", "timeline"], "bonus": ["quote", "solution", "pyramid"]},
    "training":    {"essential": ["problem", "solution"], "bonus": ["quote", "section", "process", "cycle"]},
    "tech":        {"essential": ["problem", "solution"], "bonus": ["comparison", "data", "pyramid", "matrix"]},
    "summary":     {"essential": ["data", "timeline"], "bonus": ["section", "quote", "funnel", "matrix"]},
}

# 场景期望的页面数量范围
SCENARIO_SLIDE_RANGES = {
    "product":     (7, 10),
    "business":    (6, 10),
    "academic":    (7, 12),
    "work_report": (6, 9),
    "company":     (6, 10),
    "marketing":   (6, 9),
    "personal":    (4, 7),
    "training":    (6, 10),
    "tech":        (6, 10),
    "summary":     (7, 10),
}

# 组合模板→场景适配度 (0.0-1.0)
COMPOSED_TEMPLATE_FIT = {
    "dashboard_4": {"product": 0.7, "business": 1.0, "academic": 0.4, "work_report": 0.9,
                    "company": 0.8, "marketing": 0.5, "personal": 0.3, "training": 0.5,
                    "tech": 0.6, "summary": 0.9},
    "2col":        {"product": 0.9, "business": 0.7, "academic": 0.7, "work_report": 0.6,
                    "company": 0.6, "marketing": 0.7, "personal": 0.8, "training": 0.5,
                    "tech": 0.9, "summary": 0.6},
    "sidebar":     {"product": 0.5, "business": 0.6, "academic": 0.5, "work_report": 0.7,
                    "company": 0.5, "marketing": 0.4, "personal": 0.4, "training": 0.9,
                    "tech": 0.8, "summary": 0.5},
    "hero_grid":   {"product": 0.6, "business": 0.5, "academic": 0.4, "work_report": 0.5,
                    "company": 0.8, "marketing": 0.9, "personal": 0.5, "training": 0.4,
                    "tech": 0.5, "summary": 0.8},
    "full":        {"product": 0.5, "business": 0.5, "academic": 0.6, "work_report": 0.5,
                    "company": 0.5, "marketing": 0.6, "personal": 0.6, "training": 0.6,
                    "tech": 0.5, "summary": 0.5},
}

# 组件→场景适配度 (0.0-1.0)
COMPOSED_COMPONENT_FIT = {
    "comparison_table": {"product": 0.9, "tech": 0.8, "business": 0.7, "marketing": 0.6},
    "process_flow":     {"training": 0.9, "tech": 0.8, "work_report": 0.7, "product": 0.6},
    "timeline_bar":     {"summary": 0.9, "academic": 0.8, "product": 0.7, "company": 0.7},
    "funnel_diagram":   {"marketing": 0.9, "product": 0.5},
    "cycle_diagram":    {"training": 0.7, "business": 0.6, "product": 0.6},
    "pyramid_diagram":  {"tech": 0.8, "academic": 0.7, "company": 0.6},
    "team_cards":       {"company": 0.9, "product": 0.8},
    "insight_cards":    {"marketing": 0.7, "tech": 0.7, "product": 0.6, "business": 0.6},
    "stat_cards":       {"business": 0.9, "product": 0.8, "summary": 0.8, "company": 0.7},
    "metric_cards":     {"business": 0.9, "work_report": 0.8, "summary": 0.9, "product": 0.7},
    "feature_cards":    {"product": 0.9, "tech": 0.8, "company": 0.7, "marketing": 0.7},
}


@dataclass
class EvaluatorFeedback:
    """评估反馈结构"""
    overall_score: float = 0.0
    passed: bool = False
    dimensions: Dict[str, int] = field(default_factory=dict)
    issues: List[Dict[str, Any]] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    severity: str = "minor"  # critical / major / minor
    round_num: int = 0

    @property
    def weakest_dimension(self) -> str:
        if not self.dimensions:
            return ""
        return min(self.dimensions, key=self.dimensions.get)

    def to_dict(self) -> Dict:
        return {
            "overall_score": self.overall_score,
            "passed": self.passed,
            "dimensions": self.dimensions,
            "issues": self.issues,
            "suggestions": self.suggestions,
            "severity": self.severity,
        }


# 评估规则集 (每轮升级可以增加更多规则)
BASE_RULES = [
    "slides_count",       # 页面数量是否合理
    "layout_diversity",   # 布局多样性
    "cover_exists",       # 必须有封面
    "end_exists",         # 必须有结尾
    "content_completeness",  # 内容字段完整性
    "theme_valid",        # 主题是否有效
    "data_richness",      # 数据页是否有足够指标
    "content_quality",    # 文案质量 (长度、丰富度)
    "narrative_structure", # 叙事结构完整性
]

ESCALATION_RULES_TIER2 = BASE_RULES + [
    "consistency_depth",  # 一致性深度 (字段完备率、联系信息、视觉对称)
    "hierarchy_depth",    # 视觉层级深度 (section分隔、段落划分)
    "stat_quality",       # 统计数据质量 (变化趋势、数据密度)
    "scenario_layouts",   # 场景关键布局是否齐全
    "composed_fit",       # 组合格式场景适配度 (template×scene + component×scene)
]

ESCALATION_RULES_TIER3 = ESCALATION_RULES_TIER2 + [
    "innovation_depth",   # 创新性深度评估
    "audience_match",     # 受众匹配度
    "visual_rhythm",      # 视觉节奏 (信息密度分布)
    "comparison_quality", # 对比页质量
    "timeline_quality",   # 时间线质量
    "content_uniqueness", # 内容独特性 (非模板感)
]


class EvaluatorAgent:
    """评估者智能体 - 独立评估PPT设计质量"""

    def __init__(self, provider: str = "template", api_key: str = None,
                 threshold: float = 7.5):
        self.provider = provider
        self.api_key = api_key
        self.threshold = threshold
        self._round = 0
        self._rules = BASE_RULES.copy()
        self._escalation_history: List[str] = []

    def evaluate(self, config: Dict[str, Any]) -> EvaluatorFeedback:
        """
        评估PPT配置。

        Algorithm 1, Lines 10-11:
          R~(i,j) = R~(x^(i), V^(j))
          if R~ < 1: generate diagnostic F
        """
        self._round += 1

        # 测试升级: 每轮增加更严格的规则
        self._escalate_rules()

        if self.provider == "template":
            return self._rule_based_evaluate(config)
        else:
            return self._llm_evaluate(config)

    def _escalate_rules(self):
        """测试升级 (Test Escalation) - CoEvoSkills Eq.8"""
        if self._round >= 2 and len(self._rules) < len(ESCALATION_RULES_TIER2):
            new_rules = [r for r in ESCALATION_RULES_TIER2 if r not in self._rules]
            if new_rules:
                self._rules.extend(new_rules[:2])
                self._escalation_history.append(f"Round {self._round}: +{new_rules[:2]}")
        elif self._round >= 4 and len(self._rules) < len(ESCALATION_RULES_TIER3):
            new_rules = [r for r in ESCALATION_RULES_TIER3 if r not in self._rules]
            if new_rules:
                self._rules.extend(new_rules[:2])
                self._escalation_history.append(f"Round {self._round}: +{new_rules[:2]}")

    def _rule_based_evaluate(self, config: Dict) -> EvaluatorFeedback:
        """
        基于规则的差异化评估 (template模式) v2

        评分策略: 基线5分，根据设计质量加减分，创造真正的差异化。
        优秀设计可达 8-10，中等 6-7，差 <5。
        """
        slides = config.get("slides", [])
        theme = config.get("theme", "")
        scenario = config.get("scenario", "product")
        brief = config.get("brief", "")

        # 基线分 = 5 (中等偏下起点，需要通过设计质量来提升)
        dims = {
            "hierarchy": 5.0,
            "readability": 5.0,
            "consistency": 5.0,
            "innovation": 4.0,  # 创新基线更低，需要主动争取
            "scenario_fit": 5.0,
        }
        issues = []
        suggestions = []

        layouts_present = [_slide_type(s) for s in slides]
        layouts_set = set(layouts_present)
        has_composed = any("template" in s for s in slides)

        # ────────────────────────────────────────────
        # 规则1: slides_count (场景感知的页面数量评估)
        # ────────────────────────────────────────────
        if "slides_count" in self._rules:
            n = len(slides)
            ideal_min, ideal_max = SCENARIO_SLIDE_RANGES.get(scenario, (6, 10))
            if n < 4:
                dims["hierarchy"] -= 3
                dims["scenario_fit"] -= 2
                issues.append({"dim": "hierarchy", "score": 0,
                               "desc": f"页面严重不足({n}页)，至少需要{ideal_min}页"})
                suggestions.append("增加内容页面，如数据展示、案例分析或路线图")
            elif n < ideal_min:
                dims["hierarchy"] -= 1.5
                dims["scenario_fit"] -= 1
                issues.append({"dim": "hierarchy", "score": 0,
                               "desc": f"页面偏少({n}页)，{scenario}场景建议{ideal_min}-{ideal_max}页"})
                suggestions.append("考虑增加数据展示或时间线页面")
            elif n > ideal_max + 3:
                dims["readability"] -= 1
                issues.append({"dim": "readability", "score": 0,
                               "desc": f"页面过多({n}页)，可能影响注意力"})
                suggestions.append("精简内容，合并相关页面")
            elif ideal_min <= n <= ideal_max:
                # 在理想范围内加分
                dims["hierarchy"] += 1.5
                dims["scenario_fit"] += 1
            else:
                # 略超范围
                dims["hierarchy"] += 0.5

        # ────────────────────────────────────────────
        # 规则2: layout_diversity (更细粒度)
        # ────────────────────────────────────────────
        if "layout_diversity" in self._rules:
            diversity = len(layouts_set)
            if diversity < 3:
                dims["innovation"] -= 2
                dims["readability"] -= 1
                issues.append({"dim": "innovation", "score": 0,
                               "desc": f"布局多样性不足(仅{diversity}种)，视觉单调"})
                suggestions.append("尝试使用 quote、section、comparison 等不同布局")
            elif diversity == 3:
                dims["innovation"] += 0.5
            elif diversity == 4:
                dims["innovation"] += 1
                dims["readability"] += 0.5
            elif diversity >= 7:
                dims["innovation"] += 2
                dims["readability"] += 1.5
            elif diversity >= 5:
                dims["innovation"] += 1.5
                dims["readability"] += 1

            # 创意布局加分 (基础级别)
            creative_layouts = {"quote", "image_hero", "chart", "process", "funnel", "cycle", "pyramid", "matrix"}
            creative_count = sum(1 for l in layouts_present if l in creative_layouts)
            if creative_count >= 1:
                dims["innovation"] += 0.5
            if creative_count >= 2:
                dims["innovation"] += 0.5

            # 组合格式加分 — composed slide 视为创意元素
            if has_composed:
                dims["innovation"] += 0.5

        # ────────────────────────────────────────────
        # 规则3: cover_exists
        # ────────────────────────────────────────────
        if "cover_exists" in self._rules:
            first_type = _slide_type(slides[0]) if slides else ""
            if not slides or (first_type != "cover" and first_type != "composed:full"):
                dims["hierarchy"] -= 3
                dims["consistency"] -= 3
                issues.append({"dim": "hierarchy", "score": 0,
                               "desc": "缺少封面页，PPT结构不完整"})
                suggestions.append("添加封面页作为演示的开端")
            else:
                # 封面内容丰富度
                cover_data = slides[0].get("data", {})
                cover_fields = sum(1 for k in ("title", "subtitle", "tagline", "date")
                                   if cover_data.get(k))
                if cover_fields >= 3:
                    dims["consistency"] += 1
                    dims["hierarchy"] += 1
                elif cover_fields >= 2:
                    dims["consistency"] += 0.5
                    dims["hierarchy"] += 0.5

        # ────────────────────────────────────────────
        # 规则4: end_exists
        # ────────────────────────────────────────────
        if "end_exists" in self._rules:
            last_type = _slide_type(slides[-1]) if slides else ""
            if not slides or (last_type != "end" and last_type != "composed:full"):
                dims["consistency"] -= 3
                issues.append({"dim": "consistency", "score": 0,
                               "desc": "缺少结尾页"})
                suggestions.append("添加结尾页包含联系方式和致谢")
            else:
                end_data = slides[-1].get("data", {})
                contact = end_data.get("contact", {})
                if contact and any(contact.values()):
                    dims["consistency"] += 1
                else:
                    dims["consistency"] += 0.3

        # ────────────────────────────────────────────
        # 规则5: content_completeness (内容完整性检查)
        # ────────────────────────────────────────────
        if "content_completeness" in self._rules:
            empty_count = 0
            sparse_count = 0
            for s in slides:
                data = s.get("data", {})
                layout = s.get("layout", "")
                if layout == "cover" and not data.get("title"):
                    empty_count += 1
                elif layout == "problem" and not data.get("stats"):
                    empty_count += 1
                elif layout == "problem" and not data.get("description"):
                    sparse_count += 1
                elif layout == "data" and not data.get("metrics"):
                    empty_count += 1
                elif layout == "solution" and not data.get("features"):
                    empty_count += 1
                elif layout == "comparison" and not data.get("rows"):
                    empty_count += 1
                elif layout == "team" and not data.get("members"):
                    empty_count += 1
                elif layout == "timeline" and not data.get("milestones"):
                    empty_count += 1

            if empty_count > 0:
                penalty = min(empty_count * 1.5, 4)
                dims["readability"] -= penalty
                issues.append({"dim": "readability", "score": 0,
                               "desc": f"有{empty_count}个页面缺少核心数据"})
                suggestions.append("补充每个页面的核心内容字段")
            else:
                dims["readability"] += 1

            if sparse_count > 0:
                dims["readability"] -= sparse_count * 0.5

            # 组合格式页面完整性检查
            for s in slides:
                if "template" in s:
                    regions = s.get("regions", {})
                    for rname, rcfg in regions.items():
                        if not rcfg.get("component"):
                            empty_count += 1
                        elif not rcfg.get("data"):
                            sparse_count += 1
            if empty_count > 0:
                penalty = min(empty_count * 1.0, 3)
                dims["readability"] -= penalty
                suggestions.append("组合页面的某些区域缺少组件或数据")

        # ────────────────────────────────────────────
        # 规则6: theme_valid
        # ────────────────────────────────────────────
        if "theme_valid" in self._rules:
            valid_themes = ["deep_ocean", "sunset", "forest", "corporate", "minimal"]
            if theme not in valid_themes:
                dims["consistency"] -= 3
                issues.append({"dim": "consistency", "score": 0,
                               "desc": f"无效主题 '{theme}'"})
                suggestions.append(f"使用有效主题: {valid_themes}")
            else:
                dims["consistency"] += 0.5

        # ────────────────────────────────────────────
        # 规则7: data_richness (数据丰富度)
        # ────────────────────────────────────────────
        if "data_richness" in self._rules:
            data_slides = [s for s in slides if s.get("layout") == "data"]
            total_metrics = 0
            for ds in data_slides:
                metrics = ds.get("data", {}).get("metrics", [])
                total_metrics += len(metrics)
                if len(metrics) < 3:
                    dims["readability"] -= 1
                    suggestions.append("数据页建议至少包含3个核心指标")
                elif len(metrics) >= 4:
                    dims["readability"] += 0.5

            # 数据页有 description 字段加分
            for ds in data_slides:
                if ds.get("data", {}).get("description"):
                    dims["readability"] += 0.3
                if ds.get("data", {}).get("subtitle"):
                    dims["readability"] += 0.2

            # 组合格式页面中的 metric/stat 数据也计入
            for s in slides:
                if "template" in s:
                    for rcfg in s.get("regions", {}).values():
                        comp = rcfg.get("component", "")
                        rdata = rcfg.get("data", {})
                        if comp in ("metric_cards", "stat_cards"):
                            items = rdata.get("metrics", []) or rdata.get("stats", [])
                            total_metrics += len(items)
                            if len(items) >= 3:
                                dims["readability"] += 0.3

        # ────────────────────────────────────────────
        # 规则8: content_quality (文案质量评估 - 新增)
        # ────────────────────────────────────────────
        if "content_quality" in self._rules:
            total_text_len = 0
            text_fields = 0
            rich_fields = 0  # 超过20字的字段

            for s in slides:
                data = s.get("data", {})
                for key in ("title", "subtitle", "description", "tagline"):
                    val = data.get(key, "")
                    if val:
                        total_text_len += len(val)
                        text_fields += 1
                        if len(val) > 20:
                            rich_fields += 1

                # 检查 stats 数值多样性
                stats = data.get("stats", [])
                if stats:
                    stat_values = [st.get("value", "") for st in stats]
                    if len(set(stat_values)) < len(stat_values):
                        dims["readability"] -= 0.5  # 重复数值

                # 检查 features 的描述长度
                features = data.get("features", [])
                for feat in features:
                    desc = feat.get("desc", "")
                    if desc:
                        if len(desc) >= 15:
                            dims["readability"] += 0.3
                            rich_fields += 1
                        elif len(desc) < 8:
                            dims["readability"] -= 0.2

            # 全局文案质量评分
            avg_text_len = total_text_len / max(text_fields, 1)
            if avg_text_len < 5:
                dims["readability"] -= 2
                issues.append({"dim": "readability", "score": 0,
                               "desc": "文案内容过于简略，信息量不足"})
                suggestions.append("丰富页面描述文字，每页至少15-30字的内容")
            elif avg_text_len < 10:
                dims["readability"] -= 1
                suggestions.append("文案可以更详细，增加具体数据或案例")
            elif avg_text_len > 15:
                dims["readability"] += 1
            elif avg_text_len > 25:
                dims["readability"] += 1.5

            # 丰富字段占比
            richness_ratio = rich_fields / max(text_fields, 1)
            if richness_ratio > 0.5:
                dims["readability"] += 0.5
                dims["scenario_fit"] += 0.5

        # ────────────────────────────────────────────
        # 规则9: narrative_structure (叙事结构 - 新增)
        # ────────────────────────────────────────────
        if "narrative_structure" in self._rules:
            # 检查叙事弧: 是否有 开头→展开→结束 的结构
            first_type = layouts_present[0] if layouts_present else ""
            last_type = layouts_present[-1] if layouts_present else ""
            has_intro = first_type in ("cover", "composed:full")
            has_content = any(l in layouts_present for l in ("problem", "solution", "data")) or has_composed
            has_conclusion = last_type in ("end", "composed:full")

            if has_intro and has_content and has_conclusion:
                dims["hierarchy"] += 1
            else:
                missing = []
                if not has_intro:
                    missing.append("封面")
                if not has_content:
                    missing.append("核心内容页")
                if not has_conclusion:
                    missing.append("结尾页")
                dims["hierarchy"] -= 1
                suggestions.append(f"叙事结构不完整，缺少: {'、'.join(missing)}")

            # 检查是否有逻辑递进: problem → solution 或 section 分段
            if "problem" in layouts_present and "solution" in layouts_present:
                prob_idx = layouts_present.index("problem")
                sol_idx = layouts_present.index("solution")
                if sol_idx > prob_idx:
                    dims["hierarchy"] += 0.5
                    dims["scenario_fit"] += 0.5
                else:
                    dims["hierarchy"] -= 0.5
                    suggestions.append("建议先展示问题再给出解决方案")

            # section 分段检查 (长PPT加分)
            section_count = layouts_present.count("section")
            if len(slides) >= 7 and section_count >= 1:
                dims["hierarchy"] += 0.5
            elif len(slides) >= 7 and section_count == 0:
                dims["hierarchy"] -= 0.5
                suggestions.append("页面较多时建议使用section布局划分段落")

        # ────────────────────────────────────────────
        # 升级规则: consistency_depth (一致性深度)
        # ────────────────────────────────────────────
        if "consistency_depth" in self._rules:
            # 检查A: 每页是否都有标题 (传统 + 组合格式)
            def _has_title(s):
                if "layout" in s:
                    return bool(s.get("data", {}).get("title"))
                # 组合格式: 检查任何 region 中是否有 title 数据
                for rcfg in s.get("regions", {}).values():
                    rd = rcfg.get("data", {})
                    if rd.get("title"):
                        return True
                return False

            slides_with_title = sum(1 for s in slides if _has_title(s))
            title_ratio = slides_with_title / max(len(slides), 1)
            if title_ratio >= 0.9:
                dims["consistency"] += 0.8
            elif title_ratio < 0.7:
                dims["consistency"] -= 1
                issues.append({"dim": "consistency", "score": 0,
                               "desc": f"仅{slides_with_title}/{len(slides)}页有标题"})
                suggestions.append("确保每个页面都有明确的标题")

            # 检查B: 联系信息完整度 (2+字段加分)
            if slides and slides[-1].get("layout") == "end":
                contact = slides[-1].get("data", {}).get("contact", {})
                contact_fields = sum(1 for v in contact.values() if v)
                if contact_fields >= 3:
                    dims["consistency"] += 0.8
                elif contact_fields >= 2:
                    dims["consistency"] += 0.4
                elif contact_fields == 0:
                    dims["consistency"] -= 0.5

            # 检查C: data页是否都有 subtitle 和 description
            data_slides = [s for s in slides if s.get("layout") == "data"]
            if data_slides:
                data_with_subtitle = sum(1 for s in data_slides if s.get("data", {}).get("subtitle"))
                data_with_desc = sum(1 for s in data_slides if s.get("data", {}).get("description"))
                if data_with_subtitle == len(data_slides):
                    dims["consistency"] += 0.4
                if data_with_desc == len(data_slides):
                    dims["consistency"] += 0.4

            # 检查D: problem 页是否都有 stats 和 description
            problem_slides = [s for s in slides if s.get("layout") == "problem"]
            if problem_slides:
                prob_complete = sum(
                    1 for s in problem_slides
                    if s.get("data", {}).get("description") and s.get("data", {}).get("stats")
                )
                if prob_complete == len(problem_slides):
                    dims["consistency"] += 0.5

            # 检查E: solution 页是否都有 features 和 subtitle
            solution_slides = [s for s in slides if s.get("layout") == "solution"]
            if solution_slides:
                sol_complete = sum(
                    1 for s in solution_slides
                    if s.get("data", {}).get("features") and s.get("data", {}).get("subtitle")
                )
                if sol_complete == len(solution_slides):
                    dims["consistency"] += 0.5

            # 检查F: timeline 是否都有描述
            timeline_slides = [s for s in slides if s.get("layout") == "timeline"]
            if timeline_slides:
                milestones_with_desc = sum(
                    1 for s in timeline_slides
                    for m in s.get("data", {}).get("milestones", [])
                    if m.get("desc")
                )
                total_milestones = sum(
                    len(s.get("data", {}).get("milestones", []))
                    for s in timeline_slides
                )
                if total_milestones > 0 and milestones_with_desc == total_milestones:
                    dims["consistency"] += 0.4

        # ────────────────────────────────────────────
        # 升级规则: hierarchy_depth
        # ────────────────────────────────────────────
        if "hierarchy_depth" in self._rules:
            # 信息密度分布: 检查各页面的信息量是否均衡
            info_weights = []
            for s in slides:
                weight = 0
                if "template" in s:
                    # 组合格式: 累加所有 region 的数据量
                    for rcfg in s.get("regions", {}).values():
                        rd = rcfg.get("data", {})
                        if rd.get("title"):
                            weight += 1
                        weight += len(rd.get("metrics", [])) * 0.5
                        weight += len(rd.get("stats", [])) * 0.5
                        weight += len(rd.get("features", [])) * 0.5
                else:
                    data = s.get("data", {})
                    if data.get("title"):
                        weight += 1
                    if data.get("description"):
                        weight += len(data.get("description", "")) / 30
                    if data.get("metrics"):
                        weight += len(data.get("metrics", [])) * 0.5
                    if data.get("features"):
                        weight += len(data.get("features", [])) * 0.5
                    if data.get("stats"):
                        weight += len(data.get("stats", [])) * 0.5
                info_weights.append(weight)

            if info_weights:
                avg_weight = sum(info_weights) / len(info_weights)
                variance = sum((w - avg_weight) ** 2 for w in info_weights) / len(info_weights)
                # 信息密度方差太大说明分布不均
                if variance > 4:
                    dims["hierarchy"] -= 0.5
                    suggestions.append("各页面信息密度差异较大，建议均衡内容分配")

        # ────────────────────────────────────────────
        # 升级规则: stat_quality
        # ────────────────────────────────────────────
        if "stat_quality" in self._rules:
            all_stats_have_value = True
            for s in slides:
                for stat in s.get("data", {}).get("stats", []):
                    if not stat.get("value"):
                        all_stats_have_value = False
                        dims["readability"] -= 0.5

            # 检查 metrics 是否有 change 字段
            metrics_with_change = 0
            total_metrics = 0
            for s in slides:
                for m in s.get("data", {}).get("metrics", []):
                    total_metrics += 1
                    if m.get("change"):
                        metrics_with_change += 1
            if total_metrics > 0 and metrics_with_change / total_metrics > 0.6:
                dims["readability"] += 0.5

        # ────────────────────────────────────────────
        # 升级规则: feature_depth
        # ────────────────────────────────────────────
        if "feature_depth" in self._rules:
            for s in slides:
                features = s.get("data", {}).get("features", [])
                if features:
                    avg_desc_len = sum(len(f.get("desc", "")) for f in features) / len(features)
                    if avg_desc_len < 10:
                        dims["readability"] -= 0.5
                        suggestions.append("特性描述可以更详细")
                    elif avg_desc_len > 20:
                        dims["readability"] += 0.5

        # ────────────────────────────────────────────
        # 升级规则: scenario_layouts (场景关键布局)
        # ────────────────────────────────────────────
        if "scenario_layouts" in self._rules:
            expected = SCENARIO_EXPECTED_LAYOUTS.get(scenario, {})
            essential = expected.get("essential", [])
            bonus = expected.get("bonus", [])

            essential_present = sum(1 for l in essential if l in layouts_set)
            bonus_present = sum(1 for l in bonus if l in layouts_set)

            # 核心布局缺失扣分
            essential_ratio = essential_present / max(len(essential), 1)
            if essential_ratio < 0.5:
                missing = [l for l in essential if l not in layouts_set]
                dims["scenario_fit"] -= 2
                issues.append({"dim": "scenario_fit", "score": 0,
                               "desc": f"缺少{scenario}场景核心布局: {missing}"})
                suggestions.append(f"{scenario}场景建议包含: {', '.join(essential)}")
            elif essential_ratio < 1.0:
                dims["scenario_fit"] -= 0.5
            else:
                dims["scenario_fit"] += 1.5

            # 加分布局
            dims["scenario_fit"] += bonus_present * 0.4

            # 组合格式页面满足 bonus 要求
            if has_composed:
                dims["scenario_fit"] += 0.5

        # ────────────────────────────────────────────
        # 升级规则: composed_fit (组合格式场景适配度)
        # ────────────────────────────────────────────
        if "composed_fit" in self._rules:
            for s in slides:
                if "template" not in s:
                    continue
                tmpl = s["template"]
                tmpl_fit = COMPOSED_TEMPLATE_FIT.get(tmpl, {}).get(scenario, 0.5)
                # template 适配度加分
                if tmpl_fit >= 0.9:
                    dims["scenario_fit"] += 0.8
                    dims["innovation"] += 0.3
                elif tmpl_fit >= 0.7:
                    dims["scenario_fit"] += 0.4
                elif tmpl_fit < 0.5:
                    dims["scenario_fit"] -= 0.3
                    suggestions.append(f"组合模板 '{tmpl}' 与{scenario}场景契合度较低，考虑换用其他模板")

                # 组件适配度加分
                for rcfg in s.get("regions", {}).values():
                    comp = rcfg.get("component", "")
                    comp_fit = COMPOSED_COMPONENT_FIT.get(comp, {}).get(scenario, 0.0)
                    if comp_fit >= 0.8:
                        dims["scenario_fit"] += 0.3
                    elif comp_fit >= 0.6:
                        dims["scenario_fit"] += 0.1

        # ────────────────────────────────────────────
        # 升级规则: innovation_depth
        # ────────────────────────────────────────────
        if "innovation_depth" in self._rules:
            # 创意元素: quote, image_hero, section 使用
            creative_layouts = {"quote", "image_hero"}
            creative_count = sum(1 for l in layouts_present if l in creative_layouts)

            if creative_count == 0:
                dims["innovation"] -= 1
                suggestions.append("添加引用页或图片页增加创意感")
            elif creative_count == 1:
                dims["innovation"] += 0.5
            elif creative_count >= 2:
                dims["innovation"] += 1.5

            # 组合格式创新加分
            composed_count = sum(1 for l in layouts_present if l.startswith("composed:"))
            if composed_count >= 1:
                dims["innovation"] += 0.5
            if composed_count >= 2:
                dims["innovation"] += 0.5
            # 多种 template 类型额外加分
            template_types = set(l.replace("composed:", "") for l in layouts_present if l.startswith("composed:"))
            if len(template_types) >= 2:
                dims["innovation"] += 0.5

            # 布局组合独特性 (越不常见越高分)
            common_patterns = [
                {"cover", "section", "data", "solution", "timeline", "end"},
                {"cover", "problem", "solution", "data", "timeline", "end"},
                {"cover", "section", "data", "solution", "timeline", "end"},
            ]
            is_common = any(layouts_set == p for p in common_patterns)
            if not is_common and diversity >= 5:
                dims["innovation"] += 0.5

        # ────────────────────────────────────────────
        # 升级规则: audience_match
        # ────────────────────────────────────────────
        if "audience_match" in self._rules:
            # 检查联系方式是否完整
            end_data = slides[-1].get("data", {}) if slides else {}
            contact = end_data.get("contact", {})
            contact_fields = sum(1 for v in contact.values() if v)
            if contact_fields >= 2:
                dims["scenario_fit"] += 0.5
            elif contact_fields == 0:
                dims["scenario_fit"] -= 0.5

            # 场景特殊检查
            if scenario == "product" and "comparison" not in layouts_set:
                dims["scenario_fit"] -= 0.5
                suggestions.append("产品路演建议包含竞品对比页")
            elif scenario == "academic" and "quote" not in layouts_set:
                dims["scenario_fit"] -= 0.5
                suggestions.append("学术答辩建议包含引用页增强说服力")

        # ────────────────────────────────────────────
        # 升级规则: visual_rhythm
        # ────────────────────────────────────────────
        if "visual_rhythm" in self._rules:
            # 检查高密度页面(有大量数据)后是否有缓冲(quote/section)
            dense_positions = []
            rest_positions = []
            for i, s in enumerate(slides):
                if "template" in s:
                    # 组合格式: 统计所有 region 中的数据项数
                    density = 0
                    for rcfg in s.get("regions", {}).values():
                        rd = rcfg.get("data", {})
                        density += len(rd.get("metrics", [])) + len(rd.get("stats", [])) + len(rd.get("features", []))
                    if density >= 4:
                        dense_positions.append(i)
                    # hero 类模板视为缓冲页
                    if s["template"] in ("hero_grid", "full"):
                        tmpl_regions = s.get("regions", {})
                        if any(r.get("component") in ("cover_hero", "section_hero", "quote_block") for r in tmpl_regions.values()):
                            rest_positions.append(i)
                else:
                    data = s.get("data", {})
                    density = len(data.get("metrics", [])) + len(data.get("features", [])) + len(data.get("stats", []))
                    if density >= 4:
                        dense_positions.append(i)
                    if s.get("layout") in ("quote", "section", "image_hero"):
                        rest_positions.append(i)

            # 密集页面后有缓冲 = 好节奏
            rhythm_score = 0
            for dp in dense_positions:
                has_rest_after = any(rp > dp and rp <= dp + 2 for rp in rest_positions)
                if has_rest_after:
                    rhythm_score += 1
                else:
                    rhythm_score -= 0.5

            if rhythm_score > 0:
                dims["hierarchy"] += 0.5
                dims["innovation"] += 0.3
            elif len(dense_positions) > 1:
                dims["hierarchy"] -= 0.3
                suggestions.append("数据密集页面后建议插入引用或分节页，形成视觉节奏")

        # ────────────────────────────────────────────
        # 升级规则: comparison_quality
        # ────────────────────────────────────────────
        if "comparison_quality" in self._rules:
            for s in slides:
                if s.get("layout") == "comparison":
                    rows = s.get("data", {}).get("rows", [])
                    if len(rows) < 3:
                        dims["readability"] -= 0.5
                        suggestions.append("对比页建议至少3行对比维度")
                    elif len(rows) >= 4:
                        dims["readability"] += 0.5
                    headers = s.get("data", {}).get("headers", [])
                    if len(headers) >= 4:
                        dims["innovation"] += 0.3

        # ────────────────────────────────────────────
        # 升级规则: timeline_quality
        # ────────────────────────────────────────────
        if "timeline_quality" in self._rules:
            for s in slides:
                if s.get("layout") == "timeline":
                    milestones = s.get("data", {}).get("milestones", [])
                    if len(milestones) < 3:
                        dims["readability"] -= 0.5
                    elif len(milestones) >= 4:
                        dims["readability"] += 0.5
                        dims["scenario_fit"] += 0.3
                    # 检查里程碑是否有描述
                    descs = sum(1 for m in milestones if m.get("desc"))
                    if descs == len(milestones) and descs > 0:
                        dims["readability"] += 0.3

        # ────────────────────────────────────────────
        # 升级规则: content_uniqueness
        # ────────────────────────────────────────────
        if "content_uniqueness" in self._rules:
            # 检测模板感: 如果多个页面的 title 非常相似
            titles = [s.get("data", {}).get("title", "") for s in slides if s.get("data", {}).get("title")]
            if titles:
                unique_titles = set(titles)
                title_diversity = len(unique_titles) / len(titles)
                if title_diversity < 0.7:
                    dims["innovation"] -= 1
                    suggestions.append("页面标题过于相似，增加差异性")
                elif title_diversity == 1.0:
                    dims["innovation"] += 0.5

            # 检测是否有 brief 相关的关键词出现在内容中
            if brief:
                brief_words = set(brief) - set("，。、！？：；""''【】（）的了是在有")
                content_text = " ".join(
                    s.get("data", {}).get("title", "") + s.get("data", {}).get("description", "")
                    for s in slides
                )
                relevance_count = sum(1 for w in brief_words if len(w) > 1 and w in content_text)
                if relevance_count > 3:
                    dims["scenario_fit"] += 0.5
                elif relevance_count == 0:
                    dims["scenario_fit"] -= 0.5
                    suggestions.append("内容与主题关联度不够，建议增加相关性")

        # ────────────────────────────────────────────
        # 钳制分数范围 [0, 10]
        # ────────────────────────────────────────────
        for k in dims:
            dims[k] = max(0.0, min(10.0, dims[k]))

        # ────────────────────────────────────────────
        # 计算加权总分
        # ────────────────────────────────────────────
        weights = SCENARIO_WEIGHTS.get(scenario, SCENARIO_WEIGHTS["product"])
        overall = sum(dims[k] * weights.get(k, 0.2) for k in dims)

        # 保留1位小数的维度分
        dims_display = {k: round(v, 1) for k, v in dims.items()}

        passed = overall >= self.threshold and all(v >= 4 for v in dims.values())

        # severity判断
        min_score = min(dims.values())
        if min_score < 3:
            severity = "critical"
        elif min_score < 5:
            severity = "major"
        elif not passed:
            severity = "minor"
        else:
            severity = "passed"

        return EvaluatorFeedback(
            overall_score=round(overall, 1),
            passed=passed,
            dimensions=dims_display,
            issues=issues,
            suggestions=suggestions,
            severity=severity,
            round_num=self._round,
        )

    def _llm_evaluate(self, config: Dict) -> EvaluatorFeedback:
        """LLM模式评估"""
        try:
            import json
            from ai_content import create_generator
            gen = create_generator(self.provider, self.api_key)
            prompt = self._build_evaluate_prompt(config)
            result = gen._call_llm(prompt)
            if result:
                data = json.loads(result)
                return EvaluatorFeedback(
                    overall_score=data.get("overall_score", 0),
                    passed=data.get("passed", False),
                    dimensions=data.get("dimensions", {}),
                    issues=data.get("issues", []),
                    suggestions=data.get("suggestions", []),
                    severity=data.get("severity", "minor"),
                    round_num=self._round,
                )
        except Exception:
            pass
        # LLM失败回退到规则评估
        return self._rule_based_evaluate(config)

    def _build_evaluate_prompt(self, config: Dict) -> str:
        """构建LLM评估提示 - 严格信息隔离"""
        slides_summary = []
        for s in config.get("slides", []):
            slides_summary.append({
                "layout": s.get("layout"),
                "title": s.get("data", {}).get("title", ""),
            })
        weights = SCENARIO_WEIGHTS.get(config.get("scenario", "product"), {})
        return f"""Evaluate this PPT design configuration. You are an independent evaluator.

Theme: {config.get('theme')}
Scenario: {config.get('scenario')}
Slides ({len(config.get('slides', []))} pages):
{slides_summary}

Dimension weights for this scenario: {weights}

Score each dimension 0-10: hierarchy, readability, consistency, innovation, scenario_fit.
Use scenario weights to compute weighted overall score.
Return ONLY JSON:
{{"overall_score": N, "passed": bool, "dimensions": {{...}}, "issues": [{{"dim": "...", "score": N, "desc": "..."}}], "suggestions": ["..."], "severity": "critical|major|minor"}}"""

    @property
    def current_rules(self) -> List[str]:
        return self._rules.copy()

    @property
    def round_number(self) -> int:
        return self._round
