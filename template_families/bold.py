"""
大胆撞色 — 半色分割背景+重影卡片+大色块装饰+粗实线强调
"""

from template_families import DecorationStyle, TemplateFamily, register_family

register_family(TemplateFamily(
    name="bold",
    display_name="大胆撞色",
    description="半色分割背景+重影直角卡片+大色块装饰+粗强调线，视觉冲击力强",
    decoration=DecorationStyle(
        bg_cover="split",
        bg_content="light",
        bg_section="accent_solid",
        accent_shape="rectangle",
        accent_positions=["top_right", "bottom_left"],
        accent_alpha=0.20,
        card_style="sharp_shadow",
        card_radius=0.0,
        card_shadow=True,
        card_border=False,
        accent_bar="solid",
        accent_bar_width=0.08,
        accent_bar_length=2.0,
        title_deco="dot_prefix",
        stat_style="big_number",
        icon_style="circle_fill",
    ),
    compatible_themes=["sunset", "minimal", "deep_ocean", "forest"],
    fit_scenarios=["marketing", "training", "personal", "product"],
))
