"""
生产者智能体 - CoEvoSkills Skill Generator

核心职责:
  1. 根据需求简报设计PPT配置 (design)
  2. 根据评估反馈改进设计 (improve)
  3. 累积进化上下文，容量超限时裁剪
  4. 支持template模式(无LLM)和LLM模式

v2: 增强改进策略
  - 基于维度分数的精准改进 (而非盲目尝试)
  - 内容感知的改进 (不仅是布局交换)
  - 渐进式复杂度提升
  - 真正不同的算法替代策略
"""

import copy
import random
from typing import Dict, List, Any, Optional


# 所有可用主题和模板族
ALL_THEMES = ["deep_ocean", "sunset", "forest", "corporate", "minimal"]
ALL_FAMILIES = ["elegant", "geometric", "bold", "minimalist", "tech"]

# 布局→场景适用性映射
LAYOUT_FIT = {
    "cover":      {"product": 1.0, "business": 1.0, "academic": 1.0, "work_report": 1.0,
                   "company": 1.0, "marketing": 1.0, "personal": 1.0, "training": 1.0,
                   "tech": 1.0, "summary": 1.0},
    "problem":    {"product": 1.0, "business": 0.5, "academic": 1.0, "work_report": 0.3,
                   "company": 0.3, "marketing": 1.0, "personal": 0.2, "training": 1.0,
                   "tech": 1.0, "summary": 0.5},
    "solution":   {"product": 1.0, "business": 0.8, "academic": 1.0, "work_report": 1.0,
                   "company": 1.0, "marketing": 1.0, "personal": 1.0, "training": 1.0,
                   "tech": 1.0, "summary": 1.0},
    "data":       {"product": 1.0, "business": 1.0, "academic": 1.0, "work_report": 1.0,
                   "company": 1.0, "marketing": 1.0, "personal": 1.0, "training": 0.8,
                   "tech": 1.0, "summary": 1.0},
    "comparison": {"product": 1.0, "business": 0.8, "academic": 0.5, "work_report": 0.5,
                   "company": 0.3, "marketing": 0.8, "personal": 0.2, "training": 0.3,
                   "tech": 1.0, "summary": 0.5},
    "team":       {"product": 1.0, "business": 0.3, "academic": 0.2, "work_report": 0.2,
                   "company": 1.0, "marketing": 0.3, "personal": 0.1, "training": 0.1,
                   "tech": 0.3, "summary": 0.3},
    "timeline":   {"product": 1.0, "business": 0.8, "academic": 1.0, "work_report": 0.8,
                   "company": 1.0, "marketing": 1.0, "personal": 1.0, "training": 0.3,
                   "tech": 0.5, "summary": 1.0},
    "quote":      {"product": 0.5, "business": 0.8, "academic": 0.8, "work_report": 0.5,
                   "company": 0.3, "marketing": 0.5, "personal": 0.8, "training": 1.0,
                   "tech": 0.3, "summary": 0.8},
    "section":    {"product": 0.5, "business": 1.0, "academic": 1.0, "work_report": 1.0,
                   "company": 1.0, "marketing": 0.5, "personal": 0.3, "training": 1.0,
                   "tech": 1.0, "summary": 1.0},
    "chart":      {"product": 0.8, "business": 0.8, "academic": 0.8, "work_report": 0.5,
                   "company": 0.5, "marketing": 0.8, "personal": 0.2, "training": 0.5,
                   "tech": 0.8, "summary": 0.5},
    "image_hero": {"product": 0.5, "business": 0.3, "academic": 0.2, "work_report": 0.2,
                   "company": 0.5, "marketing": 0.8, "personal": 0.3, "training": 0.3,
                   "tech": 0.5, "summary": 0.3},
    "end":        {"product": 1.0, "business": 1.0, "academic": 1.0, "work_report": 1.0,
                   "company": 1.0, "marketing": 1.0, "personal": 1.0, "training": 1.0,
                   "tech": 1.0, "summary": 1.0},
}

