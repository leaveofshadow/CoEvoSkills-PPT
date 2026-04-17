"""
模板族系统 - Template Family Registry

每种模板族定义独立的视觉风格：背景、卡片、装饰、强调线、标题样式等。
注册表管理所有族，支持按名称/场景查询。
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class DecorationStyle:
    """视觉风格参数 — 决定 Layout 渲染时的装饰效果"""

    # 背景风格
    bg_cover: str = "gradient"          # gradient | solid | split | diagonal | radial
    bg_content: str = "light"           # light | dark | alternating
    bg_section: str = "dark"            # dark | gradient | accent_solid

    # 装饰形状
    accent_shape: str = "circle"        # circle | hexagon | diamond | line | rectangle | none
    accent_positions: List[str] = field(default_factory=lambda: ["top_right", "bottom_left"])
    accent_alpha: float = 0.15          # 装饰透明度 (0-1)

    # 卡片风格
    card_style: str = "rounded_shadow"  # rounded_shadow | flat | border_only | sharp_shadow | neon_border
    card_radius: float = 0.06           # 圆角半径
    card_shadow: bool = True
    card_border: bool = False
    card_border_color: str = "accent"   # accent | primary | muted

    # 强调线风格
    accent_bar: str = "solid"           # solid | gradient | thick_block | dashed | none
    accent_bar_width: float = 0.05      # 线条粗细
    accent_bar_length: float = 1.5      # 线条长度

    # 标题装饰
    title_deco: str = "underline"       # underline | left_bar | dot_prefix | none

    # 指标展示
    stat_style: str = "big_number"      # big_number | horizontal_bar | card_centered

    # 图标容器
    icon_style: str = "circle_fill"     # circle_fill | square_fill | outline | none


@dataclass
class TemplateFamily:
    """模板族 — 一套完整的视觉风格定义"""
    name: str
    display_name: str
    description: str
    decoration: DecorationStyle
    compatible_themes: List[str] = field(default_factory=lambda: ["deep_ocean"])
    fit_scenarios: List[str] = field(default_factory=list)
    typography_overrides: Dict = field(default_factory=dict)
    grid_overrides: Dict = field(default_factory=dict)


# ── 注册表 ──────────────────────────────────────────

FAMILIES: Dict[str, TemplateFamily] = {}


def register_family(family: TemplateFamily):
    """注册一个模板族"""
    FAMILIES[family.name] = family


def get_family(name: str) -> TemplateFamily:
    """获取模板族，不存在则返回 default (elegant)"""
    return FAMILIES.get(name, FAMILIES.get("elegant"))


def list_families() -> List[str]:
    """列出所有已注册的模板族名"""
    return list(FAMILIES.keys())


def get_family_for_scenario(scenario: str) -> str:
    """根据场景匹配推荐族名"""
    best = None
    best_count = -1
    for name, fam in FAMILIES.items():
        if scenario in fam.fit_scenarios:
            count = fam.fit_scenarios.index(scenario)  # 越靠前越推荐
            if best is None or count < best_count:
                best = name
                best_count = count
    return best or "elegant"


# ── 导入所有族模块 (触发注册) ──────────────────────
from template_families import elegant, geometric, bold, minimalist, tech  # noqa: E402, F401
