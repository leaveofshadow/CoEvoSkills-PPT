"""
PPT排版引擎 - 布局系统 (族感知版)
12 Layouts: Cover, Problem, Solution, Data, End, Team, Timeline,
           Comparison, Quote, Section, Chart, ImageHero

每个布局将装饰性渲染委托给 FamilyRenderer，内容定位保持不变。
"""

from design_system import (
    DesignSystem, hex_to_rgb, lighten, darken,
    SLIDE_W, SLIDE_H,
)
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn

from render_helpers import (
    add_text as _add_text,
    add_shape as _add_shape,
    add_shadow as _add_shadow,
    set_bg as _set_bg,
    set_gradient_bg as _set_gradient_bg,
    set_vertical_center as _set_vertical_center,
)


# ============================================================
# Layout Helpers
# ============================================================


# ============================================================
# Base Layout
# ============================================================

class BaseLayout:
    """布局基类 — 支持模板族"""
    def __init__(self, slide, ds: DesignSystem, family=None):
        self.slide = slide
        self.ds = ds
        self.c = ds.colors
        self.t = ds.typography
        self.g = ds.grid
        self.s = ds.spacing
        self.family = family
        self.fr = None
        if family is not None:
            from template_families import get_family
            from layout_renderers import FamilyRenderer
            fam = get_family(family) if isinstance(family, str) else family
            self.fr = FamilyRenderer(slide, ds, fam)


# ============================================================
# 1. Cover Layout
# ============================================================

class CoverLayout(BaseLayout):
    def render(self, title="Pitch Deck", subtitle="", tagline="", date=""):
        if self.fr:
            self.fr.render_bg_cover()
            self.fr.render_accent_decorations()
        else:
            _set_gradient_bg(self.slide, self.c.bg_dark, darken(self.c.primary, 0.15))
            _add_shape(self.slide, MSO_SHAPE.OVAL, 10.8, -1.2, 4.0, 4.0, fill=self.c.accent_muted)
            _add_shape(self.slide, MSO_SHAPE.OVAL, -1.0, 5.8, 3.0, 3.0, fill=lighten(self.c.accent, 0.7))

        tw = 10.0
        _add_text(self.slide, self.g.center_x(tw), 2.2, tw, 1.5, title,
                  size=self.t.hero, color=self.c.text_on_dark, bold=True,
                  align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                  line_mult=self.t.line_title)

        lw = 2.0
        if self.fr:
            self.fr.render_accent_bar(self.g.center_x(lw), 3.95, lw)
        else:
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.center_x(lw), 3.95, lw, 0.06, fill=self.c.accent)

        if subtitle:
            sw = 9.0
            _add_text(self.slide, self.g.center_x(sw), 4.35, sw, 0.8, subtitle,
                      size=self.t.h3, color=lighten(self.c.text_on_dark, 0.2),
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                      line_mult=self.t.line_body)
        if tagline:
            tgw = 8.0
            _add_text(self.slide, self.g.center_x(tgw), 5.3, tgw, 0.6, tagline,
                      size=self.t.body, color=self.c.text_muted,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
        if date:
            dw = 4.0
            _add_text(self.slide, self.g.center_x(dw), 6.4, dw, 0.5, date,
                      size=self.t.caption, color=self.c.text_muted,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)


# ============================================================
# 2. Problem Layout
# ============================================================

class ProblemLayout(BaseLayout):
    def render(self, title="问题", description="", stats=None):
        stats = stats or []
        if self.fr:
            self.fr.render_bg_content(is_dark_page=True)
        else:
            _set_bg(self.slide, self.c.bg_dark)

        _add_shape(self.slide, MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, 0.05, fill=self.c.accent)

        _add_text(self.slide, self.g.margin_x, 0.5, 10, 0.9, title,
                  size=self.t.h1, color=self.c.text_on_dark, bold=True,
                  font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)

        if self.fr:
            self.fr.render_accent_bar(self.g.margin_x, 1.4)
        else:
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.4, 1.5, 0.05, fill=self.c.accent)

        n = len(stats)
        if n > 0:
            total_w = self.g.content_w
            card_gap = self.s.lg
            card_w = (total_w - (n - 1) * card_gap) / n
            card_h = 2.5
            start_y = 2.0
            for i, stat in enumerate(stats):
                cx = self.g.margin_x + i * (card_w + card_gap)
                cy = start_y
                if self.fr:
                    self.fr.render_card_dark(cx, cy, card_w, card_h)
                else:
                    card = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                      cx, cy, card_w, card_h, fill=self.c.card_bg_dark, radius=0.08)
                    _add_shadow(card, blur=10, dist=3, alpha=15)
                _add_text(self.slide, cx, cy + 0.35, card_w, 1.2,
                          stat.get("value", ""), size=self.t.stat, color=self.c.accent, bold=True,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                          line_mult=self.t.line_stat)
                _add_text(self.slide, cx, cy + 1.6, card_w, 0.6,
                          stat.get("label", ""), size=self.t.body,
                          color=lighten(self.c.text_on_dark, 0.3),
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
                # 卡片底部微型进度条
                bar_x = cx + 0.2
                bar_w = card_w - 0.4
                bar_y = cy + 2.25
                bar_h = 0.06
                _add_shape(self.slide, MSO_SHAPE.RECTANGLE, bar_x, bar_y, bar_w, bar_h,
                           fill=lighten(self.c.accent, 0.7))
                _add_shape(self.slide, MSO_SHAPE.RECTANGLE, bar_x, bar_y, bar_w * 0.7, bar_h,
                           fill=self.c.accent)

                # 卡片之间的连接符（▲符号）
                if i < n - 1:
                    connector_x = cx + card_w + card_gap * 0.15
                    connector_y = cy + card_h / 2 - 0.15
                    _add_text(self.slide, connector_x, connector_y, card_gap * 0.7, 0.3,
                              "›", size=20, color=lighten(self.c.accent, 0.5), bold=True,
                              align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                              line_mult=1.0)
        if description:
            # 带图标前缀的描述
            _add_text(self.slide, self.g.margin_x, 5.0, 0.5, 0.4, "⚠",
                      size=16, color=self.c.accent,
                      font_cn=self.t.font_cn, font_en=self.t.font_en)
            _add_text(self.slide, self.g.margin_x + 0.45, 5.0, self.g.content_w - 0.45, 1.4, description,
                      size=self.t.body, color=lighten(self.c.text_on_dark, 0.3),
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_body)


# ============================================================
# 3. Solution Layout
# ============================================================

class SolutionLayout(BaseLayout):
    def render(self, title="解决方案", subtitle="", features=None):
        features = features or []
        if self.fr:
            self.fr.render_bg_content()
            next_y = self.fr.render_title(title, self.g.margin_x, 0.5)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.5, 10, 0.9, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.4, 1.5, 0.05, fill=self.c.accent)
            next_y = 1.7

        if subtitle:
            _add_text(self.slide, self.g.margin_x, next_y, self.g.content_w, 0.6, subtitle,
                      size=self.t.body_lg, color=self.c.text_secondary,
                      font_cn=self.t.font_cn, font_en=self.t.font_en)

        n = len(features)
        if n > 0:
            card_gap = self.s.xl
            arrow_gap = 0.35
            card_w = min(3.5, (self.g.content_w - (n - 1) * (card_gap + arrow_gap)) / n)
            card_h = 3.8
            cards_total_w = n * card_w + (n - 1) * (card_gap + arrow_gap)
            start_x = self.g.center_x(cards_total_w)
            start_y = 2.5
            for i, feat in enumerate(features):
                fx = start_x + i * (card_w + card_gap + arrow_gap)
                fy = start_y
                if self.fr:
                    self.fr.render_card(fx, fy, card_w, card_h)
                else:
                    card = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                      fx, fy, card_w, card_h, fill=self.c.card_bg, radius=0.06)
                    _add_shadow(card, blur=8, dist=3, alpha=12)

                icon_d = 0.7
                icon_x = fx + (card_w - icon_d) / 2
                icon_y = fy + 0.4
                if self.fr:
                    self.fr.render_icon(feat.get("icon", ""), icon_x + icon_d / 2, icon_y, icon_d)
                else:
                    _add_shape(self.slide, MSO_SHAPE.OVAL, icon_x, icon_y, icon_d, icon_d, fill=self.c.accent)
                    _add_text(self.slide, icon_x, icon_y + 0.08, icon_d, icon_d - 0.15,
                              feat.get("icon", ""), size=22, color="#FFFFFF", bold=True,
                              align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)

                _add_text(self.slide, fx + 0.25, fy + 1.3, card_w - 0.5, 0.6,
                          feat.get("title", ""), size=self.t.h3, color=self.c.text_on_light, bold=True,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
                _add_text(self.slide, fx + 0.25, fy + 2.0, card_w - 0.5, 1.5,
                          feat.get("desc", ""), size=self.t.body, color=self.c.text_muted,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                          line_mult=self.t.line_body)

                # 卡片之间箭头连接器
                if i < n - 1:
                    ax = fx + card_w + 0.05
                    ay = fy + card_h / 2
                    if self.fr:
                        self.fr.render_chevron_arrow(ax, ay, arrow_gap - 0.05, 0.35,
                                                     color=lighten(self.c.accent, 0.4))
                    else:
                        _add_shape(self.slide, MSO_SHAPE.CHEVRON,
                                   ax, ay - 0.175, arrow_gap - 0.05, 0.35,
                                   fill=lighten(self.c.accent, 0.4))

            # 底部流程线
            if n >= 2:
                flow_y = start_y + card_h + 0.25
                _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                           start_x, flow_y, cards_total_w, 0.04,
                           fill=lighten(self.c.accent, 0.3))
                _add_shape(self.slide, MSO_SHAPE.OVAL,
                           start_x - 0.06, flow_y - 0.04, 0.12, 0.12, fill=self.c.accent)
                _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                           start_x + cards_total_w - 0.01, flow_y - 0.08, 0.16, 0.16, fill=self.c.accent)


