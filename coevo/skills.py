"""
设计技能包 - 场景模板库 v2

每种场景支持多种变体 (variant)，生成时随机选择，增加模板多样性。
每个变体有不同的布局序列和叙事风格。

数据格式严格对齐 generator.py API:
  - stats:        [{"value": "78%", "label": "市场占有率"}]
  - features:     [{"icon": "🎯", "title": "精准定位", "desc": "..."}]
  - metrics:      [{"value": "10M+", "label": "用户量", "change": "+150%"}]
  - comparison:   {"headers": [...], "rows": [["特性", [True, False, True]]]}
  - team:         [{"name": "张三", "role": "CEO", "bio": "...", "color": "#hex"}]
  - timeline:     [{"date": "2024 Q1", "title": "启动", "desc": "..."}]

v2 变更:
  - 每种场景 2-3 个变体 (variant)，随机选择
  - 修复 data 页 subtitle/description 缺失
  - 修复 metrics 缺少 change 字段
  - 扩展 features 描述到 20+ 字符
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import copy
import random


@dataclass
class DesignSkill:
    """设计技能包 - CoEvoSkills 中的 Skill 概念"""
    name: str
    scenario: str
    description: str
    recommended_themes: List[str] = field(default_factory=lambda: ["deep_ocean"])
    recommended_families: List[str] = field(default_factory=lambda: ["elegant"])
    slides: List[Dict[str, Any]] = field(default_factory=list)
    composed_slides: List[Dict[str, Any]] = field(default_factory=list)  # 组合格式可选
    score_history: List[float] = field(default_factory=list)
    _version: int = 0

    def record_score(self, score: float):
        self.score_history.append(score)

    def is_stagnant(self, window: int = 3, threshold: float = 0.3) -> bool:
        if len(self.score_history) < window:
            return False
        recent = self.score_history[-window:]
        return max(recent) - min(recent) < threshold

    def evolve(self) -> "DesignSkill":
        self._version += 1
        return self

    @property
    def version(self) -> int:
        return self._version


# ============================================================
# 场景模板工厂
# ============================================================

def create_product_skill(brief: str = "AI产品路演", variant: int = 0) -> DesignSkill:
    """产品路演场景 - 参考: 产品发布/Pitch Deck"""
    return DesignSkill(
        name="product_pitch",
        scenario="product",
        description="产品路演：展示问题、解决方案、数据、竞品对比、团队和路线图",
        recommended_themes=["deep_ocean", "sunset", "minimal"],
        composed_slides=_scenario_composed_slides("product"),
        slides=[
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "重新定义未来的智能产品",
                "tagline": "用AI赋能每一个决策",
                "date": "2026",
            }},
            {"layout": "problem", "data": {
                "title": "行业痛点",
                "description": "传统方案效率低下，成本高昂，用户体验差，市场亟需颠覆性创新。",
                "stats": [
                    {"value": "78%", "label": "企业面临效率瓶颈"},
                    {"value": "¥3.2T", "label": "市场规模待释放"},
                    {"value": "65%", "label": "用户不满意现状"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "我们的解决方案",
                "subtitle": "三大核心能力，一站式解决",
                "features": [
                    {"icon": "🤖", "title": "AI智能引擎", "desc": "基于大模型的智能决策系统，自动化处理复杂任务"},
                    {"icon": "⚡", "title": "极速部署", "desc": "开箱即用，5分钟完成部署，零代码接入"},
                    {"icon": "🔗", "title": "生态集成", "desc": "无缝对接主流平台，开放API支持二次开发"},
                ],
            }},
            {"layout": "data", "data": {
                "title": "核心数据",
                "subtitle": "上线6个月成绩单",
                "metrics": [
                    {"value": "10M+", "label": "累计用户", "change": "+150%"},
                    {"value": "99.9%", "label": "系统可用性", "change": "+0.3%"},
                    {"value": "¥2.8亿", "label": "节省成本", "change": "+280%"},
                    {"value": "4.9/5", "label": "用户评分", "change": "+0.4"},
                ],
                "description": "数据截至2026年Q1，基于全量用户统计",
            }},
            {"layout": "comparison", "data": {
                "title": "竞争优势",
                "headers": ["能力", "传统方案", "我们", "竞品A"],
                "rows": [
                    ["AI智能", [False, True, False]],
                    ["实时响应", [False, True, True]],
                    ["零代码部署", [False, True, False]],
                    ["开放生态", [False, True, True]],
                    ["性价比", [False, True, False]],
                ],
                "highlight_col": 2,
            }},
            {"layout": "team", "data": {
                "title": "核心团队",
                "members": [
                    {"name": "张明", "role": "CEO", "bio": "前Google高级工程师，15年AI经验", "color": "#00D4AA"},
                    {"name": "李薇", "role": "CTO", "bio": "MIT博士，前OpenAI研究员", "color": "#FF6B35"},
                    {"name": "王磊", "role": "COO", "bio": "连续创业者，曾成功退出2家公司", "color": "#C4A35A"},
                    {"name": "陈静", "role": "CMO", "bio": "前字节跳动营销总监，增长专家", "color": "#FF3366"},
                ],
            }},
            {"layout": "timeline", "data": {
                "title": "发展路线图",
                "milestones": [
                    {"date": "2025 Q2", "title": "产品上线", "desc": "MVP发布，首批种子用户"},
                    {"date": "2025 Q4", "title": "A轮融资", "desc": "完成A轮5000万融资"},
                    {"date": "2026 Q1", "title": "用户破千万", "desc": "用户突破1000万"},
                    {"date": "2026 Q3", "title": "国际化", "desc": "进军东南亚和北美市场"},
                    {"date": "2027 Q1", "title": "IPO", "desc": "计划科创板上市"},
                ],
            }},
            {"layout": "end", "data": {
                "title": "感谢关注",
                "subtitle": "让我们一起重新定义未来",
                "contact": {"email": "hello@example.com", "web": "www.example.com"},
            }},
        ],
    )


def create_business_skill(brief: str = "商务汇报", variant: int = 0) -> DesignSkill:
    """商务汇报场景 - 参考: 总结汇报/商务模板/述职报告"""
    return DesignSkill(
        name="business_report",
        scenario="business",
        description="商务汇报：业绩总结、数据分析、团队展示、未来规划",
        recommended_themes=["corporate", "deep_ocean", "forest"],
        composed_slides=_scenario_composed_slides("business"),
        slides=[
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "2026年度第一季度工作汇报",
                "tagline": "稳中求进，创新突破",
                "date": "2026年4月",
            }},
            {"layout": "section", "data": {
                "section_num": "PART 01",
                "title": "业绩回顾",
                "subtitle": "核心业务指标全面达成",
            }},
            {"layout": "data", "data": {
                "title": "核心业绩指标",
                "subtitle": "2026 Q1 vs 2025 Q1",
                "metrics": [
                    {"value": "¥1.28亿", "label": "营收", "change": "+32%"},
                    {"value": "3,200万", "label": "活跃用户", "change": "+45%"},
                    {"value": "92%", "label": "客户续约率", "change": "+5%"},
                    {"value": "NPS 78", "label": "用户满意度", "change": "+12"},
                ],
                "description": "同比增速超出行业平均水平2倍",
            }},
            {"layout": "comparison", "data": {
                "title": "目标达成情况",
                "headers": ["指标", "目标", "实际", "达成"],
                "rows": [
                    ["营收增长", [False, True, True]],
                    ["用户增长", [False, True, True]],
                    ["成本控制", [False, False, True]],
                    ["产品迭代", [False, True, False]],
                ],
                "highlight_col": 3,
            }},
            {"layout": "section", "data": {
                "section_num": "PART 02",
                "title": "未来规划",
                "subtitle": "拥抱变化，持续增长",
            }},
            {"layout": "timeline", "data": {
                "title": "Q2 重点计划",
                "milestones": [
                    {"date": "4月", "title": "新品发布", "desc": "推出2.0版本"},
                    {"date": "5月", "title": "渠道拓展", "desc": "新增3个区域"},
                    {"date": "6月", "title": "团队扩张", "desc": "招聘50名核心人才"},
                    {"date": "Q3", "title": "战略升级", "desc": "启动B轮融资"},
                ],
            }},
            {"layout": "cycle", "data": {
                "title": "业务增长闭环",
                "subtitle": "持续迭代，飞轮效应",
                "steps": [
                    {"label": "洞察", "desc": "市场与用户洞察"},
                    {"label": "决策", "desc": "数据驱动决策"},
                    {"label": "执行", "desc": "敏捷高效执行"},
                    {"label": "复盘", "desc": "深度复盘优化"},
                ],
            }},
            {"layout": "matrix", "data": {
                "title": "资源配置矩阵",
                "subtitle": "投入产出四象限分析",
                "quadrants": [
                    {"label": "高投入高回报", "items": ["核心产品迭代", "渠道拓展"]},
                    {"label": "低投入高回报", "items": ["流程优化", "自动化"]},
                    {"label": "高投入低回报", "items": ["边缘业务维护"]},
                    {"label": "低投入低回报", "items": ["历史系统兼容"]},
                ],
            }},
            {"layout": "quote", "data": {
                "quote": "创新不是选择，而是生存的必需。",
                "author": "管理团队",
                "source": "2026年战略共识",
                "dark": True,
            }},
            {"layout": "end", "data": {
                "title": "谢谢",
                "subtitle": "期待您的宝贵意见",
                "contact": {"email": "report@company.com"},
            }},
        ],
    )


def create_academic_skill(brief: str = "论文答辩", variant: int = 0) -> DesignSkill:
    """学术答辩场景 - 参考: 论文答辩/开题报告"""
    return DesignSkill(
        name="academic_defense",
        scenario="academic",
        description="论文答辩：研究背景、方法、实验、结论",
        recommended_themes=["deep_ocean", "minimal", "forest"],
        composed_slides=_scenario_composed_slides("academic"),
        slides=[
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "基于深度学习的智能PPT生成方法研究",
                "tagline": "导师：XXX教授  |  答辩人：XXX",
                "date": "2026年6月",
            }},
            {"layout": "section", "data": {
                "section_num": "01",
                "title": "研究背景",
                "subtitle": "问题提出与研究意义",
            }},
            {"layout": "problem", "data": {
                "title": "研究问题",
                "description": "现有PPT自动生成方法存在设计质量不稳定、场景适配性差、用户交互成本高等问题。",
                "stats": [
                    {"value": "87%", "label": "用户对现有工具不满意"},
                    {"value": "3.5h", "label": "平均制作一份PPT耗时"},
                    {"value": "62%", "label": "设计质量不达标率"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "研究方法",
                "subtitle": "提出CoEvo-PPT协同进化框架",
                "features": [
                    {"icon": "🧬", "title": "协同进化", "desc": "生产者-评估者对抗式进化，持续优化设计质量"},
                    {"icon": "📊", "title": "多维评估", "desc": "5维度量化评估体系，覆盖视觉与内容质量"},
                    {"icon": "🎯", "title": "场景适配", "desc": "10种场景模板库，自动匹配最优设计策略"},
                ],
            }},
            {"layout": "data", "data": {
                "title": "实验结果",
                "subtitle": "与基线方法对比",
                "metrics": [
                    {"value": "92.3%", "label": "设计质量评分", "change": "+23%"},
                    {"value": "4.6/5", "label": "用户满意度", "change": "+1.2"},
                    {"value": "45s", "label": "平均生成时间", "change": "-68%"},
                    {"value": "95%", "label": "场景适配率", "change": "+30%"},
                ],
            }},
            {"layout": "timeline", "data": {
                "title": "研究进展",
                "milestones": [
                    {"date": "2025.03", "title": "文献调研", "desc": "完成国内外文献综述"},
                    {"date": "2025.06", "title": "方法设计", "desc": "提出CoEvo-PPT框架"},
                    {"date": "2025.12", "title": "实验验证", "desc": "完成对比实验和消融实验"},
                    {"date": "2026.03", "title": "论文撰写", "desc": "完成论文初稿和修改"},
                    {"date": "2026.06", "title": "答辩", "desc": "提交终稿并答辩"},
                ],
            }},
            {"layout": "quote", "data": {
                "quote": "好的设计不是装饰，而是沟通的桥梁。",
                "author": "Edward Tufte",
                "source": "《视觉化展示》",
                "dark": False,
            }},
            {"layout": "end", "data": {
                "title": "谢谢各位老师",
                "subtitle": "恳请批评指正",
                "contact": {"email": "student@university.edu.cn"},
            }},
        ],
    )


def create_work_report_skill(brief: str = "述职报告", variant: int = 0) -> DesignSkill:
    """述职报告场景 - 参考: 述职报告/工作总结"""
    return DesignSkill(
        name="work_report",
        scenario="work_report",
        description="述职报告：工作回顾、业绩数据、能力展示、未来计划",
        recommended_themes=["corporate", "deep_ocean", "minimal"],
        composed_slides=_scenario_composed_slides("work_report"),
        slides=[
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "2026年度个人述职报告",
                "tagline": "产品研发部 · 高级工程师",
                "date": "2026年",
            }},
            {"layout": "section", "data": {
                "section_num": "PART 01",
                "title": "年度成果",
                "subtitle": "核心项目与关键指标",
            }},
            {"layout": "data", "data": {
                "title": "关键业绩",
                "metrics": [
                    {"value": "12", "label": "完成项目数", "change": "+4"},
                    {"value": "¥800万", "label": "节省成本", "change": "+200%"},
                    {"value": "99.95%", "label": "系统稳定性", "change": "+0.15%"},
                    {"value": "A+", "label": "绩效评级", "change": "晋升"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "核心贡献",
                "features": [
                    {"icon": "🏗️", "title": "架构升级", "desc": "主导微服务架构迁移，系统性能提升300%"},
                    {"icon": "🔧", "title": "工具创新", "desc": "开发自动化测试框架，测试效率提升5倍"},
                    {"icon": "👥", "title": "团队培养", "desc": "指导3名初级工程师成长为骨干"},
                ],
            }},
            {"layout": "process", "data": {
                "title": "工作方法论",
                "subtitle": "系统化的高效执行流程",
                "steps": [
                    {"label": "需求分析", "desc": "深度理解业务目标与技术约束"},
                    {"label": "方案设计", "desc": "权衡取舍，选择最优技术路径"},
                    {"label": "敏捷迭代", "desc": "两周一迭代，快速验证反馈"},
                    {"label": "复盘总结", "desc": "沉淀经验，形成可复用资产"},
                ],
            }},
            {"layout": "section", "data": {
                "section_num": "PART 02",
                "title": "展望未来",
                "subtitle": "持续精进，创造更大价值",
            }},
            {"layout": "timeline", "data": {
                "title": "下年度计划",
                "milestones": [
                    {"date": "Q1", "title": "技术深耕", "desc": "完成AI平台核心模块"},
                    {"date": "Q2", "title": "架构优化", "desc": "推进云原生转型"},
                    {"date": "Q3", "title": "团队建设", "desc": "搭建5人专项团队"},
                    {"date": "Q4", "title": "创新突破", "desc": "申请2项技术专利"},
                ],
            }},
            {"layout": "quote", "data": {
                "quote": "做好每一件小事，就是最大的不平凡。",
                "author": "个人感悟",
                "source": "2026年度述职",
                "dark": True,
            }},
            {"layout": "end", "data": {
                "title": "感谢聆听",
                "subtitle": "期待您的指导与建议",
                "contact": {"email": "engineer@company.com", "wechat": "engineer_wx"},
            }},
        ],
    )


def create_company_skill(brief: str = "公司介绍", variant: int = 0) -> DesignSkill:
    """公司介绍场景 v2 — 修复内容完整性"""
    variants = [
        # 变体A: 规模导向
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "引领行业创新，赋能数字化转型",
                "tagline": "成立于2015年 | 全球5000+企业客户",
                "date": "2026",
            }},
            {"layout": "section", "data": {
                "section_num": "01",
                "title": "关于我们",
                "subtitle": "技术驱动的行业领导者",
            }},
            {"layout": "data", "data": {
                "title": "企业规模",
                "subtitle": "稳健增长的行业领先者",
                "metrics": [
                    {"value": "5000+", "label": "企业客户", "change": "+800"},
                    {"value": "2000+", "label": "员工规模", "change": "+300"},
                    {"value": "50+", "label": "全球办公室", "change": "+8"},
                    {"value": "¥50亿", "label": "年营收", "change": "+35%"},
                ],
                "description": "连续5年保持30%以上年增长率，服务覆盖全球50+国家和地区",
            }},
            {"layout": "solution", "data": {
                "title": "核心业务",
                "subtitle": "三大业务引擎驱动增长",
                "features": [
                    {"icon": "☁️", "title": "云计算平台", "desc": "企业级云基础设施，99.99%可用性，通过等保三级安全认证"},
                    {"icon": "🤖", "title": "AI解决方案", "desc": "行业定制化AI应用，已服务200+大型企业，平均降本40%"},
                    {"icon": "🔐", "title": "数据安全", "desc": "全链路数据加密与合规管理，满足GDPR等国际标准要求"},
                ],
            }},
            {"layout": "team", "data": {
                "title": "管理团队",
                "members": [
                    {"name": "刘总", "role": "董事长", "bio": "20年企业管理经验，连续创业者", "color": "#1B2A4A"},
                    {"name": "赵总", "role": "CEO", "bio": "前阿里巴巴副总裁，MBA", "color": "#00D4AA"},
                    {"name": "孙总", "role": "CTO", "bio": "前华为首席架构师，博士", "color": "#C4A35A"},
                    {"name": "周总", "role": "CFO", "bio": "CPA，15年金融行业经验", "color": "#FF3366"},
                ],
            }},
            {"layout": "timeline", "data": {
                "title": "发展历程",
                "milestones": [
                    {"date": "2015", "title": "公司成立", "desc": "3人创始团队，专注企业服务"},
                    {"date": "2018", "title": "A轮融资", "desc": "获得红杉资本1亿元融资"},
                    {"date": "2021", "title": "全国扩张", "desc": "业务覆盖30个省市，员工破千"},
                    {"date": "2024", "title": "国际化", "desc": "进军东南亚，开设5个海外办公室"},
                    {"date": "2026", "title": "IPO", "desc": "科创板上市，市值突破200亿"},
                ],
            }},
            {"layout": "end", "data": {
                "title": "期待合作",
                "subtitle": "携手共创数字未来",
                "contact": {"email": "business@company.com", "web": "www.company.com", "phone": "400-XXX-XXXX"},
            }},
        ],
        # 变体B: 技术导向
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "以技术创新重塑行业格局",
                "tagline": "技术领先 · 客户至上 · 全球视野",
                "date": "2026",
            }},
            {"layout": "problem", "data": {
                "title": "行业痛点",
                "description": "传统企业数字化转型面临技术门槛高、实施周期长、ROI不确定三大挑战。",
                "stats": [
                    {"value": "78%", "label": "企业数字化转型受阻"},
                    {"value": "18个月", "label": "平均项目实施周期"},
                    {"value": "¥3.5T", "label": "数字化转型市场规模"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "我们的方案",
                "subtitle": "一站式数字化转型平台",
                "features": [
                    {"icon": "🧠", "title": "智能中台", "desc": "统一数据治理与AI能力输出，降低80%技术接入成本"},
                    {"icon": "⚡", "title": "敏捷交付", "desc": "模块化架构支持快速部署，2周完成核心系统上线"},
                    {"icon": "🌐", "title": "开放生态", "desc": "200+API接口，与主流SaaS平台无缝对接，构建生态闭环"},
                ],
            }},
            {"layout": "data", "data": {
                "title": "技术实力",
                "subtitle": "行业领先的技术指标",
                "metrics": [
                    {"value": "99.99%", "label": "系统可用性", "change": "+0.09%"},
                    {"value": "50ms", "label": "平均响应时间", "change": "-60%"},
                    {"value": "200+", "label": "技术专利", "change": "+45"},
                    {"value": "1000+", "label": "API接口", "change": "+300"},
                ],
                "description": "自研核心技术栈，支持百万级并发和PB级数据处理",
            }},
            {"layout": "comparison", "data": {
                "title": "技术优势对比",
                "headers": ["能力", "传统方案", "我们", "竞品A"],
                "rows": [
                    ["部署周期", [False, True, False]],
                    ["系统稳定性", [False, True, True]],
                    ["开放API", [False, True, False]],
                    ["AI能力", [False, True, True]],
                    ["性价比", [False, True, False]],
                ],
                "highlight_col": 2,
            }},
            {"layout": "timeline", "data": {
                "title": "技术演进",
                "milestones": [
                    {"date": "2015", "title": "基础平台", "desc": "核心框架研发完成"},
                    {"date": "2018", "title": "AI赋能", "desc": "引入深度学习引擎"},
                    {"date": "2022", "title": "云原生", "desc": "全面云原生架构升级"},
                    {"date": "2026", "title": "AGI时代", "desc": "大模型深度集成"},
                ],
            }},
            {"layout": "end", "data": {
                "title": "共创新未来",
                "subtitle": "让技术为每一个企业赋能",
                "contact": {"email": "tech@company.com", "web": "www.company.com", "phone": "400-XXX-XXXX"},
            }},
        ],
    ]
    chosen = variants[variant % len(variants)]
    return DesignSkill(
        name="company_intro",
        scenario="company",
        description="公司介绍：企业概况、核心业务、团队实力、发展规划",
        recommended_themes=["deep_ocean", "corporate", "sunset"],
        composed_slides=_scenario_composed_slides("company"),
        slides=copy.deepcopy(chosen),
    )


def create_marketing_skill(brief: str = "营销策划", variant: int = 0) -> DesignSkill:
    """营销策划场景 v2 — 修复内容完整性 + 变体"""
    variants = [
        # 变体A: 增长导向
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "2026品牌全域营销战略",
                "tagline": "以用户为中心，数据驱动增长",
                "date": "2026年",
            }},
            {"layout": "problem", "data": {
                "title": "市场挑战",
                "description": "流量成本攀升，用户注意力碎片化，品牌差异化难度加大，传统营销模式遭遇瓶颈。",
                "stats": [
                    {"value": "+67%", "label": "获客成本增长"},
                    {"value": "3.2s", "label": "用户平均注意力"},
                    {"value": "82%", "label": "品牌认知模糊率"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "核心策略",
                "subtitle": "全域营销三驾马车",
                "features": [
                    {"icon": "📱", "title": "内容营销", "desc": "短视频+直播+种草三位一体，全渠道触达目标用户，提升品牌声量"},
                    {"icon": "🎯", "title": "精准投放", "desc": "AI驱动的用户画像与智能投放优化，实现千人千面的精准触达"},
                    {"icon": "🤝", "title": "私域运营", "desc": "社群+会员体系深度运营，构建品牌自有流量池，降低获客成本"},
                ],
            }},
            {"layout": "section", "data": {
                "section_num": "02",
                "title": "效果预测",
                "subtitle": "数据驱动的ROI保障",
            }},
            {"layout": "data", "data": {
                "title": "预期效果",
                "subtitle": "基于行业标杆的保守估计",
                "metrics": [
                    {"value": "5000万", "label": "曝光量", "change": "+200%"},
                    {"value": "300万", "label": "新增用户", "change": "+150%"},
                    {"value": "2.5倍", "label": "ROI", "change": "+80%"},
                    {"value": "45%", "label": "品牌认知度", "change": "+20%"},
                ],
                "description": "参考同类行业成功案例，投入产出比预计达到行业领先水平",
            }},
            {"layout": "timeline", "data": {
                "title": "执行计划",
                "milestones": [
                    {"date": "Q1", "title": "蓄水期", "desc": "内容矩阵搭建，KOL合作签约"},
                    {"date": "Q2", "title": "爆发期", "desc": "大促活动引爆，全渠道联动"},
                    {"date": "Q3", "title": "沉淀期", "desc": "私域用户沉淀，社群精细化运营"},
                    {"date": "Q4", "title": "复购期", "desc": "会员体系激活，实现用户自增长"},
                ],
            }},
            {"layout": "end", "data": {
                "title": "谢谢",
                "subtitle": "一起打赢这场增长战役",
                "contact": {"email": "marketing@company.com", "web": "www.company.com"},
            }},
        ],
        # 变体B: 品牌导向
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "从流量思维到品牌思维",
                "tagline": "打造有温度的品牌故事",
                "date": "2026年",
            }},
            {"layout": "section", "data": {
                "section_num": "01",
                "title": "品牌定位",
                "subtitle": "找到差异化的品牌表达",
            }},
            {"layout": "problem", "data": {
                "title": "品牌困境",
                "description": "在信息过载的时代，如何让品牌真正走进用户心里？不是 louder，而是 smarter。",
                "stats": [
                    {"value": "5000+", "label": "日均广告接触量"},
                    {"value": "76%", "label": "用户主动忽略广告"},
                    {"value": "9次", "label": "品牌记忆所需触达"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "品牌策略",
                "subtitle": "讲好品牌故事的三个维度",
                "features": [
                    {"icon": "💡", "title": "品牌内核", "desc": "挖掘品牌独特价值主张，构建清晰的品牌故事线和视觉识别体系"},
                    {"icon": "🎬", "title": "内容创作", "desc": "专业内容团队打造高质量图文、短视频、纪录片等多形态内容"},
                    {"icon": "🌍", "title": "全域传播", "desc": "整合社交媒体、线下活动、跨界联名，形成品牌声量共振效应"},
                ],
            }},
            {"layout": "data", "data": {
                "title": "品牌价值预期",
                "subtitle": "品牌资产的量化指标",
                "metrics": [
                    {"value": "TOP3", "label": "行业品牌认知排名", "change": "↑5位"},
                    {"value": "85%", "label": "品牌好感度", "change": "+25%"},
                    {"value": "60%", "label": "用户推荐率", "change": "+30%"},
                    {"value": "3x", "label": "品牌溢价能力", "change": "+100%"},
                ],
                "description": "品牌力提升带动长期用户增长和商业价值转化",
            }},
            {"layout": "quote", "data": {
                "quote": "品牌就是当你不在房间时别人怎么谈论你。",
                "author": "杰夫·贝佐斯",
                "source": "亚马逊创始人",
                "dark": True,
            }},
            {"layout": "end", "data": {
                "title": "共创品牌未来",
                "subtitle": "让品牌成为用户的选择理由",
                "contact": {"email": "brand@company.com", "web": "www.company.com"},
            }},
        ],
    ]
    chosen = variants[variant % len(variants)]
    return DesignSkill(
        name="marketing_plan",
        scenario="marketing",
        description="营销策划：市场分析、策略方案、执行计划、预期效果",
        recommended_themes=["sunset", "deep_ocean", "minimal"],
        composed_slides=_scenario_composed_slides("marketing"),
        slides=copy.deepcopy(chosen),
    )


def create_personal_skill(brief: str = "个人简历", variant: int = 0) -> DesignSkill:
    """个人简历场景 v2 — 修复内容完整性 + 增加变体"""
    variants = [
        # 变体A: 能力导向
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "高级产品经理 · 5年经验",
                "tagline": "用产品改变世界",
                "date": "2026",
            }},
            {"layout": "data", "data": {
                "title": "核心竞争力",
                "subtitle": "数据驱动的产品专家",
                "metrics": [
                    {"value": "5年", "label": "产品管理经验", "change": "+2年"},
                    {"value": "8个", "label": "成功产品案例", "change": "+3个"},
                    {"value": "¥2亿", "label": "累计GMV", "change": "+150%"},
                    {"value": "TOP5%", "label": "公司绩效排名", "change": "↑10%"},
                ],
                "description": "从0到1主导多款千万级产品，擅长数据分析和用户增长",
            }},
            {"layout": "solution", "data": {
                "title": "核心技能",
                "subtitle": "产品全栈能力矩阵",
                "features": [
                    {"icon": "📋", "title": "产品规划", "desc": "从0到1产品方法论，擅长需求分析、优先级管理与路线图制定"},
                    {"icon": "📊", "title": "数据驱动", "desc": "SQL/Python深度数据分析，精通A/B测试与增长实验方法论"},
                    {"icon": "🤝", "title": "跨团队协作", "desc": "高效协调研发、设计、运营团队，推动复杂项目按时落地交付"},
                ],
            }},
            {"layout": "timeline", "data": {
                "title": "职业历程",
                "milestones": [
                    {"date": "2021", "title": "产品经理", "desc": "加入头部大厂，负责核心产品线从0到1"},
                    {"date": "2023", "title": "高级PM", "desc": "晋升高级产品经理，主导创新业务线"},
                    {"date": "2025", "title": "产品总监", "desc": "管理10人产品团队，年度GMV突破2亿"},
                    {"date": "2026", "title": "新征程", "desc": "寻找更大舞台，追求更高价值创造"},
                ],
            }},
            {"layout": "quote", "data": {
                "quote": "好的产品经理是用户的代言人，也是团队的翻译官。",
                "author": "我的产品哲学",
                "source": "",
                "dark": False,
            }},
            {"layout": "end", "data": {
                "title": "期待交流",
                "subtitle": "随时欢迎联系",
                "contact": {"email": "me@email.com", "wechat": "my_wechat", "phone": "138-XXXX-XXXX"},
            }},
        ],
        # 变体B: 成就导向
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "用数据说话，以结果为导向",
                "tagline": "5年产品经验 · 千万级产品操盘手",
                "date": "2026",
            }},
            {"layout": "section", "data": {
                "section_num": "01",
                "title": "关于我",
                "subtitle": "产品思维驱动业务增长",
            }},
            {"layout": "problem", "data": {
                "title": "我能解决什么问题",
                "description": "擅长将复杂的业务需求转化为清晰的产品方案，通过数据驱动决策，推动团队高效协作。",
                "stats": [
                    {"value": "3x", "label": "团队效率提升"},
                    {"value": "98%", "label": "项目按时交付率"},
                    {"value": "¥2亿", "label": "累计创造GMV"},
                ],
            }},
            {"layout": "data", "data": {
                "title": "关键成就",
                "subtitle": "可量化的业务成果",
                "metrics": [
                    {"value": "3款", "label": "千万级产品", "change": "+2"},
                    {"value": "200万+", "label": "服务用户", "change": "+80%"},
                    {"value": "40%", "label": "留存率提升", "change": "+15%"},
                    {"value": "A+", "label": "绩效评级", "change": "连续3年"},
                ],
                "description": "每个数据背后都是真实的业务场景和完整的执行闭环",
            }},
            {"layout": "solution", "data": {
                "title": "方法论",
                "subtitle": "经过验证的产品工作框架",
                "features": [
                    {"icon": "🎯", "title": "精准定义", "desc": "通过用户调研和数据分析精准定义问题，避免资源浪费"},
                    {"icon": "📐", "title": "结构化拆解", "desc": "将复杂目标拆解为可执行的任务清单，明确优先级和里程碑"},
                    {"icon": "🚀", "title": "敏捷交付", "desc": "快速迭代验证，2周一个MVP周期，持续优化直至目标达成"},
                ],
            }},
            {"layout": "timeline", "data": {
                "title": "成长轨迹",
                "milestones": [
                    {"date": "2021", "title": "入行", "desc": "加入大厂产品团队，快速成长"},
                    {"date": "2022", "title": "突破", "desc": "首个独立产品突破百万用户"},
                    {"date": "2024", "title": "管理", "desc": "晋升产品总监，搭建5人团队"},
                    {"date": "2026", "title": "跨越", "desc": "准备迎接更大挑战"},
                ],
            }},
            {"layout": "end", "data": {
                "title": "期待合作",
                "subtitle": "一起创造更大的价值",
                "contact": {"email": "me@email.com", "wechat": "my_wechat", "phone": "138-XXXX-XXXX"},
            }},
        ],
    ]
    chosen = variants[variant % len(variants)]
    return DesignSkill(
        name="personal_resume",
        scenario="personal",
        description="个人简历/自我介绍：个人信息、核心能力、经历展示",
        recommended_themes=["minimal", "deep_ocean", "forest"],
        composed_slides=_scenario_composed_slides("personal"),
        slides=copy.deepcopy(chosen),
    )


def create_training_skill(brief: str = "培训课件", variant: int = 0) -> DesignSkill:
    """培训课件场景 v2 — 修复内容完整性"""
    variants = [
        # 变体A: 技能培训
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "高效沟通与演讲技巧",
                "tagline": "内训课程 · 第3期",
                "date": "2026年",
            }},
            {"layout": "section", "data": {
                "section_num": "01",
                "title": "课程目标",
                "subtitle": "掌握高效沟通的核心方法论",
            }},
            {"layout": "problem", "data": {
                "title": "为什么沟通这么难？",
                "description": "研究表明，职场中70%的问题源于沟通不畅。有效的沟通能力是可以系统训练和提升的。",
                "stats": [
                    {"value": "70%", "label": "职场问题源于沟通"},
                    {"value": "55%", "label": "信息通过肢体语言传递"},
                    {"value": "93%", "label": "沟通效果=内容+语调+肢体"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "高效沟通三步法",
                "subtitle": "经过验证的沟通方法论",
                "features": [
                    {"icon": "👂", "title": "积极倾听", "desc": "用耳朵、眼睛和心去理解对方的真实需求，避免预判和打断"},
                    {"icon": "💬", "title": "清晰表达", "desc": "结构化思维，用金字塔原理组织语言，让复杂信息简单明了"},
                    {"icon": "🔄", "title": "反馈确认", "desc": "及时复述和确认关键信息，确保双向理解的准确传递"},
                ],
            }},
            {"layout": "data", "data": {
                "title": "培训效果预期",
                "subtitle": "基于过往学员数据统计",
                "metrics": [
                    {"value": "3x", "label": "沟通效率提升", "change": "+200%"},
                    {"value": "50%", "label": "误解减少", "change": "-50%"},
                    {"value": "90%", "label": "学员满意度", "change": "+15%"},
                    {"value": "6h", "label": "课程时长", "change": "浓缩精华"},
                ],
                "description": "参训学员平均3个月内可见明显改善，满意度持续领先同类课程",
            }},
            {"layout": "quote", "data": {
                "quote": "沟通的最大问题，是以为沟通已经发生了。",
                "author": "萧伯纳",
                "source": "",
                "dark": True,
            }},
            {"layout": "end", "data": {
                "title": "谢谢参与",
                "subtitle": "实践是最好的老师",
                "contact": {"email": "training@company.com", "web": "www.company.com"},
            }},
        ],
        # 变体B: 管理培训
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "新任管理者领导力发展",
                "tagline": "管理启航计划 · 2026",
                "date": "2026年",
            }},
            {"layout": "section", "data": {
                "section_num": "01",
                "title": "管理者的角色",
                "subtitle": "从个人贡献者到团队领导者",
            }},
            {"layout": "problem", "data": {
                "title": "新管理者的三大挑战",
                "description": "从业务骨干走向管理岗位，面临角色转变、时间管理、团队激励三大核心挑战。",
                "stats": [
                    {"value": "60%", "label": "新管理者感到不适应"},
                    {"value": "40%", "label": "新管理者在首年离职"},
                    {"value": "3倍", "label": "好管理的团队产出差距"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "领导力框架",
                "subtitle": "GROW模型驱动管理实践",
                "features": [
                    {"icon": "🎯", "title": "目标设定", "desc": "运用SMART原则制定团队目标，确保方向清晰、可衡量、有挑战"},
                    {"icon": "🤝", "title": "辅导反馈", "desc": "掌握SBI反馈模型，及时给予建设性反馈，帮助团队持续成长"},
                    {"icon": "📊", "title": "绩效管理", "desc": "建立数据驱动的绩效追踪体系，用OKR对齐团队和个人目标"},
                ],
            }},
            {"layout": "data", "data": {
                "title": "培训成果",
                "subtitle": "往期学员追踪数据",
                "metrics": [
                    {"value": "95%", "label": "学员成功转型", "change": "+30%"},
                    {"value": "2.5x", "label": "团队效率提升", "change": "+150%"},
                    {"value": "85%", "label": "下属满意度", "change": "+25%"},
                    {"value": "12周", "label": "完整培训周期", "change": "含实践"},
                ],
                "description": "系统化培训体系覆盖理论学习、案例研讨、实战演练三个阶段",
            }},
            {"layout": "timeline", "data": {
                "title": "课程安排",
                "milestones": [
                    {"date": "Week 1-2", "title": "角色认知", "desc": "管理者思维转变与自我管理"},
                    {"date": "Week 3-6", "title": "核心技能", "desc": "沟通、辅导、绩效管理实操"},
                    {"date": "Week 7-10", "title": "实战演练", "desc": "真实管理场景模拟与反馈"},
                    {"date": "Week 11-12", "title": "总结复盘", "desc": "个人发展计划制定与答辩"},
                ],
            }},
            {"layout": "end", "data": {
                "title": "开启管理之路",
                "subtitle": "领导力是一段终身旅程",
                "contact": {"email": "training@company.com", "web": "www.company.com"},
            }},
        ],
    ]
    chosen = variants[variant % len(variants)]
    return DesignSkill(
        name="training_course",
        scenario="training",
        description="培训课件：课程概述、核心知识、实践案例、总结回顾",
        recommended_themes=["forest", "deep_ocean", "corporate"],
        composed_slides=_scenario_composed_slides("training"),
        slides=copy.deepcopy(chosen),
    )


def create_tech_skill(brief: str = "技术分享", variant: int = 0) -> DesignSkill:
    """技术分享场景 - 参考: 网络科技/技术分享"""
    return DesignSkill(
        name="tech_share",
        scenario="tech",
        description="技术分享：技术背景、架构设计、性能数据、未来展望",
        recommended_themes=["minimal", "deep_ocean", "sunset"],
        composed_slides=_scenario_composed_slides("tech"),
        slides=[
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "大模型在PPT自动生成中的应用实践",
                "tagline": "技术分享会 · 2026",
                "date": "",
            }},
            {"layout": "section", "data": {
                "section_num": "01",
                "title": "技术背景",
                "subtitle": "AI驱动的设计自动化浪潮",
            }},
            {"layout": "problem", "data": {
                "title": "技术挑战",
                "description": "如何让AI理解设计美学、生成符合人类审美的PPT？核心挑战在于设计知识的形式化表达。",
                "stats": [
                    {"value": "12种", "label": "布局类型需适配"},
                    {"value": "5套", "label": "配色方案需协调"},
                    {"value": "∞", "label": "内容变化组合"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "技术方案",
                "features": [
                    {"icon": "🧬", "title": "协同进化", "desc": "CoEvoSkills架构：Producer-Evaluator对抗式进化"},
                    {"icon": "📐", "title": "设计系统", "desc": "黄金比例+12栏栅格+瑞士国际排版"},
                    {"icon": "🤖", "title": "LLM集成", "desc": "Claude/GPT双引擎，支持离线模板模式"},
                ],
            }},
            {"layout": "comparison", "data": {
                "title": "方案对比",
                "headers": ["维度", "模板方案", "纯AI方案", "CoEvo方案"],
                "rows": [
                    ["设计质量", [False, True, True]],
                    ["可控性", [True, False, True]],
                    ["创新性", [False, True, True]],
                    ["生成速度", [True, False, True]],
                    ["成本", [True, False, True]],
                ],
                "highlight_col": 3,
            }},
            {"layout": "data", "data": {
                "title": "性能指标",
                "metrics": [
                    {"value": "45s", "label": "平均生成时间", "change": "-80%"},
                    {"value": "92%", "label": "设计质量评分", "change": "+40%"},
                    {"value": "10种", "label": "支持场景", "change": "+5"},
                    {"value": "99%", "label": "格式兼容性", "change": "+15%"},
                ],
            }},
            {"layout": "end", "data": {
                "title": "Q & A",
                "subtitle": "欢迎提问和讨论",
                "contact": {"email": "dev@company.com", "wechat": "tech_share"},
            }},
        ],
    )


def create_summary_skill(brief: str = "年终总结", variant: int = 0) -> DesignSkill:
    """年终总结场景 v2 — 增加变体"""
    variants = [
        # 变体A: 成绩导向
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "2026年度工作总结与2027展望",
                "tagline": "乘风破浪，未来可期",
                "date": "2026年12月",
            }},
            {"layout": "section", "data": {
                "section_num": "PART 01",
                "title": "年度回顾",
                "subtitle": "不平凡的2026",
            }},
            {"layout": "data", "data": {
                "title": "年度成绩单",
                "subtitle": "用数据说话",
                "metrics": [
                    {"value": "¥5亿", "label": "年度营收", "change": "+45%"},
                    {"value": "5000万", "label": "累计用户", "change": "+120%"},
                    {"value": "300+", "label": "企业客户", "change": "+80%"},
                    {"value": "98%", "label": "客户满意度", "change": "+8%"},
                ],
                "description": "超额完成年度目标，多项指标创历史新高，为2027年奠定坚实基础",
            }},
            {"layout": "solution", "data": {
                "title": "年度亮点",
                "subtitle": "三大关键成就",
                "features": [
                    {"icon": "🏆", "title": "产品突破", "desc": "发布3.0版本，NPS评分从45提升至72，用户口碑大幅提升"},
                    {"icon": "🌍", "title": "市场拓展", "desc": "成功开拓东南亚3国市场，海外营收占比突破15%"},
                    {"icon": "👨‍💻", "title": "团队成长", "desc": "团队规模翻倍至200人，核心人才留存率95%，内部晋升率30%"},
                ],
            }},
            {"layout": "comparison", "data": {
                "title": "年度 vs 目标",
                "headers": ["指标", "年度目标", "实际达成", "超预期"],
                "rows": [
                    ["营收", [False, True, True]],
                    ["用户增长", [False, True, True]],
                    ["客户满意度", [False, True, True]],
                    ["团队建设", [False, True, False]],
                ],
                "highlight_col": 3,
            }},
            {"layout": "quote", "data": {
                "quote": "每一次危机，都是成长的契机。2026年我们做到了。",
                "author": "CEO年度寄语",
                "source": "",
                "dark": True,
            }},
            {"layout": "section", "data": {
                "section_num": "PART 02",
                "title": "2027 展望",
                "subtitle": "更大的梦想，更强的执行",
            }},
            {"layout": "timeline", "data": {
                "title": "2027 战略路线图",
                "milestones": [
                    {"date": "Q1", "title": "产品升级", "desc": "AI能力全面升级，发布4.0版本"},
                    {"date": "Q2", "title": "市场扩张", "desc": "进军欧洲市场，本地化运营"},
                    {"date": "Q3", "title": "生态建设", "desc": "开放平台上线，构建开发者社区"},
                    {"date": "Q4", "title": "资本运作", "desc": "启动IPO进程，冲刺上市目标"},
                ],
            }},
            {"layout": "end", "data": {
                "title": "2027，一起加油",
                "subtitle": "新年快乐",
                "contact": {"email": "team@company.com", "web": "www.company.com", "phone": "400-XXX-XXXX"},
            }},
        ],
        # 变体B: 反思成长导向
        [
            {"layout": "cover", "data": {
                "title": brief,
                "subtitle": "回顾与展望：在不确定中寻找确定性",
                "tagline": "2026年度总结",
                "date": "2026年12月",
            }},
            {"layout": "section", "data": {
                "section_num": "PART 01",
                "title": "成绩与反思",
                "subtitle": "真实面对，方能持续成长",
            }},
            {"layout": "data", "data": {
                "title": "核心数据一览",
                "subtitle": "全年关键指标追踪",
                "metrics": [
                    {"value": "¥5亿", "label": "年度营收", "change": "+45%"},
                    {"value": "5000万", "label": "累计用户", "change": "+120%"},
                    {"value": "92%", "label": "目标完成率", "change": "+12%"},
                    {"value": "4.5/5", "label": "团队评分", "change": "+0.5"},
                ],
                "description": "虽有挑战，但团队展现了强大的韧性和执行力",
            }},
            {"layout": "problem", "data": {
                "title": "遇到的挑战",
                "description": "坦诚面对：市场竞争加剧、用户增长放缓、技术债务积累，每一个挑战都是成长的养分。",
                "stats": [
                    {"value": "35%", "label": "市场竞争强度增加"},
                    {"value": "15%", "label": "获客成本上升"},
                    {"value": "20%", "label": "技术债务占比"},
                ],
            }},
            {"layout": "solution", "data": {
                "title": "应对策略",
                "subtitle": "化挑战为机遇",
                "features": [
                    {"icon": "🔬", "title": "差异化创新", "desc": "深耕核心技术壁垒，打造竞品难以复制的差异化优势"},
                    {"icon": "💰", "title": "精细化运营", "desc": "从粗放增长转向精细化运营，提升LTV/CAC比至行业领先"},
                    {"icon": "🛠️", "title": "技术升级", "desc": "启动技术债务清理计划，Q2前完成核心架构重构"},
                ],
            }},
            {"layout": "section", "data": {
                "section_num": "PART 02",
                "title": "2027 规划",
                "subtitle": "聚焦关键战役",
            }},
            {"layout": "timeline", "data": {
                "title": "2027 关键里程碑",
                "milestones": [
                    {"date": "Q1", "title": "技术重构", "desc": "完成核心系统升级，技术债务减半"},
                    {"date": "Q2", "title": "新品发布", "desc": "4.0版本上线，AI能力跃升"},
                    {"date": "Q3", "title": "市场突破", "desc": "新市场拓展，海外营收占比超20%"},
                    {"date": "Q4", "title": "IPO冲刺", "desc": "完成审计和申报，启动上市流程"},
                ],
            }},
            {"layout": "quote", "data": {
                "quote": "回顾过去不是为了沉湎，而是为了更好地前行。",
                "author": "年度总结寄语",
                "source": "",
                "dark": True,
            }},
            {"layout": "end", "data": {
                "title": "2027，再出发",
                "subtitle": "保持初心，砥砺前行",
                "contact": {"email": "team@company.com", "web": "www.company.com"},
            }},
        ],
    ]
    chosen = variants[variant % len(variants)]
    return DesignSkill(
        name="year_end_summary",
        scenario="summary",
        description="年终总结：全年回顾、亮点成绩、经验教训、新年展望",
        recommended_themes=["sunset", "corporate", "deep_ocean"],
        composed_slides=_scenario_composed_slides("summary"),
        slides=copy.deepcopy(chosen),
    )


# ============================================================
# 组合格式模板 — 每场景 1-2 个 composed slide
# ============================================================

def _scenario_composed_slides(scenario: str) -> List[Dict[str, Any]]:
    """为场景生成 composed slide 模板列表"""
    slides = {
        "business": [
            {"template": "dashboard_4", "regions": {
                "tl": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "¥1.28亿", "label": "营收", "change": "+32%"},
                ]}},
                "tr": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "3,200万", "label": "活跃用户", "change": "+45%"},
                ]}},
                "bl": {"component": "stat_cards", "data": {"stats": [
                    {"value": "92%", "label": "续约率"},
                ]}},
                "br": {"component": "stat_cards", "data": {"stats": [
                    {"value": "NPS 78", "label": "满意度"},
                ]}},
            }},
            {"template": "sidebar", "regions": {
                "main": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "¥5亿", "label": "年度营收", "change": "+45%"},
                    {"value": "300+", "label": "企业客户", "change": "+80%"},
                ]}},
                "sidebar": {"component": "description_block", "data": {
                    "title": "关键洞察",
                    "description": "核心业务指标全面达成，同比增速超出行业平均水平2倍",
                }},
            }},
        ],
        "product": [
            {"template": "2col", "regions": {
                "left": {"component": "stat_cards", "data": {"stats": [
                    {"value": "78%", "label": "市场占有率"},
                    {"value": "¥3.2T", "label": "市场规模"},
                    {"value": "65%", "label": "增长率"},
                ]}},
                "right": {"component": "feature_cards", "data": {"features": [
                    {"icon": "🎯", "title": "精准定位", "desc": "数据驱动的精准分析策略"},
                    {"icon": "⚡", "title": "高效执行", "desc": "系统化方法论快速落地"},
                    {"icon": "📊", "title": "效果可量化", "desc": "全程数据追踪ROI清晰"},
                ]}},
            }},
            {"template": "2col", "regions": {
                "left": {"component": "comparison_table", "data": {
                    "title": "竞争优势",
                    "headers": ["维度", "传统", "我们", "竞品"],
                    "rows": [
                        ["AI智能", [False, True, False]],
                        ["实时响应", [False, True, True]],
                        ["零代码", [False, True, False]],
                    ],
                    "highlight_col": 2,
                }},
                "right": {"component": "insight_cards", "data": {"insights": [
                    {"title": "核心优势", "text": "在AI和易用性维度全面领先"},
                    {"title": "壁垒", "text": "技术护城河深厚，竞品难以复制"},
                ]}},
            }},
        ],
        "summary": [
            {"template": "dashboard_4", "regions": {
                "tl": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "¥5亿", "label": "年度营收", "change": "+45%"},
                ]}},
                "tr": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "5000万", "label": "累计用户", "change": "+120%"},
                ]}},
                "bl": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "300+", "label": "企业客户", "change": "+80%"},
                ]}},
                "br": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "98%", "label": "客户满意度", "change": "+8%"},
                ]}},
            }},
            {"template": "hero_grid", "regions": {
                "hero": {"component": "timeline_bar", "data": {
                    "title": "年度关键里程碑",
                    "milestones": [
                        {"date": "Q1", "title": "产品升级", "desc": "3.0版本发布"},
                        {"date": "Q2", "title": "市场拓展", "desc": "海外市场突破"},
                        {"date": "Q3", "title": "生态建设", "desc": "开放平台上线"},
                        {"date": "Q4", "title": "资本运作", "desc": "启动IPO进程"},
                    ],
                }},
                "col0": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "¥5亿", "label": "营收", "change": "+45%"},
                ]}},
                "col1": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "120%", "label": "目标完成", "change": "+20%"},
                ]}},
                "col2": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "A+", "label": "团队评级", "change": "↑2级"},
                ]}},
            }},
        ],
        "company": [
            {"template": "hero_grid", "regions": {
                "hero": {"component": "title_block", "data": {
                    "title": "企业规模", "subtitle": "稳健增长的行业领先者",
                }},
                "col0": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "5000+", "label": "企业客户", "change": "+800"},
                ]}},
                "col1": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "2000+", "label": "员工", "change": "+300"},
                ]}},
                "col2": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "¥50亿", "label": "年营收", "change": "+35%"},
                ]}},
            }},
            {"template": "dashboard_4", "regions": {
                "tl": {"component": "feature_cards", "data": {"features": [
                    {"icon": "☁️", "title": "云计算", "desc": "企业级基础设施"},
                    {"icon": "🤖", "title": "AI方案", "desc": "行业定制化应用"},
                ]}},
                "tr": {"component": "stat_cards", "data": {"stats": [
                    {"value": "99.99%", "label": "可用性"},
                    {"value": "200+", "label": "技术专利"},
                ]}},
                "bl": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "5000+", "label": "服务客户", "change": "+800"},
                ]}},
                "br": {"component": "insight_cards", "data": {"insights": [
                    {"title": "行业地位", "text": "连续5年市场份额前三"},
                ]}},
            }},
        ],
        "tech": [
            {"template": "2col", "regions": {
                "left": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "45s", "label": "生成时间", "change": "-80%"},
                    {"value": "92%", "label": "质量评分", "change": "+40%"},
                ]}},
                "right": {"component": "feature_cards", "data": {"features": [
                    {"icon": "🧬", "title": "协同进化", "desc": "Producer-Evaluator对抗式进化"},
                    {"icon": "📐", "title": "设计系统", "desc": "黄金比例+瑞士排版体系"},
                    {"icon": "🤖", "title": "LLM集成", "desc": "支持多种大模型引擎"},
                ]}},
            }},
            {"template": "sidebar", "regions": {
                "main": {"component": "process_flow", "data": {
                    "title": "技术流程",
                    "steps": [
                        {"num": "01", "title": "需求分析", "desc": "理解业务痛点"},
                        {"num": "02", "title": "方案设计", "desc": "架构评审与选型"},
                        {"num": "03", "title": "快速开发", "desc": "敏捷迭代交付"},
                        {"num": "04", "title": "上线运营", "desc": "监控与持续优化"},
                    ],
                }},
                "sidebar": {"component": "description_block", "data": {
                    "title": "技术优势",
                    "description": "基于微服务架构和云原生技术栈，支持百万级并发",
                }},
            }},
        ],
        "academic": [
            {"template": "2col", "regions": {
                "left": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "92.3%", "label": "准确率", "change": "+23%"},
                    {"value": "45s", "label": "处理时间", "change": "-68%"},
                ]}},
                "right": {"component": "feature_cards", "data": {"features": [
                    {"icon": "🧬", "title": "方法创新", "desc": "提出协同进化框架"},
                    {"icon": "📊", "title": "实验充分", "desc": "5组对比+消融实验"},
                    {"icon": "🎯", "title": "场景适配", "desc": "10种场景验证"},
                ]}},
            }},
        ],
        "work_report": [
            {"template": "dashboard_4", "regions": {
                "tl": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "12", "label": "完成项目", "change": "+4"},
                ]}},
                "tr": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "¥800万", "label": "节省成本", "change": "+200%"},
                ]}},
                "bl": {"component": "stat_cards", "data": {"stats": [
                    {"value": "A+", "label": "绩效评级"},
                ]}},
                "br": {"component": "stat_cards", "data": {"stats": [
                    {"value": "99.95%", "label": "系统稳定性"},
                ]}},
            }},
        ],
        "marketing": [
            {"template": "hero_grid", "regions": {
                "hero": {"component": "title_block", "data": {
                    "title": "营销效果预测", "subtitle": "基于行业标杆的保守估计",
                }},
                "col0": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "5000万", "label": "曝光量", "change": "+200%"},
                ]}},
                "col1": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "2.5x", "label": "ROI", "change": "+80%"},
                ]}},
                "col2": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "45%", "label": "认知度", "change": "+20%"},
                ]}},
            }},
        ],
        "personal": [
            {"template": "2col", "regions": {
                "left": {"component": "metric_cards", "data": {"metrics": [
                    {"value": "5年", "label": "工作经验", "change": "+2年"},
                    {"value": "8个", "label": "成功案例", "change": "+3个"},
                ]}},
                "right": {"component": "feature_cards", "data": {"features": [
                    {"icon": "📋", "title": "产品规划", "desc": "从0到1产品方法论"},
                    {"icon": "📊", "title": "数据驱动", "desc": "深度数据分析能力"},
                    {"icon": "🤝", "title": "跨团队协作", "desc": "高效推动复杂项目"},
                ]}},
            }},
        ],
        "training": [
            {"template": "sidebar", "regions": {
                "main": {"component": "process_flow", "data": {
                    "title": "学习方法",
                    "steps": [
                        {"num": "01", "title": "倾听", "desc": "积极倾听理解需求"},
                        {"num": "02", "title": "表达", "desc": "结构化清晰表达"},
                        {"num": "03", "title": "反馈", "desc": "及时确认双向理解"},
                    ],
                }},
                "sidebar": {"component": "stat_cards", "data": {"stats": [
                    {"value": "90%", "label": "学员满意度"},
                    {"value": "3x", "label": "效率提升"},
                ]}},
            }},
        ],
    }
    return slides.get(scenario, [])


# ============================================================
# 场景注册表
# ============================================================

SCENARIO_REGISTRY = {
    "product": create_product_skill,
    "business": create_business_skill,
    "academic": create_academic_skill,
    "work_report": create_work_report_skill,
    "company": create_company_skill,
    "marketing": create_marketing_skill,
    "personal": create_personal_skill,
    "training": create_training_skill,
    "tech": create_tech_skill,
    "summary": create_summary_skill,
}


def get_skill(scenario: str, brief: str = "", variant: int = None) -> DesignSkill:
    """根据场景获取设计技能包，支持随机变体选择"""
    if scenario not in SCENARIO_REGISTRY:
        raise ValueError(
            f"未知场景 '{scenario}'。"
            f"可选: {list(SCENARIO_REGISTRY.keys())}"
        )
    factory = SCENARIO_REGISTRY[scenario]
    # 随机选择变体，增加每次生成的多样性
    if variant is None:
        variant = random.randint(0, 2)  # 支持最多3个变体
    return factory(brief=brief or scenario, variant=variant)


def list_scenarios() -> list:
    """列出所有可用场景"""
    return [
        {"key": k, "name": fn().name, "desc": fn().description}
        for k, fn in SCENARIO_REGISTRY.items()
    ]
