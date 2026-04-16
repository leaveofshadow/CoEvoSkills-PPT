"""
世界上最好的PPT排版引擎 - 完整演示
展示全部12种布局 + 图表渲染 + 图片处理 + AI生成。
"""

import sys
import os
from generator import PitchDeckGenerator
from charts import ChartBuilder
from images import ImageProcessor


def demo_manual():
    """手动模式：逐页构建完整路演PPT（14页）"""
    # 先生成图表和图片资源
    assets_dir = "assets"
    os.makedirs(assets_dir, exist_ok=True)

    cb = ChartBuilder(theme="deep_ocean")
    ip = ImageProcessor

    # 生成图表
    cb.bar_chart(
        labels=["2023", "2024", "2025", "2026E"],
        values=[120, 450, 1200, 2800],
        title="Annual Revenue ($K)",
        output_path=f"{assets_dir}/bar_revenue.png",
    )
    cb.pie_chart(
        labels=["Enterprise", "SMB", "Startup", "Free"],
        values=[45, 30, 20, 5],
        title="Customer Segments",
        output_path=f"{assets_dir}/pie_segments.png",
    )
    cb.line_chart(
        x_labels=["Q1", "Q2", "Q3", "Q4", "Q1'", "Q2'"],
        y_series=[[800, 2100, 4200, 6800, 9500, 12800]],
        series_names=["Users"],
        title="User Growth",
        output_path=f"{assets_dir}/line_growth.png",
    )
    cb.funnel_chart(
        labels=["TAM $50B", "SAM $12B", "SOM $800M"],
        values=[50, 12, 0.8],
        title="Market Size ($B)",
        output_path=f"{assets_dir}/funnel_market.png",
    )

    # 生成占位图
    ip.placeholder(
        1600, 900, text="DataAI",
        bg_color="#1B2A4A",
        output_path=f"{assets_dir}/hero_placeholder.png",
    )
    ip.placeholder(
        800, 600, text="Product",
        bg_color="#0B1420",
        output_path=f"{assets_dir}/product_placeholder.png",
    )

    print("[OK] Assets generated")

    # ---- 构建PPT ----
    gen = PitchDeckGenerator(theme="deep_ocean", title="DataAI")

    # 1. 封面
    gen.add_cover(
        title="DataAI",
        subtitle="AI驱动的企业数据分析平台",
        tagline="让每个人都能用数据做决策",
        date="2026年4月",
    )

    # 2. 图片封面（占位图演示）
    gen.add_image_hero(
        title="DataAI",
        subtitle="重新定义企业数据分析",
        image_path=f"{assets_dir}/hero_placeholder.png",
    )

    # 3. 章节 - 问题篇
    gen.add_section(section_num="PART 01", title="发现问题", subtitle="行业现状与核心痛点")

    # 4. 问题/痛点
    gen.add_problem(
        title="行业痛点",
        description="企业每天产生海量数据，但缺乏有效的分析工具，导致关键商业洞察被埋没在数据海洋中。",
        stats=[
            {"value": "80%", "label": "企业数据从未被分析"},
            {"value": "$4.2B", "label": "因数据缺失年损失"},
            {"value": "3个月", "label": "传统分析平均周期"},
        ],
    )

    # 5. 章节 - 方案篇
    gen.add_section(section_num="PART 02", title="产品方案", subtitle="我们的解决方案与竞争优势")

    # 6. 解决方案
    gen.add_solution(
        title="我们的解决方案",
        subtitle="一站式AI分析平台，从数据到洞察只需三步",
        features=[
            {"icon": "AI", "title": "智能分析", "desc": "基于大语言模型，自动发现数据中的关键趋势和异常，无需编写SQL"},
            {"icon": "V", "title": "可视化看板", "desc": "拖拽式看板构建，50+专业图表类型，一键生成管理层报告"},
            {"icon": "S", "title": "实时协作", "desc": "团队实时共享分析结果，智能预警关键指标变化，移动端随时查看"},
        ],
    )

    # 7. 引用
    gen.add_quote(
        quote="DataAI让我们从月度报表的泥潭中解脱出来，现在任何人都能在几分钟内获取深度数据洞察。",
        author="李明 - ABC集团CTO",
        source="客户访谈 · 2026年3月",
        dark=True,
    )

    # 8. 图表 - 营收（全宽）
    gen.add_chart(
        title="收入增长",
        subtitle="年度营收趋势（万美元）",
        chart_path=f"{assets_dir}/bar_revenue.png",
        layout="full",
    )

    # 9. 图表 - 客户分布（左图右洞察）
    gen.add_chart(
        title="客户结构",
        chart_path=f"{assets_dir}/pie_segments.png",
        layout="left",
        insights=[
            {"title": "Enterprise 45%", "desc": "大客户贡献主要ARR，客单价$50K+"},
            {"title": "SMB 30%", "desc": "中小企业增速最快，季度增长35%"},
            {"title": "NRR 135%", "desc": "净收入留存率超130%，增购动力强"},
        ],
    )

    # 10. 核心数据
    gen.add_data(
        title="业务数据",
        subtitle="上线12个月的核心增长指标",
        metrics=[
            {"value": "12K+", "label": "企业用户", "change": "+280%"},
            {"value": "98.5%", "label": "客户留存率", "change": "+12%"},
            {"value": "$2.8M", "label": "ARR", "change": "+450%"},
            {"value": "< 3s", "label": "平均查询响应", "change": "-85%"},
        ],
        description="数据截至2026年Q1，年均复合增长率超过300%。",
    )

    # 11. 市场规模（漏斗图）
    gen.add_chart(
        title="市场规模",
        subtitle="TAM / SAM / SOM 分析",
        chart_path=f"{assets_dir}/funnel_market.png",
        layout="full",
    )

    # 12. 竞品对比
    gen.add_comparison(
        title="竞争优势",
        headers=["特性", "DataAI", "传统BI工具", "开源方案"],
        rows=[
            ["AI智能分析", [True, False, False]],
            ["实时数据处理", [True, False, True]],
            ["零代码操作", [True, False, False]],
            ["企业级安全", [True, True, False]],
            ["一键部署", [True, False, True]],
        ],
        highlight_col=1,
    )

    # 13. 团队
    gen.add_team(
        title="核心团队",
        members=[
            {"name": "张明", "role": "CEO", "bio": "10年数据行业经验，前大厂VP", "color": "#4A90D9"},
            {"name": "李芳", "role": "CTO", "bio": "AI博士，顶会论文20+", "color": "#7B68EE"},
            {"name": "王强", "role": "COO", "bio": "前咨询合伙人，运营专家", "color": "#20B2AA"},
            {"name": "赵婷", "role": "CMO", "bio": "品牌营销专家，增长黑客", "color": "#FF6B6B"},
        ],
    )

    # 14. 里程碑
    gen.add_timeline(
        title="发展里程碑",
        milestones=[
            {"date": "2025.Q1", "title": "项目启动", "desc": "核心团队组建"},
            {"date": "2025.Q3", "title": "产品上线", "desc": "MVP版本发布"},
            {"date": "2025.Q4", "title": "种子轮融资", "desc": "获得500万投资"},
            {"date": "2026.Q1", "title": "用户增长", "desc": "突破12000用户"},
            {"date": "2026.Q3", "title": "A轮融资", "desc": "目标3000万"},
        ],
    )

    # 15. 结尾
    gen.add_end(
        title="谢谢",
        subtitle="期待与您一起用数据驱动增长",
        contact={
            "email": "hello@dataai.com",
            "web": "www.dataai.com",
            "phone": "400-888-9999",
        },
    )

    gen.save("demo_full.pptx")


def demo_ai(topic="SmartHealth", industry="医疗健康", provider="template"):
    """AI模式：输入主题，自动生成完整PPT"""
    print(f"[AI] Generating pitch deck for: {topic} ({industry})")
    print(f"[AI] Provider: {provider}")

    gen = PitchDeckGenerator.from_ai(
        topic=topic,
        industry=industry,
        stage="seed",
        theme="sunset",
        provider=provider,
    )
    gen.save("demo_ai.pptx")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "manual"

    if mode == "ai":
        provider = sys.argv[2] if len(sys.argv) > 2 else "template"
        demo_ai(provider=provider)
    else:
        demo_manual()