# ============================================================
# 4. Data Layout
# ============================================================

class DataLayout(BaseLayout):
    def render(self, title="核心数据", subtitle="", metrics=None, description=""):
        metrics = metrics or []
        if self.fr:
            self.fr.render_bg_content()
            next_y = self.fr.render_title(title, self.g.margin_x, 0.5)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.5, 10, 0.9, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.4, 1.5, 0.05, fill=self.c.accent)
            next_y = 1.7

        if subtitle:
            _add_text(self.slide, self.g.margin_x, next_y, self.g.content_w, 0.5, subtitle,
                      size=self.t.body_lg, color=self.c.text_secondary,
                      font_cn=self.t.font_cn, font_en=self.t.font_en)

        n = len(metrics)
        if n > 0:
            card_gap = self.s.lg
            card_w = (self.g.content_w - (n - 1) * card_gap) / n
            card_h = 2.8
            start_y = 2.5
            for i, m in enumerate(metrics):
                mx = self.g.margin_x + i * (card_w + card_gap)
                my = start_y
                if self.fr:
                    self.fr.render_card(mx, my, card_w, card_h)
                else:
                    card = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                      mx, my, card_w, card_h, fill=self.c.card_bg, radius=0.06)
                    _add_shadow(card, blur=6, dist=2, alpha=10)
                _add_text(self.slide, mx, my + 0.25, card_w, 1.0, m.get("value", ""),
                          size=self.t.stat, color=self.c.accent, bold=True,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                          line_mult=self.t.line_stat)
                _add_text(self.slide, mx, my + 1.3, card_w, 0.5, m.get("label", ""),
                          size=self.t.body, color=self.c.text_muted,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
                # 迷你进度条
                bar_x = mx + 0.2
                bar_w = card_w - 0.4
                bar_y = my + 1.9
                bar_h = 0.07
                _add_shape(self.slide, MSO_SHAPE.RECTANGLE, bar_x, bar_y, bar_w, bar_h,
                           fill=lighten(self.c.accent, 0.8))
                # 进度条前景（根据 change 计算百分比）
                pct = 0.5
                change = m.get("change", "")
                if change:
                    try:
                        pct = min(1.0, abs(float(change.replace('+', '').replace('%', '').replace('x', ''))) / 200)
                    except (ValueError, AttributeError):
                        pct = 0.5
                _add_shape(self.slide, MSO_SHAPE.RECTANGLE, bar_x, bar_y, bar_w * max(0.1, pct), bar_h,
                           fill=self.c.accent)
                # 变化值带方向三角
                if change:
                    up = change.startswith("+") or change.startswith("^")
                    ch_color = self.c.success if up else self.c.error
                    arrow_sym = "▲" if up else "▼"
                    _add_text(self.slide, mx, my + 2.15, card_w, 0.35,
                              f"{arrow_sym} {change}", size=self.t.caption, color=ch_color, bold=True,
                              align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)

                # 卡片顶部小装饰线
                _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                           mx + 0.3, my + 0.08, card_w - 0.6, 0.04, fill=self.c.accent)
        if description:
            _add_text(self.slide, self.g.margin_x, 5.6, self.g.content_w, 0.8, description,
                      size=self.t.body, color=self.c.text_secondary,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_body)


