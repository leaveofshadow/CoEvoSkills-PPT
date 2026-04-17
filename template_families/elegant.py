"""
优雅渐变 — 默认模板族，匹配现有渲染效果
"""

from template_families import DecorationStyle, TemplateFamily, register_family

register_family(TemplateFamily(
    name="elegant",
    display_name="优雅渐变",
    description="渐变背景+圆角卡片+透明圆装饰+细强调线，专业优雅",
    decoration=DecorationStyle(
        bg_cover="gradient",
        bg_content="light",
        bg_section="dark",
        accent_shape="circle",
        accent_positions=["top_right", "bottom_left"],
        accent_alpha=0.15,
        card_style="rounded_shadow",
        card_radius=0.06,
        card_shadow=True,
        card_border=False,
        accent_bar="solid",
        accent_bar_width=0.05,
        accent_bar_length=1.5,
        title_deco="underline",
        stat_style="big_number",
        icon_style="circle_fill",
    ),
    compatible_themes=["deep_ocean", "sunset", "forest", "corporate", "minimal"],
    fit_scenarios=["product", "company", "summary", "work_report", "business"],
))
