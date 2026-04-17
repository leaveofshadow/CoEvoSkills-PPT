"""
族感知渲染层 - FamilyRenderer

将 DecorationStyle 参数转化为具体的 python-pptx 形状渲染。
每个 Layout 类将装饰性渲染委托给此类，内容文本保持不变。
"""

from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from pptx.oxml.ns import qn

import math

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

    # ── 箭头连接器 ──────────────────────────────────

    def render_arrow_connector(self, x1, y1, x2, y2, color=None, width=0.08):
        """渲染两个点之间的箭头连接器"""
        color = color or self.c.accent
        # 水平箭头
        if abs(y2 - y1) < 0.1:
            arrow_w = x2 - x1
            arrow_h = width
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                       x1, y1 - arrow_h / 2, arrow_w, arrow_h, fill=color)
            # 箭头头部三角
            tri_size = width * 3
            _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                       x2 - tri_size, y1 - tri_size / 2, tri_size, tri_size, fill=color)
        else:
            # 垂直或对角线 — 用线段+三角
            line_w = width
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                       x1 - line_w / 2, y1, line_w, y2 - y1, fill=color)
            tri_size = width * 3
            _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                       x1 - tri_size / 2, y2 - tri_size, tri_size, tri_size, fill=color)

    def render_chevron_arrow(self, x, y, w=0.6, h=0.4, color=None):
        """渲染一个 V 形/箭头形状（流程图用）"""
        color = color or self.c.accent
        _add_shape(self.slide, MSO_SHAPE.CHEVRON,
                   x, y - h / 2, w, h, fill=color)

    # ── 迷你进度条 ──────────────────────────────────

    def render_progress_bar(self, x, y, w, h, pct, bar_color=None, bg_color=None):
        """
        渲染迷你进度条。
        pct: 0.0 ~ 1.0
        """
        bar_color = bar_color or self.c.accent
        bg_color = bg_color or darken(self.c.card_bg, 0.05)
        # 背景
        _add_shape(self.slide, MSO_SHAPE.RECTANGLE, x, y, w, h, fill=bg_color)
        # 前景
        fill_w = w * max(0, min(1, pct))
        if fill_w > 0.01:
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, x, y, fill_w, h, fill=bar_color)

    # ── 步骤卡片（流程图用）─────────────────────────

    def render_step_card(self, x, y, w, h, num, title, desc="",
                         is_first=False, is_last=False, dark=False):
        """
        渲染流程步骤卡片：序号圆圈 + 标题 + 描述
        返回 (card_shape, center_x, right_x) 供箭头定位
        """
        # 卡片背景
        if dark:
            self.render_card_dark(x, y, w, h)
        else:
            self.fr.render_card(x, y, w, h) if hasattr(self, 'fr') and self.fr else None
            # 直接渲染卡片
            st = self.style.card_style
            radius = self.style.card_radius
            if st == "rounded_shadow":
                shape = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                   x, y, w, h, fill=self.c.card_bg, radius=radius)
                if self.style.card_shadow:
                    _add_shadow(shape, blur=6, dist=2, alpha=10)
            elif st == "border_only":
                border_color = self.c.accent if self.style.card_border_color == "accent" else self.c.primary
                shape = _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                                   x, y, w, h, fill=self.c.bg_light,
                                   line=border_color, line_w=1.0)
            elif st == "neon_border":
                shape = _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                                   x, y, w, h, fill=self.c.card_bg_dark,
                                   line=self.c.accent, line_w=1.5)
            elif st == "sharp_shadow":
                shape = _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                                   x, y, w, h, fill=self.c.card_bg)
                if self.style.card_shadow:
                    _add_shadow(shape, blur=12, dist=4, alpha=18)
            else:
                shape = _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                                   x, y, w, h, fill=self.c.card_bg)

        # 序号圆圈
        circle_d = 0.45
        circle_x = x + (w - circle_d) / 2
        circle_y = y + 0.25
        _add_shape(self.slide, MSO_SHAPE.OVAL,
                   circle_x, circle_y, circle_d, circle_d, fill=self.c.accent)
        _add_text(self.slide, circle_x, circle_y + 0.05, circle_d, circle_d - 0.1,
                  str(num), size=14, color="#FFFFFF", bold=True,
                  align=1, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)

        # 标题
        _add_text(self.slide, x + 0.15, y + 0.85, w - 0.3, 0.5,
                  title, size=self.t.body, color=self.c.text_on_light, bold=True,
                  align=1, font_cn=self.t.font_cn, font_en=self.t.font_en)

        # 描述
        if desc:
            _add_text(self.slide, x + 0.1, y + 1.35, w - 0.2, 0.8,
                      desc, size=self.t.small, color=self.c.text_muted,
                      align=1, font_cn=self.t.font_cn, font_en=self.t.font_en,
                      line_mult=self.t.line_body)

        return (x + w / 2, x + w)

    # ── 漏斗层 ─────────────────────────────────────

    def render_funnel_layer(self, x, y, w, h, color, label="", value="", pct_text=""):
        """渲染漏斗的一层（居中矩形）"""
        # 居中矩形
        cx = SLIDE_W / 2
        rx = cx - w / 2
        shape = _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                           rx, y, w, h, fill=color)
        # 标签文字（白色）
        text_color = "#FFFFFF"
        _add_text(self.slide, rx + 0.2, y + 0.08, w * 0.55, h - 0.16,
                  label, size=self.t.body, color=text_color, bold=True,
                  font_cn=self.t.font_cn, font_en=self.t.font_en)
        # 数值（右侧）
        if value:
            _add_text(self.slide, rx + w * 0.55, y + 0.08, w * 0.4, h - 0.16,
                      value, size=self.t.body_lg, color=text_color, bold=True,
                      align=1, font_cn=self.t.font_cn, font_en=self.t.font_en)
        # 百分比标注（漏斗右侧）
        if pct_text:
            _add_text(self.slide, rx + w + 0.15, y + 0.08, 1.5, h - 0.16,
                      pct_text, size=self.t.small, color=self.c.accent, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en)
        return shape

    # ── 循环节点 ─────────────────────────────────────

    def render_cycle_node(self, cx, cy, radius, label, idx=0, dark=False):
        """渲染循环节点（圆形 + 文字）"""
        x = cx - radius
        y = cy - radius
        d = radius * 2
        fill = self.c.accent if idx == 0 else lighten(self.c.accent, 0.2 * idx)
        _add_shape(self.slide, MSO_SHAPE.OVAL, x, y, d, d, fill=fill)
        text_color = "#FFFFFF"
        _add_text(self.slide, x, y + 0.08, d, d - 0.16,
                  label, size=self.t.caption, color=text_color, bold=True,
                  align=1, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)

    def render_cycle_arrow(self, cx, cy, r, angle_start, angle_end, color=None):
        """渲染循环弧线箭头（用短线段近似弧线 + 箭头头部）"""
        color = color or self.c.accent
        segments = 12
        da = (angle_end - angle_start) / segments
        for i in range(segments):
            a1 = angle_start + i * da
            a2 = a1 + da
            x1 = cx + r * math.cos(a1)
            y1 = cy + r * math.sin(a1)
            x2 = cx + r * math.cos(a2)
            y2 = cy + r * math.sin(a2)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                       min(x1, x2), min(y1, y2),
                       max(abs(x2 - x1), 0.03), max(abs(y2 - y1), 0.03),
                       fill=color)
        # 箭头头部
        end_a = angle_end
        ex = cx + r * math.cos(end_a)
        ey = cy + r * math.sin(end_a)
        tri_s = 0.2
        _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                   ex - tri_s / 2, ey - tri_s / 2, tri_s, tri_s, fill=color)

    # ── 金字塔层 ─────────────────────────────────────

    def render_pyramid_level(self, x, y, w, h, color, label="", desc=""):
        """渲染金字塔的一层（梯形）"""
        shape = _add_shape(self.slide, MSO_SHAPE.TRAPEZOID,
                           x, y, w, h, fill=color)
        text_color = "#FFFFFF"
        if label:
            _add_text(self.slide, x + 0.2, y + 0.05, w - 0.4, h * 0.55,
                      label, size=self.t.body, color=text_color, bold=True,
                      align=1, font_cn=self.t.font_cn, font_en=self.t.font_en)
        if desc:
            _add_text(self.slide, x + 0.2, y + h * 0.45, w - 0.4, h * 0.5,
                      desc, size=self.t.small, color=lighten(text_color, 0.3),
                      align=1, font_cn=self.t.font_cn, font_en=self.t.font_en)
        return shape

    # ── 矩阵单元格 ─────────────────────────────────────

    def render_matrix_cell(self, x, y, w, h, title="", desc="",
                           bg_color=None, accent=False):
        """渲染矩阵的一个单元格"""
        bg = bg_color or self.c.card_bg
        if accent:
            shape = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                               x, y, w, h, fill=self.c.accent, radius=0.04)
            text_color = "#FFFFFF"
        else:
            shape = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                               x, y, w, h, fill=bg, radius=0.04)
            _add_shadow(shape, blur=4, dist=1, alpha=8)
            text_color = self.c.text_on_light

        if title:
            _add_text(self.slide, x + 0.15, y + 0.15, w - 0.3, 0.5,
                      title, size=self.t.body, color=text_color, bold=True,
                      align=1, font_cn=self.t.font_cn, font_en=self.t.font_en)
        if desc:
            _add_text(self.slide, x + 0.1, y + 0.6, w - 0.2, 0.6,
                      desc, size=self.t.small,
                      color=lighten(text_color, 0.3) if accent else self.c.text_muted,
                      align=1, font_cn=self.t.font_cn, font_en=self.t.font_en,
                      line_mult=self.t.line_body)
        return shape

    # ── 增强型指标卡片（带进度条）──────────────────

    def render_metric_card(self, x, y, w, h, value, label, change=""):
        """渲染带进度条的指标卡片"""
        self.render_card(x, y, w, h)
        # 数值
        _add_text(self.slide, x, y + 0.25, w, 0.8, value,
                  size=self.t.stat, color=self.c.accent, bold=True,
                  align=1, font_cn=self.t.font_cn, font_en=self.t.font_en,
                  line_mult=self.t.line_stat)
        # 标签
        _add_text(self.slide, x, y + 1.15, w, 0.4, label,
                  size=self.t.body, color=self.c.text_muted,
                  align=1, font_cn=self.t.font_cn, font_en=self.t.font_en)
        # 进度条
        bar_x = x + 0.2
        bar_w = w - 0.4
        bar_y = y + 1.65
        bar_h = 0.08
        # 解析百分比
        pct = 0.5
        if change:
            try:
                pct = min(1.0, abs(float(change.replace('+', '').replace('%', '').replace('x', ''))) / 200)
            except (ValueError, AttributeError):
                pct = 0.5
        self.render_progress_bar(bar_x, bar_y, bar_w, bar_h, pct)
        # 变化值
        if change:
            up = change.startswith("+") or change.startswith("^")
            ch_color = self.c.success if up else self.c.error
            arrow = "▲" if up else "▼"
            _add_text(self.slide, x, y + 1.85, w, 0.35,
                      f"{arrow} {change}", size=self.t.caption, color=ch_color, bold=True,
                      align=1, font_cn=self.t.font_cn, font_en=self.t.font_en)
