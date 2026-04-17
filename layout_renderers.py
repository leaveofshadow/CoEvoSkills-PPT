"""
族感知渲染层 - FamilyRenderer

将 DecorationStyle 参数转化为具体的 python-pptx 形状渲染。
每个 Layout 类将装饰性渲染委托给此类，内容文本保持不变。
"""

from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from pptx.oxml.ns import qn

from design_system import (
    DesignSystem, hex_to_rgb, lighten, darken,
    SLIDE_W, SLIDE_H,
)
from layouts import _add_text, _add_shape, _add_shadow, _set_bg, _set_gradient_bg


class FamilyRenderer:
    """根据模板族的 DecorationStyle 渲染装饰元素"""

    def __init__(self, slide, ds: DesignSystem, family):
        """
        Args:
            slide: python-pptx slide 对象
            ds: DesignSystem 实例
            family: TemplateFamily 实例
        """
        self.slide = slide
        self.ds = ds
        self.c = ds.colors
        self.t = ds.typography
        self.g = ds.grid
        self.s = ds.spacing
        self.family = family
        self.style = family.decoration

    # ── 背景 ────────────────────────────────────────

    def render_bg_cover(self):
        """渲染封面/结尾页背景"""
        st = self.style.bg_cover
        if st == "gradient":
            _set_gradient_bg(self.slide, self.c.bg_dark, darken(self.c.primary, 0.15))
        elif st == "solid":
            _set_bg(self.slide, self.c.bg_dark)
        elif st == "split":
            self._render_split_bg()
        elif st == "diagonal":
            self._render_diagonal_bg()
        else:
            _set_gradient_bg(self.slide, self.c.bg_dark, darken(self.c.primary, 0.15))

    def render_bg_content(self, is_dark_page=False):
        """渲染内容页背景"""
        st = self.style.bg_content
        if st == "dark" or is_dark_page:
            _set_bg(self.slide, self.c.bg_dark)
        elif st == "light":
            _set_bg(self.slide, self.c.bg_light)
        elif st == "alternating":
            _set_bg(self.slide, self.c.bg_light)
        else:
            _set_bg(self.slide, self.c.bg_light)

    def render_bg_section(self):
        """渲染 section 页背景"""
        st = self.style.bg_section
        if st == "gradient":
            _set_gradient_bg(self.slide, self.c.bg_dark, darken(self.c.primary, 0.15))
        elif st == "dark":
            _set_bg(self.slide, self.c.bg_dark)
        elif st == "accent_solid":
            _set_bg(self.slide, self.c.primary)
        else:
            _set_bg(self.slide, self.c.bg_dark)

    def _render_split_bg(self):
        """半色半暗分割背景"""
        # 左半色块
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            0, 0, SLIDE_W * 0.45, SLIDE_H,
            fill=self.c.primary,
        )
        # 右半暗色
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            SLIDE_W * 0.45, 0, SLIDE_W * 0.55, SLIDE_H,
            fill=self.c.bg_dark,
        )

    def _render_diagonal_bg(self):
        """对角线分割背景 (用三角形近似)"""
        _set_bg(self.slide, self.c.bg_dark)
        _add_shape(
            self.slide, MSO_SHAPE.RIGHT_TRIANGLE,
            0, SLIDE_H, SLIDE_W, SLIDE_H,
            fill=darken(self.c.primary, 0.1),
        )

    # ── 装饰形状 ────────────────────────────────────

    def render_accent_decorations(self, positions=None):
        """渲染装饰形状 (角落/边缘的几何装饰)"""
        positions = positions or self.style.accent_positions
        shape_type = self.style.accent_shape
        alpha = self.style.accent_alpha

        if shape_type == "none":
            return

        fill_color = lighten(self.c.accent, 1.0 - alpha)

        for pos in positions:
            x, y, w, h = self._deco_position(pos)
            shape_map = {
                "circle": MSO_SHAPE.OVAL,
                "hexagon": MSO_SHAPE.HEXAGON,
                "diamond": MSO_SHAPE.DIAMOND,
                "rectangle": MSO_SHAPE.RECTANGLE,
                "line": MSO_SHAPE.RECTANGLE,
            }
            st = shape_map.get(shape_type, MSO_SHAPE.OVAL)
            if shape_type == "line":
                _add_shape(self.slide, st, x, y, w, h, fill=fill_color)
            else:
                _add_shape(self.slide, st, x, y, w, h, fill=fill_color)

    def render_accent_decorations_for_section(self):
        """section 页专用装饰"""
        shape_type = self.style.accent_shape
        if shape_type == "none":
            return
        fill1 = lighten(self.c.bg_dark, 0.15)
        fill2 = lighten(self.c.accent, 0.7)
        shape_map = {
            "circle": MSO_SHAPE.OVAL,
            "hexagon": MSO_SHAPE.HEXAGON,
            "diamond": MSO_SHAPE.DIAMOND,
            "rectangle": MSO_SHAPE.RECTANGLE,
        }
        st = shape_map.get(shape_type, MSO_SHAPE.OVAL)
        _add_shape(self.slide, st, -1.5, -1.5, 4.0, 4.0, fill=fill1)
        _add_shape(self.slide, st, 11.0, 5.0, 3.5, 3.5, fill=fill2)

    def _deco_position(self, pos: str):
        """根据位置描述返回 (x, y, w, h)"""
        positions = {
            "top_right": (10.8, -1.2, 4.0, 4.0),
            "bottom_left": (-1.0, 5.8, 3.0, 3.0),
            "top_left": (-1.2, -1.2, 3.5, 3.5),
            "bottom_right": (11.0, 5.0, 3.5, 3.5),
            "left_edge": (-0.5, 1.0, 1.0, 5.5),
            "right_edge": (12.5, 1.0, 1.0, 5.5),
            "center_top": (4.0, -1.5, 5.0, 3.0),
        }
        return positions.get(pos, (10.8, -1.2, 4.0, 4.0))

    # ── 卡片 ────────────────────────────────────────

    def render_card(self, x, y, w, h, highlighted=False):
        """
        渲染一张卡片，返回 shape 对象。
        根据 card_style 决定圆角、阴影、边框。
        """
        st = self.style.card_style
        radius = self.style.card_radius

        if st == "rounded_shadow":
            shape = _add_shape(
                self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                x, y, w, h,
                fill=self.c.card_bg if not highlighted else lighten(self.c.accent, 0.85),
                radius=radius,
            )
            if self.style.card_shadow:
                _add_shadow(shape, blur=6, dist=2, alpha=10)

        elif st == "sharp_shadow":
            shape = _add_shape(
                self.slide, MSO_SHAPE.RECTANGLE,
                x, y, w, h,
                fill=self.c.card_bg if not highlighted else lighten(self.c.accent, 0.85),
            )
            if self.style.card_shadow:
                _add_shadow(shape, blur=12, dist=4, alpha=18)

        elif st == "flat":
            shape = _add_shape(
                self.slide, MSO_SHAPE.RECTANGLE,
                x, y, w, h,
                fill=self.c.card_bg if not highlighted else lighten(self.c.accent, 0.85),
            )

        elif st == "border_only":
            border_color = self.c.accent if self.style.card_border_color == "accent" else self.c.primary
            shape = _add_shape(
                self.slide, MSO_SHAPE.RECTANGLE,
                x, y, w, h,
                fill=self.c.bg_light,
                line=border_color, line_w=1.0,
            )

        elif st == "neon_border":
            shape = _add_shape(
                self.slide, MSO_SHAPE.RECTANGLE,
                x, y, w, h,
                fill=self.c.card_bg_dark if not highlighted else darken(self.c.accent, 0.3),
                line=self.c.accent, line_w=1.5,
            )
        else:
            shape = _add_shape(
                self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                x, y, w, h,
                fill=self.c.card_bg, radius=radius,
            )

        return shape

    def render_card_dark(self, x, y, w, h):
        """暗色系卡片 (用于 dark 背景页)"""
        st = self.style.card_style
        radius = self.style.card_radius

        if st == "border_only":
            return _add_shape(
                self.slide, MSO_SHAPE.RECTANGLE,
                x, y, w, h,
                fill=self.c.bg_dark,
                line=lighten(self.c.accent, 0.3), line_w=1.0,
            )
        elif st == "neon_border":
            return _add_shape(
                self.slide, MSO_SHAPE.RECTANGLE,
                x, y, w, h,
                fill=self.c.card_bg_dark,
                line=self.c.accent, line_w=1.5,
            )
        else:
            shape = _add_shape(
                self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                x, y, w, h,
                fill=self.c.card_bg_dark, radius=radius,
            )
            if self.style.card_shadow:
                _add_shadow(shape, blur=10, dist=3, alpha=15)
            return shape

    # ── 强调线 ──────────────────────────────────────

    def render_accent_bar(self, x, y, width=None, align="left"):
        """渲染强调线"""
        st = self.style.accent_bar
        w = width or self.style.accent_bar_length
        h = self.style.accent_bar_width

        if st == "none":
            return

        if st == "solid":
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, x, y, w, h, fill=self.c.accent)

        elif st == "gradient":
            # 用渐变色块近似 (实色+淡化右端)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, x, y, w, h, fill=self.c.accent)
            fade_w = w * 0.5
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, x + w - fade_w, y, fade_w, h,
                       fill=lighten(self.c.accent, 0.6))

        elif st == "thick_block":
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, x, y, w, h * 3, fill=self.c.accent)

        elif st == "dashed":
            # 用多个小色块模拟虚线
            dash_w = 0.15
            gap = 0.1
            cx = x
            while cx < x + w:
                seg_w = min(dash_w, x + w - cx)
                _add_shape(self.slide, MSO_SHAPE.RECTANGLE, cx, y, seg_w, h, fill=self.c.accent)
                cx += dash_w + gap

    # ── 标题块 ──────────────────────────────────────

    def render_title(self, text, x, y, width=10, dark=False):
        """
        渲染标题 + 装饰。
        返回标题下方的 y 坐标 (用于后续内容定位)。
        """
        deco = self.style.title_deco
        text_color = self.c.text_on_dark if dark else self.c.text_on_light

        # 标题文字
        _add_text(
            self.slide, x, y, width, 0.9, text,
            size=self.t.h1, color=text_color, bold=True,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )

        bar_y = y + 1.0

        if deco == "underline":
            self.render_accent_bar(x, bar_y)
            return bar_y + 0.3

        elif deco == "left_bar":
            _add_shape(
                self.slide, MSO_SHAPE.RECTANGLE,
                x - 0.15, y + 0.05, 0.08, 0.8,
                fill=self.c.accent,
            )
            return bar_y + 0.3

        elif deco == "dot_prefix":
            _add_shape(
                self.slide, MSO_SHAPE.OVAL,
                x - 0.35, y + 0.3, 0.2, 0.2,
                fill=self.c.accent,
            )
            return bar_y + 0.3

        else:  # "none"
            return y + 1.1

    # ── 图标容器 ────────────────────────────────────

    def render_icon(self, icon_text, cx, cy, size=0.7):
        """渲染图标及其容器形状"""
        st = self.style.icon_style

        if st == "none":
            _add_text(
                self.slide, cx - size / 2, cy, size, size, icon_text,
                size=22, color=self.c.accent, bold=True,
                align=1,  # CENTER
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )
            return

        if st == "circle_fill":
            _add_shape(self.slide, MSO_SHAPE.OVAL, cx - size / 2, cy, size, size, fill=self.c.accent)
        elif st == "square_fill":
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, cx - size / 2, cy, size, size, fill=self.c.accent)
        elif st == "outline":
            _add_shape(
                self.slide, MSO_SHAPE.OVAL, cx - size / 2, cy, size, size,
                line=self.c.accent, line_w=2,
            )

        _add_text(
            self.slide, cx - size / 2, cy + 0.08, size, size - 0.15, icon_text,
            size=22, color="#FFFFFF" if "fill" in st else self.c.accent, bold=True,
            align=1,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
        )