# 场景专属引用语库
SCENARIO_QUOTES = {
    "product": [
        ("好的产品自己会说话。", "产品哲学"),
        ("创新不是发明新东西，而是重新组合已有的元素。", "创新理论"),
        ("用户不需要产品，用户需要的是解决方案。", "产品思维"),
    ],
    "business": [
        ("管理就是决策。", "赫伯特·西蒙"),
        ("没有衡量就没有管理。", "彼得·德鲁克"),
        ("战略不是选择做什么，而是选择不做什么。", "迈克尔·波特"),
    ],
    "academic": [
        ("好的设计不是装饰，而是沟通的桥梁。", "Edward Tufte"),
        ("研究是将金钱转化为知识的过程，创新是将知识转化为金钱的过程。", "学术箴言"),
        ("站在巨人的肩膀上。", "牛顿"),
    ],
    "work_report": [
        ("行动是治愈恐惧的良药。", "职场箴言"),
        ("执行力是竞争力的本质。", "管理智慧"),
        ("把简单的事情做到极致就是绝招。", "工作哲学"),
    ],
    "company": [
        ("企业的唯一目的是创造客户。", "彼得·德鲁克"),
        ("文化能把战略当早餐吃掉。", "彼得·德鲁克"),
        ("信任是最好的商业模式。", "商业智慧"),
    ],
    "marketing": [
        ("内容为王，分发为后。", "营销法则"),
        ("品牌就是当你不在房间时别人怎么谈论你。", "杰夫·贝佐斯"),
        ("最好的营销是不像营销的营销。", "营销哲学"),
    ],
    "personal": [
        ("种一棵树最好的时间是十年前，其次是现在。", "中国谚语"),
        ("你的价值不在于你知道什么，而在于你分享什么。", "职场哲学"),
        ("成长就是不断走出舒适区。", "成长箴言"),
    ],
    "training": [
        ("沟通的最大问题，是以为沟通已经发生了。", "萧伯纳"),
        ("告诉我，我会忘记；展示给我，我会记住；让我参与，我会理解。", "教育箴言"),
        ("最好的学习方式是教会别人。", "学习理论"),
    ],
    "tech": [
        ("简洁是复杂的终极形式。", "达芬奇"),
        ("任何足够先进的技术都与魔法无异。", "阿瑟·克拉克"),
        ("先让它工作，再让它正确，最后让它快。", "工程哲学"),
    ],
    "summary": [
        ("每一次危机，都是成长的契机。", "年度寄语"),
        ("回顾过去是为了更好地前行。", "总结哲学"),
        ("最黑暗的时刻也是最接近黎明的时刻。", "励志箴言"),
    ],
}


