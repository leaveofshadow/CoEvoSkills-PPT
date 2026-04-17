"""
世界上最好的PPT排版引擎 - 生成器
PitchDeckGenerator: 链式API + AI自动生成
"""

from pptx import Presentation

from design_system import DesignSystem, SLIDE_WIDTH, SLIDE_HEIGHT
from layouts import (
    CoverLayout, ProblemLayout, SolutionLayout,
    DataLayout, EndLayout, TeamLayout, TimelineLayout,
    ComparisonLayout, QuoteLayout, SectionLayout,
    ChartLayout, ImageHeroLayout,
    ProcessLayout, FunnelLayout, CycleLayout,
    PyramidLayout, MatrixLayout,
)


class PitchDeckGenerator:
    """
    路演PPT生成器

    手动模式:
        gen = PitchDeckGenerator(theme="deep_ocean")
        gen.add_cover(title="...", subtitle="...")
        gen.save("output.pptx")

    AI模式:
        gen = PitchDeckGenerator.from_ai("MyProduct", industry="SaaS")
        gen.save("output.pptx")
    """

    def __init__(self, theme: str = "deep_ocean", title: str = "Pitch Deck",
                 family: str = None):
        self.ds = DesignSystem.create(theme, family=family)
        self.family = family
        self.prs = Presentation()
        self.prs.slide_width = SLIDE_WIDTH
        self.prs.slide_height = SLIDE_HEIGHT
        self._blank = self.prs.slide_layouts[6]
        self._title_meta = title

    @staticmethod
    def from_ai(topic: str, industry: str = "", stage: str = "seed",
                theme: str = "deep_ocean",
                provider: str = "template", api_key: str = None,
                model: str = None) -> "PitchDeckGenerator":
        """用AI生成完整路演PPT"""
        from ai_content import create_generator
        gen_engine = create_generator(provider, api_key, model)
        content = gen_engine.generate_pitch(topic, industry, stage)

        gen = PitchDeckGenerator(theme=theme, title=topic)
        gen._apply_content(content)
        return gen

    def _apply_content(self, content: dict):
        """将AI生成的内容应用到PPT"""
        # 封面
        if "cover" in content:
            c = content["cover"]
            self.add_cover(
                title=c.get("title", ""),
                subtitle=c.get("subtitle", ""),
                tagline=c.get("tagline", ""),
                date=c.get("date", ""),
            )

        # 问题
        if "problem" in content:
            c = content["problem"]
            self.add_problem(
                title=c.get("title", "问题"),
                description=c.get("description", ""),
                stats=c.get("stats", []),
            )

        # 解决方案
        if "solution" in content:
            c = content["solution"]
            self.add_solution(
                title=c.get("title", "解决方案"),
                subtitle=c.get("subtitle", ""),
                features=c.get("features", []),
            )

        # 引用
        if "quote" in content:
            c = content["quote"]
            self.add_quote(
                quote=c.get("quote", ""),
                author=c.get("author", ""),
                source=c.get("source", ""),
                dark=True,
            )

        # 数据
        if "data" in content:
            c = content["data"]
            self.add_data(
                title=c.get("title", "核心数据"),
                subtitle=c.get("subtitle", ""),
                metrics=c.get("metrics", []),
                description=c.get("description", ""),
            )

        # 竞品对比
        if "competition" in content:
            c = content["competition"]
            self.add_comparison(
                title=c.get("title", "竞争优势"),
                headers=c.get("headers", []),
                rows=c.get("rows", []),
                highlight_col=1,
            )

        # 团队
        if "team" in content:
            c = content["team"]
            self.add_team(
                title=c.get("title", "核心团队"),
                members=c.get("members", []),
            )

        # 时间线
        if "timeline" in content:
            c = content["timeline"]
            self.add_timeline(
                title=c.get("title", "发展里程碑"),
                milestones=c.get("milestones", []),
            )

        # 结尾
        if "end" in content:
            c = content["end"]
            self.add_end(
                title=c.get("title", "谢谢"),
                subtitle=c.get("subtitle", ""),
                contact=c.get("contact", {}),
            )

    def _slide(self):
        return self.prs.slides.add_slide(self._blank)

    # ================================================================
    # 布局方法（链式调用）
    # ================================================================

    def add_cover(self, title="", subtitle="", tagline="", date=""):
        slide = self._slide()
        CoverLayout(slide, self.ds, family=self.family).render(
            title=title or self._title_meta,
            subtitle=subtitle, tagline=tagline, date=date,
        )
        return self

    def add_problem(self, title="问题", description="", stats=None):
        slide = self._slide()
        ProblemLayout(slide, self.ds, family=self.family).render(
            title=title, description=description,
            stats=stats or [],
        )
        return self

    def add_solution(self, title="解决方案", subtitle="", features=None):
        slide = self._slide()
        SolutionLayout(slide, self.ds, family=self.family).render(
            title=title, subtitle=subtitle,
            features=features or [],
        )
        return self

    def add_data(self, title="核心数据", subtitle="", metrics=None,
                 description=""):
        slide = self._slide()
        DataLayout(slide, self.ds, family=self.family).render(
            title=title, subtitle=subtitle,
            metrics=metrics or [], description=description,
        )
        return self

    def add_team(self, title="核心团队", members=None):
        slide = self._slide()
        TeamLayout(slide, self.ds, family=self.family).render(
            title=title, members=members or [],
        )
        return self

    def add_timeline(self, title="发展里程碑", milestones=None):
        slide = self._slide()
        TimelineLayout(slide, self.ds, family=self.family).render(
            title=title, milestones=milestones or [],
        )
        return self

    def add_comparison(self, title="竞争优势", headers=None, rows=None,
                       highlight_col=1):
        slide = self._slide()
        ComparisonLayout(slide, self.ds, family=self.family).render(
            title=title, headers=headers or [], rows=rows or [],
            highlight_col=highlight_col,
        )
        return self

    def add_quote(self, quote="", author="", source="", dark=False):
        slide = self._slide()
        QuoteLayout(slide, self.ds, family=self.family).render(
            quote=quote, author=author, source=source, dark=dark,
        )
        return self

    def add_section(self, section_num="", title="", subtitle=""):
        slide = self._slide()
        SectionLayout(slide, self.ds, family=self.family).render(
            section_num=section_num, title=title, subtitle=subtitle,
        )
        return self

    def add_chart(self, title="", chart_path="", subtitle="",
                  insights=None, layout="full"):
        slide = self._slide()
        ChartLayout(slide, self.ds, family=self.family).render(
            title=title, chart_path=chart_path, subtitle=subtitle,
            insights=insights, layout=layout,
        )
        return self

    def add_image_hero(self, title="", subtitle="", image_path="",
                       dark_overlay=True, overlay_alpha=0.45):
        slide = self._slide()
        ImageHeroLayout(slide, self.ds, family=self.family).render(
            title=title, subtitle=subtitle, image_path=image_path,
            dark_overlay=dark_overlay, overlay_alpha=overlay_alpha,
        )
        return self

    def add_end(self, title="谢谢", subtitle="", contact=None):
        slide = self._slide()
        EndLayout(slide, self.ds, family=self.family).render(
            title=title, subtitle=subtitle,
            contact=contact or {},
        )
        return self

    def add_process(self, title="工作流程", steps=None):
        slide = self._slide()
        ProcessLayout(slide, self.ds, family=self.family).render(
            title=title, steps=steps or [],
        )
        return self

    def add_funnel(self, title="转化漏斗", stages=None):
        slide = self._slide()
        FunnelLayout(slide, self.ds, family=self.family).render(
            title=title, stages=stages or [],
        )
        return self

    def add_cycle(self, title="飞轮效应", center="", items=None):
        slide = self._slide()
        CycleLayout(slide, self.ds, family=self.family).render(
            title=title, center=center, items=items or [],
        )
        return self

    def add_pyramid(self, title="能力层级", levels=None):
        slide = self._slide()
        PyramidLayout(slide, self.ds, family=self.family).render(
            title=title, levels=levels or [],
        )
        return self

    def add_matrix(self, title="优先级矩阵", x_axis="", y_axis="", cells=None):
        slide = self._slide()
        MatrixLayout(slide, self.ds, family=self.family).render(
            title=title, x_axis=x_axis, y_axis=y_axis, cells=cells or [],
        )
        return self

    # ================================================================
    # 组合 API (PageTemplate × Component × Style)
    # ================================================================

    def add_composed(self, template="full", regions=None, style=None):
        """
        用 PageTemplate + Component + Style 组合渲染一页。

        Args:
            template: PageTemplate 名称 ("full", "2col", "sidebar", "hero_grid", "dashboard_4")
            regions: {区域名: {"component": "组件名", "style": {...}, "data": {...}}}
            style: 页面级 StyleOverride dict (可选)

        Returns:
            self (支持链式调用)

        示例:
            gen.add_composed(
                template="2col",
                regions={
                    "left": {"component": "metric_cards", "data": {"metrics": [...]}},
                    "right": {"component": "stat_cards", "data": {"stats": [...]}}
                }
            )
        """
        import components  # 触发组件注册
        from page_templates import get_template
        from composition import CompositionEngine, StyleOverride

        slide = self._slide()

        # 设置页面背景
        if style and style.get("bg_color"):
            from render_helpers import set_bg
            set_bg(slide, style["bg_color"])

        # FamilyRenderer
        fr = None
        if self.family:
            from template_families import get_family
            from layout_renderers import FamilyRenderer
            fam = get_family(self.family) if isinstance(self.family, str) else self.family
            fr = FamilyRenderer(slide, self.ds, fam)

        tmpl = get_template(template)
        engine = CompositionEngine()
        engine.render(slide, self.ds, fr, tmpl, regions or {})
        return self

    # ================================================================
    # 输出
    # ================================================================

    def save(self, path: str = "output.pptx"):
        self.prs.save(path)
        print(f"[OK] PPT saved: {path} ({len(self.prs.slides)} slides)")

    @staticmethod
    def themes():
        return DesignSystem.themes()