# ============================================================
# 5. End Layout
# ============================================================

class EndLayout(BaseLayout):
    def render(self, title="谢谢", subtitle="", contact=None):
        contact = contact or {}
        if self.fr:
            self.fr.render_bg_cover()
            self.fr.render_accent_decorations()
        else:
            _set_gradient_bg(self.slide, self.c.bg_dark, darken(self.c.primary, 0.15))
            _add_shape(self.slide, MSO_SHAPE.OVAL, 11.5, 4.8, 3.5, 3.5, fill=self.c.accent_muted)

        tw = 10.0
        _add_text(self.slide, self.g.center_x(tw), 1.8, tw, 1.5, title,
                  size=self.t.hero, color=self.c.text_on_dark, bold=True,
                  align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                  line_mult=self.t.line_title)

        lw = 2.0
        if self.fr:
            self.fr.render_accent_bar(self.g.center_x(lw), 3.5, lw)
        else:
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.center_x(lw), 3.5, lw, 0.06, fill=self.c.accent)

        if subtitle:
            sw = 8.0
            _add_text(self.slide, self.g.center_x(sw), 3.85, sw, 0.6, subtitle,
                      size=self.t.h3, color=lighten(self.c.text_on_dark, 0.3),
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)

        label_map = {"email": "Email", "web": "Web", "phone": "Tel", "wechat": "WeChat"}
        if contact:
            cy = 4.8
            cw = 6.0
            cx = self.g.center_x(cw)
            for key, value in contact.items():
                label = label_map.get(key, key)
                _add_text(self.slide, cx, cy, cw, 0.4, f"{label}:  {value}",
                          size=self.t.body, color=lighten(self.c.text_on_dark, 0.3),
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
                cy += 0.42


# ============================================================
# 6. Team Layout
# ============================================================

class TeamLayout(BaseLayout):
    def render(self, title="核心团队", members=None):
        members = members or []
        if self.fr:
            self.fr.render_bg_content()
            self.fr.render_title(title, self.g.margin_x, 0.5)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.5, 10, 0.9, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.4, 1.5, 0.05, fill=self.c.accent)

        n = len(members)
        if n == 0:
            return
        cols = min(n, 4)
        rows_count = (n + cols - 1) // cols
        card_gap_x = self.s.xl
        card_gap_y = self.s.lg
        card_w = min(2.8, (self.g.content_w - (cols - 1) * card_gap_x) / cols)
        card_h = min(3.2, (self.g.content_h - 1.5 - (rows_count - 1) * card_gap_y) / rows_count)
        cards_total_w = cols * card_w + (cols - 1) * card_gap_x
        start_x = self.g.center_x(cards_total_w)
        start_y = 1.8
        for i, member in enumerate(members):
            row, col = divmod(i, cols)
            mx = start_x + col * (card_w + card_gap_x)
            my = start_y + row * (card_h + card_gap_y)
            if self.fr:
                self.fr.render_card(mx, my, card_w, card_h)
            else:
                card = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                  mx, my, card_w, card_h, fill=self.c.card_bg, radius=0.06)
                _add_shadow(card, blur=6, dist=2, alpha=10)

            avatar_d = min(0.9, card_w * 0.3)
            avatar_x = mx + (card_w - avatar_d) / 2
            avatar_y = my + 0.3
            avatar_color = member.get("color", self.c.accent)
            _add_shape(self.slide, MSO_SHAPE.OVAL, avatar_x, avatar_y, avatar_d, avatar_d, fill=avatar_color)
            name = member.get("name", "")
            _add_text(self.slide, avatar_x, avatar_y + 0.12, avatar_d, avatar_d - 0.25,
                      name[:1] if name else "?", size=24, color="#FFFFFF", bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)
            _add_text(self.slide, mx + 0.15, my + 1.35, card_w - 0.3, 0.45, name,
                      size=self.t.h3, color=self.c.text_on_light, bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            _add_text(self.slide, mx + 0.15, my + 1.8, card_w - 0.3, 0.35,
                      member.get("role", ""), size=self.t.caption, color=self.c.accent,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            if member.get("bio"):
                _add_text(self.slide, mx + 0.15, my + 2.2, card_w - 0.3, 0.7,
                          member.get("bio", ""), size=self.t.small, color=self.c.text_muted,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                          line_mult=self.t.line_body)


# ============================================================
# 7. Timeline Layout
# ============================================================

class TimelineLayout(BaseLayout):
    def render(self, title="发展里程碑", milestones=None):
        milestones = milestones or []
        if self.fr:
            self.fr.render_bg_content()
            self.fr.render_title(title, self.g.margin_x, 0.5)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.5, 10, 0.9, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.4, 1.5, 0.05, fill=self.c.accent)

        n = len(milestones)
        if n == 0:
            return
        line_y = 3.8
        pad = 0.8
        line_x1 = self.g.margin_x + pad
        line_x2 = self.g.margin_x + self.g.content_w - pad
        # 主连接线（分段绘制，节点间用箭头）
        spacing = (line_x2 - line_x1) / (n - 1) if n > 1 else 0
        # 绘制节点间的连接线和箭头
        for i in range(n - 1):
            seg_x1 = line_x1 + i * spacing + 0.2
            seg_x2 = line_x1 + (i + 1) * spacing - 0.2
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, seg_x1, line_y - 0.02, seg_x2 - seg_x1, 0.04,
                       fill=lighten(self.c.accent, 0.4))
            # 小箭头头
            tri_s = 0.14
            _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                       seg_x2 - tri_s, line_y - tri_s / 2, tri_s, tri_s,
                       fill=self.c.accent)
        marker_d = 0.3
        for i, ms in enumerate(milestones):
            cx = line_x1 + i * spacing
            is_highlight = ms.get("highlight", False)
            # 高亮里程碑用更大的圆环
            if is_highlight:
                outer_d = marker_d * 1.6
                _add_shape(self.slide, MSO_SHAPE.OVAL, cx - outer_d / 2, line_y - outer_d / 2 + 0.02,
                           outer_d, outer_d, fill=lighten(self.c.accent, 0.3))
                _add_shape(self.slide, MSO_SHAPE.OVAL, cx - marker_d / 2, line_y - marker_d / 2 + 0.02,
                           marker_d, marker_d, fill=self.c.accent)
            else:
                _add_shape(self.slide, MSO_SHAPE.OVAL, cx - marker_d / 2, line_y - marker_d / 2 + 0.02,
                           marker_d, marker_d, fill=self.c.accent)
            inner_d = marker_d * 0.45
            _add_shape(self.slide, MSO_SHAPE.OVAL, cx - inner_d / 2, line_y - inner_d / 2 + 0.02,
                       inner_d, inner_d, fill=self.c.bg_light)
            _add_text(self.slide, cx - 0.9, line_y - 0.85, 1.8, 0.45, ms.get("date", ""),
                      size=self.t.caption, color=self.c.accent, bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            _add_text(self.slide, cx - 0.9, line_y + 0.35, 1.8, 0.45, ms.get("title", ""),
                      size=self.t.body, color=self.c.text_on_light if not is_highlight else self.c.accent, bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            desc = ms.get("desc", "")
            if desc:
                _add_text(self.slide, cx - 0.9, line_y + 0.8, 1.8, 0.5, desc,
                          size=self.t.small, color=self.c.text_muted,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
        _add_shape(self.slide, MSO_SHAPE.OVAL, line_x1 - 0.1, line_y - 0.08, 0.2, 0.2, fill=self.c.accent)
        # 终点箭头（替代原来的圆点）
        _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                   line_x2 - 0.08, line_y - 0.08, 0.2, 0.16, fill=self.c.accent)


# ============================================================
# 8. Comparison Layout
# ============================================================

class ComparisonLayout(BaseLayout):
    def render(self, title="竞争优势", headers=None, rows=None, highlight_col=1):
        headers = headers or []
        rows = rows or []
        if self.fr:
            self.fr.render_bg_content()
            self.fr.render_title(title, self.g.margin_x, 0.5)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.5, 10, 0.9, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.4, 1.5, 0.05, fill=self.c.accent)

        n_cols = len(headers)
        n_rows = len(rows)
        if n_cols == 0 or n_rows == 0:
            return
        table_x = self.g.margin_x
        table_y = 2.0
        table_w = self.g.content_w
        header_h = 0.65
        row_h = 0.6
        col_w = table_w / n_cols

        for ci in range(n_cols):
            hx = table_x + ci * col_w
            if ci == highlight_col:
                hbg, hcolor = self.c.accent, "#FFFFFF"
                # 高亮列顶部星标装饰
                star_y = table_y - 0.28
                _add_text(self.slide, hx, star_y, col_w, 0.25, "★",
                          size=12, color=self.c.accent, bold=True,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)
            elif ci == 0:
                hbg, hcolor = self.c.primary, "#FFFFFF"
            else:
                hbg, hcolor = darken(self.c.card_bg, 0.08), self.c.text_on_light
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, hx, table_y, col_w, header_h, fill=hbg)
            _add_text(self.slide, hx, table_y + 0.12, col_w, header_h - 0.24, headers[ci],
                      size=self.t.body, color=hcolor, bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)

        for ri, row in enumerate(rows):
            ry = table_y + header_h + ri * row_h
            rbg = self.c.bg_light if ri % 2 == 0 else self.c.card_bg
            for ci in range(n_cols):
                rx = table_x + ci * col_w
                cell_bg = lighten(self.c.accent, 0.85) if ci == highlight_col else rbg
                _add_shape(self.slide, MSO_SHAPE.RECTANGLE, rx, ry, col_w, row_h, fill=cell_bg)
                if ci == 0:
                    _add_text(self.slide, rx + 0.2, ry + 0.1, col_w - 0.4, row_h - 0.2,
                              row[0] if isinstance(row, (list, tuple)) else str(row),
                              size=self.t.body, color=self.c.text_on_light, bold=True,
                              font_cn=self.t.font_cn, font_en=self.t.font_en)
                else:
                    values = row[1] if isinstance(row, (list, tuple)) and len(row) > 1 else []
                    idx = ci - 1
                    has = values[idx] if idx < len(values) else False
                    # 用圆形图标替代纯文字符号
                    icon_d = 0.28
                    icon_x = rx + (col_w - icon_d) / 2
                    icon_y = ry + (row_h - icon_d) / 2
                    if has:
                        icon_fill = self.c.success if ci != highlight_col else lighten(self.c.accent, 0.9)
                        _add_shape(self.slide, MSO_SHAPE.OVAL,
                                   icon_x, icon_y, icon_d, icon_d, fill=icon_fill)
                        _add_text(self.slide, icon_x, icon_y + 0.02, icon_d, icon_d - 0.04,
                                  "✓", size=12, color="#FFFFFF", bold=True,
                                  align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)
                    else:
                        icon_fill = lighten(self.c.text_muted, 0.6)
                        _add_shape(self.slide, MSO_SHAPE.OVAL,
                                   icon_x, icon_y, icon_d, icon_d, fill=icon_fill)
                        _add_text(self.slide, icon_x, icon_y + 0.02, icon_d, icon_d - 0.04,
                                  "✗", size=10, color="#FFFFFF", bold=True,
                                  align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)
        _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                   table_x, table_y + header_h + n_rows * row_h, table_w, 0.04, fill=self.c.accent)