class ProducerAgent:
    """生产者智能体 - 设计并改进 PPT 配置"""

    def __init__(self, provider: str = "template", api_key: str = None):
        self.provider = provider
        self.api_key = api_key
        self.context: List[Dict] = []        # 累积进化上下文 C
        self.max_context = 10                 # β=0.7 容量上限 (条目数)
        self._version = 0

    def design(self, brief: str, scenario: str = "product",
               theme: str = None, family: str = None) -> Dict[str, Any]:
        from coevo.skills import get_skill, SCENARIO_REGISTRY
        if scenario not in SCENARIO_REGISTRY:
            scenario = "product"
        skill = get_skill(scenario, brief=brief)
        config = {
            "brief": brief,
            "scenario": scenario,
            "theme": theme or skill.recommended_themes[0],
            "family": family or getattr(skill, 'recommended_families', ['elegant'])[0],
            "slides": copy.deepcopy(skill.slides),
            "version": 0,
        }
        self._version = 0
        self.context = []
        return config

    def improve(self, config: Dict, feedback: Dict) -> Dict[str, Any]:
        """
        根据评估反馈改进设计 — 基于维度分数精准改进。

        Algorithm 1, Lines 17-20:
          F^(i,j) ~ π_θ^V(·|I, x^(i), V^(j))
          C ← C ⊕ F^(i,j)
          S^(i+1) ~ π_θ(·|S^(i), C)
        """
        # 1. 累积反馈到上下文
        self._accumulate_context(feedback)

        # 2. 根据provider选择改进方式
        if self.provider == "template":
            return self._template_improve(config, feedback)
        else:
            return self._llm_improve(config, feedback)

    def _accumulate_context(self, feedback: Dict):
        """累积反馈，超过容量时裁剪最早条目 (β=0.7)"""
        self.context.append({
            "round": self._version,
            "score": feedback.get("overall_score", 0),
            "severity": feedback.get("severity", "minor"),
            "weakest": feedback.get("issues", []),
        })
        # 容量裁剪: 保留最新的 max_context 条
        if len(self.context) > self.max_context:
            self.context = self.context[-self.max_context:]

    def _template_improve(self, config: Dict, feedback: Dict) -> Dict:
        """
        模板模式进化策略 v2 — 基于维度分数精准改进
        """
        config = copy.deepcopy(config)
        self._version += 1
        config["version"] = self._version

        severity = feedback.get("severity", "minor")
        dimensions = feedback.get("dimensions", {})
        issues = feedback.get("issues", [])
        suggestions = feedback.get("suggestions", [])

        # severity=critical → 算法替代
        if severity == "critical":
            return self._strategy_algorithm_substitution(config, feedback)

        # 找出所有需要改进的维度 (分数 < 7)
        weak_dims = [(k, v) for k, v in dimensions.items()
                     if isinstance(v, (int, float)) and v < 7]
        weak_dims.sort(key=lambda x: x[1])

        applied_strategies = set()

        # 按最弱维度优先，应用针对性策略
        for dim_name, dim_score in weak_dims:
            if dim_score >= 6:
                continue  # 中等偏上，小修即可

            if dim_name == "innovation" and "innovation" not in applied_strategies:
                self._strategy_boost_innovation(config)
                applied_strategies.add("innovation")

            elif dim_name == "readability" and "readability" not in applied_strategies:
                self._strategy_boost_readability(config)
                applied_strategies.add("readability")

            elif dim_name == "hierarchy" and "hierarchy" not in applied_strategies:
                self._strategy_boost_hierarchy(config)
                applied_strategies.add("hierarchy")

            elif dim_name == "consistency" and "consistency" not in applied_strategies:
                self._strategy_boost_consistency(config)
                applied_strategies.add("consistency")

            elif dim_name == "scenario_fit" and "scenario_fit" not in applied_strategies:
                self._strategy_boost_scenario_fit(config)
                applied_strategies.add("scenario_fit")

        # 如果所有维度都 >= 6 但未通过，尝试通用改进
        if not applied_strategies:
            # 选取分数最低的维度做小幅提升
            if weak_dims:
                weakest = weak_dims[0][0]
                if weakest == "innovation":
                    self._strategy_boost_innovation(config, minor=True)
                elif weakest == "readability":
                    self._strategy_boost_readability(config, minor=True)
                elif weakest == "hierarchy":
                    self._strategy_boost_hierarchy(config, minor=True)
                elif weakest == "consistency":
                    self._strategy_boost_consistency(config, minor=True)
                elif weakest == "scenario_fit":
                    self._strategy_boost_scenario_fit(config, minor=True)

        # 从建议中应用改进
        if suggestions:
            self._apply_suggestions(config, suggestions, max_apply=2)

        return config

    # ────────────────────────────────────────────
    # 精准改进策略 (按维度)
    # ────────────────────────────────────────────

    def _strategy_boost_innovation(self, config: Dict, minor: bool = False):
        """创新性提升策略"""
        slides = config["slides"]
        scenario = config.get("scenario", "product")
        layouts_present = [s.get("layout", "") for s in slides]

        if minor:
            # 轻微改进: 只添加一个小创意元素
            self._try_insert_quote(config, scenario)
            return

        # 策略A: 插入引用页 (如果还没有)
        if "quote" not in layouts_present:
            self._try_insert_quote(config, scenario)

        # 策略B: 增加布局多样性 — 替换重复布局
        layout_counts = {}
        for s in slides:
            lt = s.get("layout", "")
            layout_counts[lt] = layout_counts.get(lt, 0) + 1

        for lt, count in sorted(layout_counts.items(), key=lambda x: -x[1]):
            if lt in ("cover", "end") or count <= 1:
                continue
            # 找一个场景适合且未使用的布局
            used = set(layout_counts.keys())
            candidates = [
                k for k, v in LAYOUT_FIT.items()
                if k not in used and v.get(scenario, 0) > 0.5
            ]
            if candidates:
                new_layout = random.choice(candidates)
                # 替换第二个出现的重复布局
                replaced = False
                for i, s in enumerate(slides):
                    if s.get("layout") == lt and replaced:
                        slides[i] = self._create_contextual_slide(new_layout, config)
                        break
                    elif s.get("layout") == lt:
                        replaced = True
            break

        # 策略C: 给 data 页添加 subtitle 和 description
        for s in slides:
            if s.get("layout") == "data":
                data = s.get("data", {})
                if not data.get("subtitle"):
                    data["subtitle"] = self._generate_data_subtitle(config)
                if not data.get("description"):
                    data["description"] = self._generate_data_description(config)

    def _strategy_boost_readability(self, config: Dict, minor: bool = False):
        """可读性提升策略 — 丰富内容"""
        slides = config["slides"]
        brief = config.get("brief", "")

        for s in slides:
            data = s.get("data", {})
            layout = s.get("layout", "")

            # 给 description 较短的页面补充内容
            desc = data.get("description", "")
            if 0 < len(desc) < 20 and layout in ("problem", "data"):
                data["description"] = desc + self._generate_extension(layout, brief)

            # 补充 features 的描述
            features = data.get("features", [])
            for feat in features:
                fd = feat.get("desc", "")
                if len(fd) < 10:
                    feat["desc"] = fd + "，确保效果的持续性和可衡量的业务价值" if fd else "基于系统化方法论的核心能力"

            # 补充 metrics 的 change 字段
            metrics = data.get("metrics", [])
            for m in metrics:
                if not m.get("change"):
                    m["change"] = random.choice(["+10%", "+20%", "+15%", "+30%"])

            # 补充 timeline milestone 的描述
            milestones = data.get("milestones", [])
            for ms in milestones:
                if not ms.get("desc") or len(ms.get("desc", "")) < 5:
                    ms["desc"] = f"推进{ms.get('title', '关键任务')}落地执行"

        if not minor:
            # 确保 data 页有足够指标
            for s in slides:
                if s.get("layout") == "data":
                    metrics = s.get("data", {}).get("metrics", [])
                    while len(metrics) < 3:
                        metrics.append({
                            "value": "N/A",
                            "label": f"补充指标{len(metrics) + 1}",
                            "change": "",
                        })
                    s["data"]["metrics"] = metrics

    def _strategy_boost_hierarchy(self, config: Dict, minor: bool = False):
        """层级结构提升策略"""
        slides = config["slides"]
        layouts_present = [s.get("layout", "") for s in slides]
        scenario = config.get("scenario", "product")

        if minor:
            # 轻微: 确保 data 页后有缓冲
            self._ensure_rest_after_dense(config)
            return

        # 策略A: 如果页面 >= 7 且没有 section，在中间插入
        if len(slides) >= 7 and "section" not in layouts_present:
            mid = len(slides) // 2
            slides.insert(mid, {
                "layout": "section",
                "data": {
                    "section_num": "02",
                    "title": "深入探索",
                    "subtitle": "核心价值与关键洞察",
                }
            })

        # 策略B: 确保叙事逻辑 problem → solution
        if "problem" in layouts_present and "solution" in layouts_present:
            prob_idx = layouts_present.index("problem")
            sol_idx = layouts_present.index("solution")
            if sol_idx < prob_idx:
                # 交换位置
                slides[prob_idx], slides[sol_idx] = slides[sol_idx], slides[prob_idx]

        # 策略C: 确保数据密集页后有缓冲
        self._ensure_rest_after_dense(config)

    def _strategy_boost_consistency(self, config: Dict, minor: bool = False):
        """一致性提升策略 v2 — 深度补全所有字段"""
        slides = config["slides"]

        # 1. 封面完整 (title + subtitle + tagline + date = 4字段)
        if slides and slides[0].get("layout") == "cover":
            cover = slides[0]["data"]
            if not cover.get("title"):
                cover["title"] = config.get("brief", "演示文稿")
            if not cover.get("subtitle"):
                cover["subtitle"] = "专业的演示方案"
            if not cover.get("tagline"):
                cover["tagline"] = "创新驱动，价值为先"
            if not cover.get("date"):
                cover["date"] = "2026"

        # 2. 结尾联系信息 (至少3字段)
        if slides and slides[-1].get("layout") == "end":
            end = slides[-1]["data"]
            if not end.get("title"):
                end["title"] = "谢谢"
            if not end.get("subtitle"):
                end["subtitle"] = "期待您的反馈"
            contact = end.get("contact", {})
            if not contact:
                contact = {}
                end["contact"] = contact
            if not contact.get("email"):
                contact["email"] = "contact@example.com"
            if not contact.get("web"):
                contact["web"] = "www.example.com"
            if not contact.get("phone"):
                contact["phone"] = "400-XXX-XXXX"

        # 3. 每页标题
        for s in slides:
            data = s.get("data", {})
            layout = s.get("layout", "")
            if not data.get("title"):
                data["title"] = self._default_title_for_layout(layout, config)

        # 4. data 页补全 subtitle + description
        for s in slides:
            if s.get("layout") == "data":
                data = s.get("data", {})
                if not data.get("subtitle"):
                    data["subtitle"] = self._generate_data_subtitle(config)
                if not data.get("description"):
                    data["description"] = self._generate_data_description(config)

        # 5. problem 页补全 description + stats
        for s in slides:
            if s.get("layout") == "problem":
                data = s.get("data", {})
                if not data.get("description"):
                    data["description"] = "行业面临效率低下、成本高昂、体验差三大核心痛点，亟需创新突破。"
                if not data.get("stats"):
                    data["stats"] = [
                        {"value": "78%", "label": "企业面临瓶颈"},
                        {"value": "¥3.2T", "label": "市场潜力"},
                        {"value": "65%", "label": "用户不满意现状"},
                    ]

        # 6. solution 页补全 subtitle + features
        for s in slides:
            if s.get("layout") == "solution":
                data = s.get("data", {})
                if not data.get("subtitle"):
                    data["subtitle"] = "核心能力，一站式解决"
                if not data.get("features"):
                    data["features"] = [
                        {"icon": "🎯", "title": "精准定位", "desc": "基于数据驱动的精准分析"},
                        {"icon": "⚡", "title": "高效执行", "desc": "系统化方法论快速落地"},
                        {"icon": "📊", "title": "效果可量化", "desc": "全程数据追踪，ROI清晰"},
                    ]

        # 7. timeline 里程碑补全描述
        for s in slides:
            if s.get("layout") == "timeline":
                milestones = s.get("data", {}).get("milestones", [])
                for ms in milestones:
                    if not ms.get("desc") or len(ms.get("desc", "")) < 5:
                        ms["desc"] = f"推进{ms.get('title', '关键任务')}的规划与执行"

    def _strategy_boost_scenario_fit(self, config: Dict, minor: bool = False):
        """场景匹配度提升策略 — 添加场景核心布局"""
        from coevo.evaluator import SCENARIO_EXPECTED_LAYOUTS

        scenario = config.get("scenario", "product")
        slides = config["slides"]
        layouts_present = set(s.get("layout", "") for s in slides)

        expected = SCENARIO_EXPECTED_LAYOUTS.get(scenario, {})
        essential = expected.get("essential", [])
        bonus = expected.get("bonus", [])

        # 缺少核心布局 → 在合适位置插入
        for req_layout in essential:
            if req_layout not in layouts_present:
                new_slide = self._create_contextual_slide(req_layout, config)
                # 插入到倒数第二个位置 (end之前)
                insert_pos = len(slides) - 1 if slides and slides[-1].get("layout") == "end" else len(slides)
                # problem 应该靠前
                if req_layout == "problem":
                    insert_pos = min(1, insert_pos)
                # solution 紧跟 problem
                elif req_layout == "solution":
                    prob_idx = next((i for i, s in enumerate(slides) if s.get("layout") == "problem"), 1)
                    insert_pos = min(prob_idx + 1, len(slides) - 1)

                slides.insert(insert_pos, new_slide)
                layouts_present.add(req_layout)

                if minor:
                    break  # 轻微模式只加一个

        # 如果还缺少 bonus 布局，也加一个
        if not minor:
            for bonus_layout in bonus:
                if bonus_layout not in layouts_present:
                    new_slide = self._create_contextual_slide(bonus_layout, config)
                    # 插入到中间位置
                    insert_pos = len(slides) // 2
                    slides.insert(insert_pos, new_slide)
                    break

    # ────────────────────────────────────────────
    # 辅助方法
    # ────────────────────────────────────────────

    def _try_insert_quote(self, config: Dict, scenario: str):
        """在合适位置插入引用页"""
        slides = config["slides"]
        layouts_present = [s.get("layout", "") for s in slides]

        if "quote" in layouts_present:
            return

        quotes = SCENARIO_QUOTES.get(scenario, SCENARIO_QUOTES["product"])
        quote_text, author = random.choice(quotes)

        # 找到第一个 data 或 solution 页后面插入
        insert_pos = len(slides) // 2
        for i, s in enumerate(slides):
            if s.get("layout") in ("data", "solution") and i + 1 < len(slides):
                insert_pos = i + 1
                break

        dark_themes = {"deep_ocean", "sunset", "forest", "minimal"}
        is_dark = config.get("theme", "deep_ocean") in dark_themes

        slides.insert(insert_pos, {
            "layout": "quote",
            "data": {
                "quote": quote_text,
                "author": author,
                "source": "",
                "dark": is_dark,
            }
        })

    def _ensure_rest_after_dense(self, config: Dict):
        """确保数据密集页后有缓冲页"""
        slides = config["slides"]
        for i in range(len(slides) - 2, -1, -1):
            s = slides[i]
            data = s.get("data", {})
            density = len(data.get("metrics", [])) + len(data.get("features", [])) + len(data.get("stats", []))
            if density >= 4 and i + 1 < len(slides):
                next_layout = slides[i + 1].get("layout", "")
                if next_layout not in ("quote", "section", "image_hero"):
                    # 在后面插入一个 section 作为缓冲
                    slides.insert(i + 1, {
                        "layout": "section",
                        "data": {
                            "section_num": "0" + str(sum(1 for s2 in slides if s2.get("layout") == "section") + 1),
                            "title": "关键洞察",
                            "subtitle": "",
                        }
                    })
                    break

    def _create_contextual_slide(self, layout: str, config: Dict) -> Dict:
        """创建一个与上下文相关的页面"""
        brief = config.get("brief", "")
        scenario = config.get("scenario", "product")

        if layout == "quote":
            quotes = SCENARIO_QUOTES.get(scenario, SCENARIO_QUOTES["product"])
            q, a = random.choice(quotes)
            return {"layout": "quote", "data": {"quote": q, "author": a, "source": "", "dark": True}}

        elif layout == "problem":
            return {"layout": "problem", "data": {
                "title": "核心挑战",
                "description": f"在{brief}领域，行业面临效率低、成本高、体验差三大核心痛点，亟需创新突破。",
                "stats": [
                    {"value": "78%", "label": "企业面临瓶颈"},
                    {"value": "¥3.2T", "label": "市场潜力"},
                    {"value": "65%", "label": "用户不满意现状"},
                ],
            }}

        elif layout == "solution":
            return {"layout": "solution", "data": {
                "title": "解决方案",
                "subtitle": "三大核心能力，一站式解决",
                "features": [
                    {"icon": "🎯", "title": "精准定位", "desc": "基于数据驱动的精准分析，直击核心问题"},
                    {"icon": "⚡", "title": "高效执行", "desc": "系统化方法论指导，快速落地见效"},
                    {"icon": "📊", "title": "效果可量化", "desc": "全程数据追踪，ROI清晰可见"},
                ],
            }}

        elif layout == "data":
            return {"layout": "data", "data": {
                "title": "关键数据",
                "subtitle": self._generate_data_subtitle(config),
                "metrics": [
                    {"value": "100%", "label": "完成度", "change": "+15%"},
                    {"value": "95%", "label": "满意度", "change": "+10%"},
                    {"value": "3x", "label": "效率提升", "change": "+200%"},
                    {"value": "¥1亿", "label": "价值产出", "change": "+50%"},
                ],
                "description": self._generate_data_description(config),
            }}

        elif layout == "comparison":
            return {"layout": "comparison", "data": {
                "title": "方案对比",
                "headers": ["维度", "传统方案", "我们的方案", "竞品A"],
                "rows": [
                    ["效果", [False, True, False]],
                    ["效率", [False, True, True]],
                    ["成本", [True, True, False]],
                    ["创新", [False, True, False]],
                ],
                "highlight_col": 2,
            }}

        elif layout == "team":
            return {"layout": "team", "data": {
                "title": "核心团队",
                "members": [
                    {"name": "张明", "role": "负责人", "bio": "行业资深专家，15年经验", "color": "#00D4AA"},
                    {"name": "李薇", "role": "技术骨干", "bio": "技术专家，主导核心系统", "color": "#FF6B35"},
                    {"name": "王磊", "role": "运营负责人", "bio": "连续成功经验，增长专家", "color": "#C4A35A"},
                    {"name": "陈静", "role": "市场负责人", "bio": "品牌营销专家", "color": "#FF3366"},
                ],
            }}

        elif layout == "timeline":
            return {"layout": "timeline", "data": {
                "title": "发展路线图",
                "milestones": [
                    {"date": "2026 Q1", "title": "启动", "desc": "项目启动，团队组建"},
                    {"date": "2026 Q2", "title": "验证", "desc": "MVP验证，市场测试"},
                    {"date": "2026 Q3", "title": "扩展", "desc": "全面推广，规模化运营"},
                    {"date": "2026 Q4", "title": "突破", "desc": "行业标杆，生态建设"},
                ],
            }}

        elif layout == "section":
            section_num = str(sum(1 for s in config.get("slides", []) if s.get("layout") == "section") + 1).zfill(2)
            return {"layout": "section", "data": {
                "section_num": f"PART {section_num}",
                "title": "深入探索",
                "subtitle": "核心价值与关键洞察",
            }}

        elif layout == "image_hero":
            return {"layout": "image_hero", "data": {
                "title": "愿景",
                "subtitle": "展望未来，创造更大价值",
                "image_path": "",
                "dark_overlay": True,
            }}

        elif layout == "chart":
            return {"layout": "chart", "data": {
                "title": "趋势分析",
                "subtitle": "关键指标变化趋势",
                "chart_path": "",
                "insights": ["持续增长", "效率提升", "成本优化"],
            }}

        # 回退到 section
        return {"layout": "section", "data": {"section_num": "02", "title": "深入探索", "subtitle": ""}}

    def _generate_data_subtitle(self, config: Dict) -> str:
        brief = config.get("brief", "")
        scenario = config.get("scenario", "product")
        subtitles = {
            "product": "产品上线以来的关键指标",
            "business": "核心业绩指标一览",
            "academic": "实验结果与关键数据",
            "work_report": "工作成果关键数据",
            "company": "企业发展核心数据",
            "marketing": "营销效果关键指标",
            "personal": "核心成就与数据",
            "training": "培训效果数据",
            "tech": "技术指标与性能数据",
            "summary": "年度关键数据汇总",
        }
        return subtitles.get(scenario, "关键数据展示")

    def _generate_data_description(self, config: Dict) -> str:
        brief = config.get("brief", "")
        return f"基于{brief}的全面数据统计，各项指标均达到预期目标" if brief else "各项指标均达到预期目标"

    def _generate_extension(self, layout: str, brief: str) -> str:
        """为较短的描述生成扩展内容"""
        extensions = {
            "problem": "。行业亟需创新方案来突破现有瓶颈，实现效率提升和成本优化。",
            "data": "。数据显示持续向好的发展趋势，核心指标稳步增长。",
        }
        return extensions.get(layout, "。通过系统化的方法论确保效果的持续性。")

    def _default_title_for_layout(self, layout: str, config: Dict) -> str:
        defaults = {
            "cover": config.get("brief", "演示文稿"),
            "section": "概览",
            "problem": "核心挑战",
            "solution": "解决方案",
            "data": "关键数据",
            "comparison": "方案对比",
            "team": "核心团队",
            "timeline": "发展路线",
            "quote": "核心理念",
            "chart": "趋势分析",
            "image_hero": "愿景",
            "end": "谢谢",
        }
        return defaults.get(layout, "概览")

    def _strategy_algorithm_substitution(self, config: Dict, feedback: Dict) -> Dict:
        """策略5: 算法替代 - 完全更换设计策略"""
        current = config.get("theme", "deep_ocean")
        alternatives = [t for t in ALL_THEMES if t != current]
        config["theme"] = random.choice(alternatives)
        # 同时切换模板族
        current_family = config.get("family", "elegant")
        fam_alternatives = [f for f in ALL_FAMILIES if f != current_family]
        if fam_alternatives:
            config["family"] = random.choice(fam_alternatives)

        # 根据场景重新选择一套完全不同的布局序列
        scenario = config.get("scenario", "product")
        new_sequence = self._pick_alternative_sequence(scenario)

        # 重建 slides
        slides = config["slides"]
        # 保留 cover 和 end
        cover = slides[0] if slides and slides[0].get("layout") == "cover" else None
        end = slides[-1] if slides and slides[-1].get("layout") == "end" else None

        new_slides = []
        if cover:
            new_slides.append(cover)
        for layout_name in new_sequence:
            if layout_name not in ("cover", "end"):
                new_slides.append(self._create_contextual_slide(layout_name, config))
        if end:
            new_slides.append(end)

        config["slides"] = new_slides
        return config

    def _pick_alternative_sequence(self, scenario: str) -> List[str]:
        """选择一套与当前完全不同的布局序列"""
        sequences = {
            "product": [
                ["section", "problem", "solution", "data", "comparison", "team", "timeline"],
                ["problem", "quote", "solution", "data", "comparison", "timeline"],
                ["section", "data", "problem", "solution", "comparison", "team", "timeline"],
            ],
            "business": [
                ["section", "data", "comparison", "section", "timeline", "quote"],
                ["data", "solution", "comparison", "timeline", "quote"],
                ["section", "data", "solution", "timeline", "comparison", "quote"],
            ],
            "academic": [
                ["section", "problem", "solution", "data", "timeline", "quote"],
                ["section", "problem", "solution", "data", "comparison", "timeline"],
                ["problem", "solution", "data", "quote", "timeline"],
            ],
            "summary": [
                ["section", "data", "solution", "quote", "section", "timeline"],
                ["data", "solution", "timeline", "quote"],
                ["section", "data", "quote", "solution", "timeline"],
            ],
        }
        options = sequences.get(scenario, [
            ["section", "data", "solution", "timeline", "quote"],
            ["data", "solution", "timeline", "quote"],
        ])
        return random.choice(options)

    def _apply_suggestions(self, config: Dict, suggestions: List[str], max_apply: int = 2):
        """从评估建议中选择性应用改进"""
        scenario = config.get("scenario", "product")
        applied = 0
        for sug in suggestions[:5]:
            if applied >= max_apply:
                break
            if "布局" in sug or "layout" in sug.lower() or "多样性" in sug:
                self._strategy_boost_innovation(config, minor=True)
                applied += 1
            elif "内容" in sug or "描述" in sug or "文案" in sug or "丰富" in sug:
                self._strategy_boost_readability(config, minor=True)
                applied += 1
            elif "section" in sug.lower() or "分段" in sug or "段落" in sug:
                self._strategy_boost_hierarchy(config, minor=True)
                applied += 1
            elif "场景" in sug or "匹配" in sug:
                self._strategy_boost_scenario_fit(config, minor=True)
                applied += 1
            elif "引用" in sug or "quote" in sug.lower() or "创意" in sug:
                self._try_insert_quote(config, scenario)
                applied += 1

    def _create_default_slide(self, layout: str) -> Dict:
        """创建一个默认的指定布局页面 (向后兼容)"""
        return self._create_contextual_slide(layout, {"brief": "", "scenario": "product"})

    def _llm_improve(self, config: Dict, feedback: Dict) -> Dict:
        """LLM模式改进 - 调用AI生成改进方案"""
        config = copy.deepcopy(config)
        self._version += 1
        config["version"] = self._version

        try:
            from ai_content import create_generator
            gen = create_generator(self.provider, self.api_key)
            prompt = self._build_improve_prompt(config, feedback)
            result = gen._call_llm(prompt)
            if result:
                import json
                improvements = json.loads(result)
                config["slides"] = improvements.get("slides", config["slides"])
                config["theme"] = improvements.get("theme", config["theme"])
        except Exception:
            # LLM失败时回退到模板模式
            return self._template_improve(config, feedback)

        return config

    def _build_improve_prompt(self, config: Dict, feedback: Dict) -> str:
        """构建LLM改进提示"""
        return f"""Based on the evaluation feedback, improve this PPT configuration.

Current config: {config}
Feedback: {feedback}
Context history: {self.context[-3:]}

Return ONLY a JSON object with:
{{"theme": "theme_name", "slides": [improved slides array]}}

Focus on addressing the weakest dimensions. Be creative but practical."""

    @property
    def version(self) -> int:
        return self._version
