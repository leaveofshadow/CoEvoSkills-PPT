"""
科技感 — 深色背景+霓虹边框卡片+菱形装饰+渐变霓虹强调线
"""

from template_families import DecorationStyle, TemplateFamily, register_family

register_family(TemplateFamily(
    name="tech",
    display_name="科技感",
    description="深色背景+霓虹边框卡片+菱形装饰+渐变强调线，未来科技感",
    decoration=DecorationStyle(
        bg_cover="solid",
        bg_content="dark",
        bg_section="dark",
        accent_shape="diamond",
        accent_positions=["top_right", "bottom_left"],
        accent_alpha=0.10,
        card_style="neon_border",
        card_radius=0.0,
        card_shadow=False,
        card_border=True,
        card_border_color="accent",
        accent_bar="gradient",
        accent_bar_width=0.06,
        accent_bar_length=1.8,
        title_deco="underline",
        stat_style="big_number",
        icon_style="circle_fill",
    ),
    compatible_themes=["deep_ocean", "minimal", "sunset"],
    fit_scenarios=["tech", "product", "company"],
))