# ============================================================
# 9. Quote Layout
# ============================================================

class QuoteLayout(BaseLayout):
    def render(self, quote="", author="", source="", dark=False):
        if self.fr and dark:
            self.fr.render_bg_content(is_dark_page=True)
            text_color = self.c.text_on_dark
            muted_color = lighten(self.c.text_on_dark, 0.3)
        elif self.fr:
            self.fr.render_bg_content()
            text_color = self.c.text_on_light
            muted_color = self.c.text_muted
        elif dark:
            _set_bg(self.slide, self.c.bg_dark)
            text_color = self.c.text_on_dark
            muted_color = lighten(self.c.text_on_dark, 0.3)
        else:
            _set_bg(self.slide, self.c.bg_light)
            text_color = self.c.text_on_light
            muted_color = self.c.text_muted

        qw = 8.5
        qx = self.g.center_x(qw)
        _add_text(self.slide, qx - 0.3, 1.3, qw, 1.0, "\u201C",
                  size=80, color=self.c.accent, bold=True, align=PP_ALIGN.LEFT, font_en="Georgia", line_mult=1.0)
        _add_text(self.slide, qx, 2.3, qw, 2.2, quote,
                  size=self.t.h2, color=text_color, align=PP_ALIGN.LEFT,
                  font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.4)
        if self.fr:
            self.fr.render_accent_bar(qx, 4.8, 1.2)
        else:
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, qx, 4.8, 1.2, 0.05, fill=self.c.accent)
        if author:
            _add_text(self.slide, qx, 5.1, qw, 0.45, author,
                      size=self.t.body_lg, color=muted_color, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en)
        if source:
            _add_text(self.slide, qx, 5.55, qw, 0.35, source,
                      size=self.t.caption, color=self.c.text_muted,
                      font_cn=self.t.font_cn, font_en=self.t.font_en)


