"""
几何线条 — 对角分割背景+直角卡片+六边形装饰+粗色块强调线
"""

from template_families import DecorationStyle, TemplateFamily, register_family

register_family(TemplateFamily(
    name="geometric",
    display_name="几何线条",
    description="对角分割背景+直角边框卡片+六边形装饰+粗色块强调，理性严谨",
    decoration=DecorationStyle(
        bg_cover="diagonal",
        bg_content="light",
        bg_section="dark",
        accent_shape="hexagon",
        accent_positions=["top_right", "bottom_left"],
        accent_alpha=0.12,
        card_style="flat",
        card_radius=0.0,
        card_shadow=False,
        card_border=True,
        card_border_color="primary",
        accent_bar="thick_block",
        accent_bar_width=0.12,
        accent_bar_length=1.0,
        title_deco="left_bar",
        stat_style="big_number",
        icon_style="square_fill",
    ),
    compatible_themes=["deep_ocean", "minimal", "corporate", "forest"],
    fit_scenarios=["tech", "academic", "product", "work_report"],
))
