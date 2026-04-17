"""
世界上最好的PPT排版引擎 - 设计系统
Design System: Colors, Typography, Spacing, Grid

基于黄金比例、瑞士国际主义排版、Apple Keynote极简主义三大设计哲学。
"""

from dataclasses import dataclass, field
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn


# ============================================================
# Slide Dimensions (16:9 Widescreen)
# ============================================================
SLIDE_W = 13.333
SLIDE_H = 7.5
SLIDE_WIDTH = Inches(SLIDE_W)
SLIDE_HEIGHT = Inches(SLIDE_H)


# ============================================================
# Color Utilities
# ============================================================

def hex_to_rgb(hex_color: str) -> RGBColor:
    """hex颜色转RGBColor"""
    h = hex_color.lstrip('#')
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def lighten(hex_color: str, amount: float = 0.3) -> str:
    """提亮颜色"""
    h = hex_color.lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = min(255, int(r + (255 - r) * amount))
    g = min(255, int(g + (255 - g) * amount))
    b = min(255, int(b + (255 - b) * amount))
    return f"#{r:02x}{g:02x}{b:02x}"


def darken(hex_color: str, amount: float = 0.3) -> str:
    """加深颜色"""
    h = hex_color.lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = max(0, int(r * (1 - amount)))
    g = max(0, int(g * (1 - amount)))
    b = max(0, int(b * (1 - amount)))
    return f"#{r:02x}{g:02x}{b:02x}"


# ============================================================
# Color Set
# ============================================================

@dataclass
class ColorSet:
    """完整色彩方案"""
    primary: str
    accent: str
    bg_light: str = "#FFFFFF"
    bg_dark: str = "#0B1420"
    text_on_light: str = "#1A1A2E"
    text_on_dark: str = "#FFFFFF"
    text_secondary: str = "#4A4A6A"
    text_muted: str = "#8888AA"
    card_bg: str = "#F5F5FA"
    card_bg_dark: str = "#152238"
    success: str = "#00C48C"
    warning: str = "#FFB020"
    error: str = "#FF4757"

    def rgb(self, name: str) -> RGBColor:
        return hex_to_rgb(getattr(self, name))

    @property
    def primary_light(self) -> str:
        return lighten(self.primary, 0.3)

    @property
    def primary_dark(self) -> str:
        return darken(self.primary, 0.3)

    @property
    def accent_light(self) -> str:
        return lighten(self.accent, 0.3)

    @property
    def accent_muted(self) -> str:
        return lighten(self.accent, 0.6)


# ============================================================
# Pre-built Palettes
# ============================================================

PALETTES = {
    "deep_ocean": ColorSet(
        primary="#1B2A4A",
        accent="#00D4AA",
    ),
    "sunset": ColorSet(
        primary="#2D1B69",
        accent="#FF6B35",
        bg_dark="#1A0F3E",
        card_bg_dark="#2A1B55",
        text_secondary="#6B5B8D",
    ),
    "forest": ColorSet(
        primary="#1B4332",
        accent="#D4A373",
        bg_dark="#0D2818",
        card_bg_dark="#1B3D2F",
        text_secondary="#5A7D6A",
    ),
    "corporate": ColorSet(
        primary="#1B365D",
        accent="#C4A35A",
        bg_dark="#0F1F38",
        card_bg_dark="#1A2E50",
        text_secondary="#5A7090",
    ),
    "minimal": ColorSet(
        primary="#2C2C2C",
        accent="#FF3366",
        bg_dark="#1A1A1A",
        card_bg_dark="#2C2C2C",
        text_secondary="#6C6C6C",
    ),
}


# ============================================================
# Typography
# ============================================================

@dataclass
class Typography:
    """字体系统 - 模块化字号比例"""
    font_cn: str = "微软雅黑"
    font_en: str = "Calibri"

    hero: int = 56        # 封面/结尾大标题
    h1: int = 40          # 页面标题
    h2: int = 28          # 二级标题
    h3: int = 22          # 卡片标题
    body: int = 16        # 正文
    body_lg: int = 18     # 强调正文
    stat: int = 48        # 大数字
    caption: int = 13     # 标注
    small: int = 11       # 小字

    line_title: float = 1.15
    line_body: float = 1.5
    line_stat: float = 1.0


# ============================================================
# Grid System
# ============================================================

@dataclass
class Grid:
    """12栏栅格系统 - 精确布局"""
    columns: int = 12
    margin_x: float = 0.75       # 英寸
    margin_y: float = 0.6
    gutter: float = 0.2

    @property
    def content_w(self) -> float:
        return SLIDE_W - 2 * self.margin_x

    @property
    def content_h(self) -> float:
        return SLIDE_H - 2 * self.margin_y

    @property
    def col_w(self) -> float:
        return (self.content_w - (self.columns - 1) * self.gutter) / self.columns

    def col_x(self, col: int) -> float:
        """第col栏(0-based)的x坐标"""
        return self.margin_x + col * (self.col_w + self.gutter)

    def span_w(self, span: int) -> float:
        """跨越span栏的宽度"""
        return span * self.col_w + (span - 1) * self.gutter

    def center_x(self, width: float) -> float:
        """水平居中x坐标"""
        return (SLIDE_W - width) / 2

    def center_y(self, height: float) -> float:
        """垂直居中y坐标"""
        return (SLIDE_H - height) / 2


# ============================================================
# Spacing Scale (Golden Ratio)
# ============================================================

@dataclass
class Spacing:
    """黄金比例间距系统"""
    base: float = 0.111    # ~8px
    phi: float = 1.618

    @property
    def xs(self) -> float: return self.base * 0.5
    @property
    def sm(self) -> float: return self.base
    @property
    def md(self) -> float: return round(self.base * self.phi, 3)
    @property
    def lg(self) -> float: return round(self.base * self.phi ** 2, 3)
    @property
    def xl(self) -> float: return round(self.base * self.phi ** 3, 3)
    @property
    def xxl(self) -> float: return round(self.base * self.phi ** 4, 3)
    @property
    def xxxl(self) -> float: return round(self.base * self.phi ** 5, 3)


# ============================================================
# Design System
# ============================================================

@dataclass
class DesignSystem:
    """完整设计系统"""
    colors: ColorSet
    typography: Typography = field(default_factory=Typography)
    grid: Grid = field(default_factory=Grid)
    spacing: Spacing = field(default_factory=Spacing)

    @staticmethod
    def create(theme: str = "deep_ocean", family=None) -> "DesignSystem":
        if theme not in PALETTES:
            raise ValueError(
                f"Unknown theme '{theme}'. "
                f"Available: {list(PALETTES.keys())}"
            )
        colors = PALETTES[theme]
        typo = Typography()
        grid = Grid()

        # 模板族覆盖 typography/grid
        if family is not None:
            from template_families import get_family
            fam = get_family(family) if isinstance(family, str) else family
            if fam.typography_overrides:
                typo = Typography(**fam.typography_overrides)
            if fam.grid_overrides:
                grid = Grid(**fam.grid_overrides)

        return DesignSystem(colors=colors, typography=typo, grid=grid)

    @staticmethod
    def themes() -> list:
        return list(PALETTES.keys())