# ============================================================
# 10. Section Layout
# ============================================================

class SectionLayout(BaseLayout):
    def render(self, section_num="", title="", subtitle=""):
        if self.fr:
            self.fr.render_bg_section()
            self.fr.render_accent_decorations_for_section()
        else:
            _set_bg(self.slide, self.c.bg_dark)
            _add_shape(self.slide, MSO_SHAPE.OVAL, -1.5, -1.5, 4.0, 4.0, fill=lighten(self.c.bg_dark, 0.15))
            _add_shape(self.slide, MSO_SHAPE.OVAL, 11.0, 5.0, 3.5, 3.5, fill=self.c.accent_muted)

        if section_num:
            nw = 4.0
            _add_text(self.slide, self.g.center_x(nw), 2.3, nw, 0.6, section_num,
                      size=self.t.caption, color=self.c.accent, bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)
        tw = 10.0
        ty = 2.9 if section_num else 2.5
        _add_text(self.slide, self.g.center_x(tw), ty, tw, 1.3, title,
                  size=self.t.hero, color=self.c.text_on_dark, bold=True,
                  align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                  line_mult=self.t.line_title)
        lw = 1.5
        ly = ty + 1.5
        if self.fr:
            self.fr.render_accent_bar(self.g.center_x(lw), ly, lw)
        else:
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.center_x(lw), ly, lw, 0.05, fill=self.c.accent)
        if subtitle:
            sw = 8.0
            _add_text(self.slide, self.g.center_x(sw), ly + 0.3, sw, 0.6, subtitle,
                      size=self.t.h3, color=lighten(self.c.text_on_dark, 0.3),
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)


# ============================================================
# 11. Chart Layout
# ============================================================

class ChartLayout(BaseLayout):
    def render(self, title="", chart_path="", subtitle="", insights=None, layout="full"):
        insights = insights or []
        if self.fr:
            self.fr.render_bg_content()
            self.fr.render_title(title, self.g.margin_x, 0.4)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.4, 10, 0.85, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.3, 1.5, 0.05, fill=self.c.accent)
        if subtitle:
            _add_text(self.slide, self.g.margin_x, 1.55, self.g.content_w, 0.4, subtitle,
                      size=self.t.body, color=self.c.text_secondary,
                      font_cn=self.t.font_cn, font_en=self.t.font_en)
        if not chart_path:
            return
        if layout == "left" and insights:
            chart_w = self.g.span_w(7)
            chart_x = self.g.margin_x
            self.slide.shapes.add_picture(chart_path, Inches(chart_x), Inches(2.1), Inches(chart_w), Inches(4.8))
            ins_x = self.g.col_x(7) + self.g.gutter
            ins_y = 2.3
            ins_w = self.g.span_w(5) - self.s.sm
            for idx, insight in enumerate(insights):
                iy = ins_y + idx * 1.1
                if self.fr:
                    self.fr.render_card(ins_x, iy, ins_w, 0.95)
                else:
                    card = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                      ins_x, iy, ins_w, 0.95, fill=self.c.card_bg, radius=0.06)
                    _add_shadow(card, blur=4, dist=1, alpha=8)
                _add_text(self.slide, ins_x + 0.2, iy + 0.08, ins_w - 0.4, 0.4,
                          insight.get("title", ""), size=self.t.body, color=self.c.text_on_light, bold=True,
                          font_cn=self.t.font_cn, font_en=self.t.font_en)
                _add_text(self.slide, ins_x + 0.2, iy + 0.5, ins_w - 0.4, 0.4,
                          insight.get("desc", ""), size=self.t.small, color=self.c.text_muted,
                          font_cn=self.t.font_cn, font_en=self.t.font_en)
        else:
            chart_w = self.g.content_w * 0.9
            chart_x = self.g.center_x(chart_w)
            self.slide.shapes.add_picture(chart_path, Inches(chart_x), Inches(1.8), Inches(chart_w), Inches(5.2))


# ============================================================
# 12. Image Hero Layout
# ============================================================

class ImageHeroLayout(BaseLayout):
    def render(self, title="", subtitle="", image_path="", dark_overlay=True, overlay_alpha=0.45):
        if image_path:
            self.slide.shapes.add_picture(image_path, Inches(0), Inches(0), Inches(SLIDE_W), Inches(SLIDE_H))
        if dark_overlay:
            overlay = _add_shape(self.slide, MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H, fill=self.c.bg_dark)
            spPr = overlay._element.spPr
            for child in list(spPr):
                if child.tag.endswith('solidFill') or child.tag.endswith('}solidFill'):
                    spPr.remove(child)
            solidFill = spPr.makeelement(qn('a:solidFill'), {})
            srgbClr = solidFill.makeelement(qn('a:srgbClr'), {'val': self.c.bg_dark.lstrip('#')})
            alphaEl = srgbClr.makeelement(qn('a:alpha'), {'val': str(int(overlay_alpha * 1000))})
            srgbClr.append(alphaEl)
            solidFill.append(srgbClr)
            spPr.append(solidFill)
        tw = 10.0
        _add_text(self.slide, self.g.center_x(tw), 2.5, tw, 1.2, title,
                  size=self.t.hero, color=self.c.text_on_dark, bold=True,
                  align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                  line_mult=self.t.line_title)
        lw = 2.0
        if self.fr:
            self.fr.render_accent_bar(self.g.center_x(lw), 3.9, lw)
        else:
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.center_x(lw), 3.9, lw, 0.06, fill=self.c.accent)
        if subtitle:
            sw = 8.0
            _add_text(self.slide, self.g.center_x(sw), 4.2, sw, 0.8, subtitle,
                      size=self.t.h3, color=lighten(self.c.text_on_dark, 0.2),
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                      line_mult=self.t.line_body)


