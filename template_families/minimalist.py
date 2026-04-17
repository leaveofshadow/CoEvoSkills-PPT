"""
极简留白 — 纯色浅背景+仅边框卡片+无装饰+虚线强调
"""

from template_families import DecorationStyle, TemplateFamily, register_family

register_family(TemplateFamily(
    name="minimalist",
    display_name="极简留白",
    description="纯色浅背景+仅边框卡片+无多余装饰+虚线强调，干净克制",
    decoration=DecorationStyle(
        bg_cover="solid",
        bg_content="light",
        bg_section="dark",
        accent_shape="none",
        accent_positions=[],
        accent_alpha=0.0,
        card_style="border_only",
        card_radius=0.0,
        card_shadow=False,
        card_border=True,
        card_border_color="accent",
        accent_bar="dashed",
        accent_bar_width=0.04,
        accent_bar_length=2.0,
        title_deco="none",
        stat_style="big_number",
        icon_style="outline",
    ),
    compatible_themes=["minimal", "deep_ocean", "corporate", "forest"],
    fit_scenarios=["personal", "academic", "tech", "work_report"],
))