# ============================================================
# 13. Process Layout — 流程箭头图
# ============================================================

class ProcessLayout(BaseLayout):
    def render(self, title="工作流程", steps=None):
        steps = steps or []
        if self.fr:
            self.fr.render_bg_content()
            next_y = self.fr.render_title(title, self.g.margin_x, 0.4)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.4, 10, 0.85, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.25, 1.5, 0.05, fill=self.c.accent)
            next_y = 1.6

        n = len(steps)
        if n == 0:
            return

        # 计算卡片尺寸
        arrow_gap = 0.5
        card_w = min(2.6, (self.g.content_w - (n - 1) * arrow_gap) / n)
        card_h = 2.2
        cards_total_w = n * card_w + (n - 1) * arrow_gap
        start_x = self.g.center_x(cards_total_w)
        start_y = max(next_y + 0.3, 2.0)

        for i, step in enumerate(steps):
            sx = start_x + i * (card_w + arrow_gap)
            sy = start_y

            # 卡片背景
            if self.fr:
                self.fr.render_card(sx, sy, card_w, card_h)
            else:
                card = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                  sx, sy, card_w, card_h, fill=self.c.card_bg, radius=0.06)
                _add_shadow(card, blur=6, dist=2, alpha=10)

            # 序号圆圈
            circle_d = 0.4
            circle_x = sx + (card_w - circle_d) / 2
            circle_y = sy + 0.2
            _add_shape(self.slide, MSO_SHAPE.OVAL,
                       circle_x, circle_y, circle_d, circle_d, fill=self.c.accent)
            num_text = step.get("num", str(i + 1).zfill(2))
            _add_text(self.slide, circle_x, circle_y + 0.04, circle_d, circle_d - 0.08,
                      num_text, size=12, color="#FFFFFF", bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)

            # 步骤标题
            _add_text(self.slide, sx + 0.1, sy + 0.75, card_w - 0.2, 0.5,
                      step.get("title", ""), size=self.t.body, color=self.c.text_on_light, bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)

            # 步骤描述
            desc = step.get("desc", "")
            if desc:
                _add_text(self.slide, sx + 0.1, sy + 1.3, card_w - 0.2, 0.7,
                          desc, size=self.t.small, color=self.c.text_muted,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en,
                          line_mult=self.t.line_body)

            # 箭头连接器（最后一个不需要）
            if i < n - 1:
                arrow_x = sx + card_w + 0.05
                arrow_y = sy + card_h / 2
                if self.fr:
                    self.fr.render_chevron_arrow(arrow_x, arrow_y, arrow_gap - 0.1, 0.35,
                                                 color=lighten(self.c.accent, 0.3))
                else:
                    _add_shape(self.slide, MSO_SHAPE.CHEVRON,
                               arrow_x, arrow_y - 0.175, arrow_gap - 0.1, 0.35,
                               fill=lighten(self.c.accent, 0.3))

        # 底部标注
        if n >= 2:
            flow_label_y = start_y + card_h + 0.3
            lw = cards_total_w
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                       start_x, flow_label_y, lw, 0.04, fill=lighten(self.c.accent, 0.3))
            # 起始标记
            _add_shape(self.slide, MSO_SHAPE.OVAL,
                       start_x - 0.08, flow_label_y - 0.06, 0.16, 0.16, fill=self.c.accent)
            # 结束箭头
            _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                       start_x + lw - 0.01, flow_label_y - 0.1, 0.2, 0.2, fill=self.c.accent)


# ============================================================
# 14. Funnel Layout — 漏斗图
# ============================================================

class FunnelLayout(BaseLayout):
    def render(self, title="转化漏斗", stages=None):
        stages = stages or []
        if self.fr:
            self.fr.render_bg_content()
            self.fr.render_title(title, self.g.margin_x, 0.4)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.4, 10, 0.85, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.25, 1.5, 0.05, fill=self.c.accent)

        n = len(stages)
        if n == 0:
            return

        max_w = self.g.content_w * 0.75
        min_w = max_w * 0.3
        layer_h = min(1.1, (self.g.content_h - 2.0) / n)
        gap = 0.12
        start_y = 1.9

        for i, stage in enumerate(stages):
            # 宽度从大到小
            pct = stage.get("pct", 100)
            if i == 0:
                w = max_w
            else:
                # 根据百分比递减
                w = max(min_w, max_w * (pct / stages[0].get("pct", 100)))

            ly = start_y + i * (layer_h + gap)
            # 颜色从深到浅
            lighten_factor = i * 0.12
            color = lighten(self.c.primary, lighten_factor)

            # 居中矩形
            cx = SLIDE_W / 2
            rx = cx - w / 2

            shape = _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                               rx, ly, w, layer_h, fill=color)

            # 左侧标签
            _add_text(self.slide, rx + 0.3, ly + 0.1, w * 0.5, layer_h - 0.2,
                      stage.get("label", ""), size=self.t.body, color="#FFFFFF", bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en)

            # 右侧数值
            value = stage.get("value", "")
            if value:
                _add_text(self.slide, rx + w * 0.55, ly + 0.1, w * 0.4, layer_h - 0.2,
                          value, size=self.t.body_lg, color="#FFFFFF", bold=True,
                          align=PP_ALIGN.RIGHT, font_cn=self.t.font_cn, font_en=self.t.font_en)

            # 右侧百分比标注
            if pct and pct < 100:
                pct_text = f"{pct}%"
                _add_text(self.slide, rx + w + 0.2, ly + 0.1, 1.5, layer_h - 0.2,
                          pct_text, size=self.t.small, color=self.c.accent, bold=True,
                          font_cn=self.t.font_cn, font_en=self.t.font_en)

            # 层间箭头
            if i < n - 1:
                arrow_y = ly + layer_h + gap / 2
                tri_s = 0.18
                _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                           cx - tri_s / 2, arrow_y - tri_s / 2, tri_s, tri_s,
                           fill=lighten(self.c.accent, 0.4))

        # 左侧纵轴标注
        if n >= 2:
            axis_x = self.g.margin_x
            axis_y1 = start_y
            axis_y2 = start_y + (n - 1) * (layer_h + gap) + layer_h
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                       axis_x, axis_y1, 0.04, axis_y2 - axis_y1, fill=self.c.accent)
            _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                       axis_x - 0.08, axis_y2, 0.2, 0.2, fill=self.c.accent)


# ============================================================
# 15. Cycle Layout — 循环流程图
# ============================================================

class CycleLayout(BaseLayout):
    def render(self, title="飞轮效应", center="", items=None):
        import math
        items = items or []
        if self.fr:
            self.fr.render_bg_content()
            self.fr.render_title(title, self.g.margin_x, 0.4)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.4, 10, 0.85, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.25, 1.5, 0.05, fill=self.c.accent)

        n = len(items)
        if n == 0:
            return

        # 圆心和半径
        cx = SLIDE_W / 2
        cy = 4.4
        r = 2.2
        node_r = 0.55

        # 中心节点
        if center:
            center_r = 0.8
            _add_shape(self.slide, MSO_SHAPE.OVAL,
                       cx - center_r, cy - center_r, center_r * 2, center_r * 2,
                       fill=self.c.primary)
            _add_text(self.slide, cx - center_r, cy - 0.2, center_r * 2, 0.4,
                      center, size=self.t.body, color="#FFFFFF", bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)

        # 环形轨道（浅色圆环）
        orbit_w = 0.06
        _add_shape(self.slide, MSO_SHAPE.OVAL,
                   cx - r - orbit_w / 2, cy - r - orbit_w / 2,
                   (r + orbit_w / 2) * 2, (r + orbit_w / 2) * 2,
                   line=lighten(self.c.accent, 0.3), line_w=1.5)

        # 节点
        for i, item in enumerate(items):
            angle = -math.pi / 2 + 2 * math.pi * i / n  # 从顶部开始
            nx = cx + r * math.cos(angle)
            ny = cy + r * math.sin(angle)

            # 节点圆形
            fill = lighten(self.c.accent, 0.15 * i) if i > 0 else self.c.accent
            _add_shape(self.slide, MSO_SHAPE.OVAL,
                       nx - node_r, ny - node_r, node_r * 2, node_r * 2, fill=fill)

            # 节点文字
            _add_text(self.slide, nx - node_r, ny - 0.15, node_r * 2, 0.3,
                      item.get("label", ""), size=self.t.caption, color="#FFFFFF", bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=1.0)

            # 弧形箭头（指向下一个节点）
            next_angle = -math.pi / 2 + 2 * math.pi * ((i + 1) % n) / n
            # 从当前节点到下一个节点之间的弧线（简化为线段箭头）
            a_start = angle + 0.3 * (2 * math.pi / n)
            a_end = next_angle - 0.3 * (2 * math.pi / n)
            # 箭头起点和终点
            ax1 = cx + r * math.cos(a_start)
            ay1 = cy + r * math.sin(a_start)
            ax2 = cx + r * math.cos(a_end)
            ay2 = cy + r * math.sin(a_end)
            # 用细矩形近似弧线
            mid_x = (ax1 + ax2) / 2
            mid_y = (ay1 + ay2) / 2
            line_len = math.sqrt((ax2 - ax1) ** 2 + (ay2 - ay1) ** 2)
            if line_len > 0.3:
                _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                           min(ax1, ax2) - 0.02, min(ay1, ay2) - 0.02,
                           max(abs(ax2 - ax1), 0.04), max(abs(ay2 - ay1), 0.04),
                           fill=lighten(self.c.accent, 0.4))
                # 箭头头部
                tri_s = 0.16
                _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                           ax2 - tri_s / 2, ay2 - tri_s / 2, tri_s, tri_s,
                           fill=self.c.accent)


# ============================================================
# 16. Pyramid Layout — 金字塔/层级图
# ============================================================

class PyramidLayout(BaseLayout):
    def render(self, title="能力层级", levels=None):
        levels = levels or []
        if self.fr:
            self.fr.render_bg_content()
            self.fr.render_title(title, self.g.margin_x, 0.4)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.4, 10, 0.85, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.25, 1.5, 0.05, fill=self.c.accent)

        n = len(levels)
        if n == 0:
            return

        max_w = self.g.content_w * 0.85
        min_w = max_w * 0.3
        layer_h = min(1.2, (self.g.content_h - 2.0) / n)
        gap = 0.08
        total_h = n * layer_h + (n - 1) * gap
        start_y = max(1.7, (SLIDE_H - total_h) / 2 + 0.3)

        # 从底部到顶部绘制（levels[0] 在最底层）
        for i in range(n - 1, -1, -1):
            level = levels[i]
            # 从底层到顶层，宽度递减
            visual_idx = n - 1 - i  # 0=底层, n-1=顶层
            w = max_w - visual_idx * (max_w - min_w) / (n - 1) if n > 1 else max_w
            ly = start_y + i * (layer_h + gap)

            # 颜色：底层深色，顶层浅色
            lighten_factor = visual_idx * 0.1
            color = lighten(self.c.primary, lighten_factor)

            # 居中梯形
            cx = SLIDE_W / 2
            rx = cx - w / 2
            shape = _add_shape(self.slide, MSO_SHAPE.TRAPEZOID,
                               rx, ly, w, layer_h, fill=color)

            # 标签
            text_color = "#FFFFFF"
            label = level.get("label", "")
            if label:
                _add_text(self.slide, rx + 0.3, ly + 0.05, w * 0.5, layer_h * 0.55,
                          label, size=self.t.body, color=text_color, bold=True,
                          font_cn=self.t.font_cn, font_en=self.t.font_en)

            desc = level.get("desc", "")
            if desc:
                _add_text(self.slide, rx + 0.3, ly + layer_h * 0.45, w * 0.5, layer_h * 0.5,
                          desc, size=self.t.small, color=lighten(text_color, 0.3),
                          font_cn=self.t.font_cn, font_en=self.t.font_en)

            # 左侧层级编号
            level_num = str(visual_idx + 1)
            _add_text(self.slide, rx - 0.6, ly + layer_h * 0.25, 0.5, layer_h * 0.5,
                      f"L{level_num}", size=self.t.caption, color=self.c.accent, bold=True,
                      align=PP_ALIGN.RIGHT, font_cn=self.t.font_cn, font_en=self.t.font_en)

        # 右侧标注箭头（从下到上）
        arrow_x = SLIDE_W / 2 + max_w / 2 + 0.3
        if n >= 2:
            top_y = start_y + 0 * (layer_h + gap)
            bot_y = start_y + (n - 1) * (layer_h + gap) + layer_h
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                       arrow_x, top_y, 0.04, bot_y - top_y, fill=self.c.accent)
            _add_shape(self.slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                       arrow_x - 0.08, top_y - 0.2, 0.2, 0.2, fill=self.c.accent)
            _add_text(self.slide, arrow_x + 0.15, (top_y + bot_y) / 2 - 0.2, 1.0, 0.4,
                      "进阶", size=self.t.caption, color=self.c.accent,
                      font_cn=self.t.font_cn, font_en=self.t.font_en)


# ============================================================
# 17. Matrix Layout — 二维矩阵图
# ============================================================

class MatrixLayout(BaseLayout):
    def render(self, title="优先级矩阵", x_axis="", y_axis="", cells=None):
        cells = cells or []
        if self.fr:
            self.fr.render_bg_content()
            self.fr.render_title(title, self.g.margin_x, 0.4)
        else:
            _set_bg(self.slide, self.c.bg_light)
            _add_text(self.slide, self.g.margin_x, 0.4, 10, 0.85, title,
                      size=self.t.h1, color=self.c.text_on_light, bold=True,
                      font_cn=self.t.font_cn, font_en=self.t.font_en, line_mult=self.t.line_title)
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE, self.g.margin_x, 1.25, 1.5, 0.05, fill=self.c.accent)

        if not cells:
            return

        # 2x2 矩阵
        matrix_x = self.g.margin_x + 1.2
        matrix_y = 1.8
        matrix_w = self.g.content_w - 1.5
        matrix_h = 4.8
        cell_gap = 0.15
        cell_w = (matrix_w - cell_gap) / 2
        cell_h = (matrix_h - cell_gap) / 2

        # 网格背景色（4象限）
        quadrant_colors = {
            (0, 0): lighten(self.c.success, 0.85),   # 左上：快速赢（低难高收益）
            (1, 0): lighten(self.c.accent, 0.85),    # 右上：重点项目（高难高收益）
            (0, 1): lighten(self.c.card_bg, 0.02),    # 左下：填空项
            (1, 1): lighten(self.c.card_bg, 0.02),    # 右下：暂缓
        }

        # 绘制单元格
        for cell in cells:
            gx = cell.get("x", 0)
            gy = cell.get("y", 0)
            cx = matrix_x + gx * (cell_w + cell_gap)
            cy = matrix_y + gy * (cell_h + cell_gap)
            bg = quadrant_colors.get((gx, gy), self.c.card_bg)
            is_accent = (gx == 1 and gy == 0) or (gx == 0 and gy == 0)

            shape = _add_shape(self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                               cx, cy, cell_w, cell_h, fill=bg, radius=0.03)

            # 标题
            cell_title = cell.get("title", "")
            if cell_title:
                title_color = self.c.text_on_light
                _add_text(self.slide, cx + 0.2, cy + 0.2, cell_w - 0.4, 0.5,
                          cell_title, size=self.t.body_lg, color=title_color, bold=True,
                          font_cn=self.t.font_cn, font_en=self.t.font_en)

            # 描述
            desc = cell.get("desc", "")
            if desc:
                _add_text(self.slide, cx + 0.2, cy + 0.75, cell_w - 0.4, 0.6,
                          desc, size=self.t.small, color=self.c.text_muted,
                          font_cn=self.t.font_cn, font_en=self.t.font_en,
                          line_mult=self.t.line_body)

            # 象限小图标
            if gx == 0 and gy == 0:
                _add_text(self.slide, cx + cell_w - 0.5, cy + 0.1, 0.4, 0.3,
                          "★", size=16, color=self.c.success, bold=True,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            elif gx == 1 and gy == 0:
                _add_text(self.slide, cx + cell_w - 0.5, cy + 0.1, 0.4, 0.3,
                          "◆", size=16, color=self.c.accent, bold=True,
                          align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)

        # Y 轴标签（左侧）
        if y_axis:
            ya_x = matrix_x - 1.1
            _add_text(self.slide, ya_x, matrix_y + matrix_h / 2 - 0.3, 1.0, 0.6,
                      y_axis, size=self.t.body, color=self.c.text_muted, bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            # 上下标注
            _add_text(self.slide, ya_x, matrix_y - 0.3, 1.0, 0.3,
                      "高", size=self.t.caption, color=self.c.accent,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            _add_text(self.slide, ya_x, matrix_y + matrix_h + 0.05, 1.0, 0.3,
                      "低", size=self.t.caption, color=self.c.text_muted,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            # Y轴线
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                       matrix_x - 0.08, matrix_y, 0.04, matrix_h, fill=self.c.accent)

        # X 轴标签（底部）
        if x_axis:
            xa_y = matrix_y + matrix_h + 0.3
            _add_text(self.slide, matrix_x, xa_y, matrix_w, 0.4,
                      x_axis, size=self.t.body, color=self.c.text_muted, bold=True,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            # 左右标注
            _add_text(self.slide, matrix_x - 0.3, xa_y + 0.4, 0.8, 0.3,
                      "低", size=self.t.caption, color=self.c.text_muted,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            _add_text(self.slide, matrix_x + matrix_w - 0.5, xa_y + 0.4, 0.8, 0.3,
                      "高", size=self.t.caption, color=self.c.accent,
                      align=PP_ALIGN.CENTER, font_cn=self.t.font_cn, font_en=self.t.font_en)
            # X轴线
            _add_shape(self.slide, MSO_SHAPE.RECTANGLE,
                       matrix_x, matrix_y - 0.08, matrix_w, 0.04, fill=self.c.accent)
