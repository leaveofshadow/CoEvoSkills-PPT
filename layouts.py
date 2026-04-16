"""
世界上最好的PPT排版引擎 - 布局系统
5 Core Layouts: Cover, Problem, Solution, Data, End

每个布局遵循：
- 12栏栅格对齐
- 黄金比例间距
- 一个视觉焦点原则
- 严格的视觉层级
"""

from design_system import (
    DesignSystem, hex_to_rgb, lighten, darken,
    SLIDE_W, SLIDE_H,
)
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn


# ============================================================
# Layout Helpers
# ============================================================

def _add_text(slide, x, y, w, h, text, size=16, color="#FFFFFF",
              bold=False, align=PP_ALIGN.LEFT, font_cn="微软雅黑",
              font_en="Calibri", line_mult=1.5):
    """添加格式化文本框（自动处理中英文字体）"""
    txBox = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = txBox.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = Pt(int(size * line_mult))

    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = hex_to_rgb(color)
    run.font.name = font_en

    # 设置东亚字体（中文）
    rPr = run._r.get_or_add_rPr()
    for ea in rPr.findall(qn('a:ea')):
        rPr.remove(ea)
    ea_el = rPr.makeelement(qn('a:ea'), {'typeface': font_cn})
    rPr.append(ea_el)

    return txBox


def _add_shape(slide, shape_type, x, y, w, h,
               fill=None, line=None, line_w=None, radius=None):
    """添加带样式的形状"""
    shape = slide.shapes.add_shape(
        shape_type, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = hex_to_rgb(fill)
    else:
        shape.fill.background()

    if line:
        shape.line.color.rgb = hex_to_rgb(line)
        shape.line.width = Pt(line_w or 1)
    else:
        shape.line.fill.background()

    if radius is not None and shape_type == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shape.adjustments[0] = radius
        except Exception:
            pass
    return shape


def _add_shadow(shape, blur=6, dist=2, direction=270, alpha=25):
    """添加微妙投影"""
    blur_emu = int(blur * 12700)
    dist_emu = int(dist * 12700)
    dir_60k = int(direction * 60000)
    alpha_val = int(alpha * 1000)

    spPr = shape._element.spPr
    effectLst = spPr.makeelement(qn('a:effectLst'), {})
    outerShdw = effectLst.makeelement(qn('a:outerShdw'), {
        'blurRad': str(blur_emu),
        'dist': str(dist_emu),
        'dir': str(dir_60k),
        'algn': 'bl',
        'rotWithShape': '0',
    })
    srgbClr = outerShdw.makeelement(qn('a:srgbClr'), {'val': '000000'})
    alphaEl = srgbClr.makeelement(qn('a:alpha'), {'val': str(alpha_val)})
    srgbClr.append(alphaEl)
    outerShdw.append(srgbClr)
    effectLst.append(outerShdw)
    spPr.append(effectLst)


def _set_bg(slide, color_hex):
    """设置纯色背景"""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = hex_to_rgb(color_hex)


def _set_gradient_bg(slide, c1_hex, c2_hex):
    """设置渐变背景"""
    bg = slide.background
    fill = bg.fill
    fill.gradient()
    fill.gradient_stops[0].color.rgb = hex_to_rgb(c1_hex)
    fill.gradient_stops[0].position = 0.0
    fill.gradient_stops[1].color.rgb = hex_to_rgb(c2_hex)
    fill.gradient_stops[1].position = 1.0


def _set_vertical_center(txBox):
    """文本框内容垂直居中"""
    bodyPr = txBox.text_frame._txBody.find(qn('a:bodyPr'))
    if bodyPr is not None:
        bodyPr.set('anchor', 'ctr')


# ============================================================
# Base Layout
# ============================================================

class BaseLayout:
    """布局基类"""
    def __init__(self, slide, ds: DesignSystem):
        self.slide = slide
        self.ds = ds
        self.c = ds.colors
        self.t = ds.typography
        self.g = ds.grid
        self.s = ds.spacing

    def _title_block(self, title, y=0.5, align=PP_ALIGN.LEFT, x=None,
                     color=None, dark=False):
        """通用标题模块：标题 + 强调线"""
        if x is None:
            x = self.g.margin_x
        text_color = color or (self.c.text_on_dark if dark else self.c.text_on_light)

        _add_text(
            self.slide, x, y, 10, 0.9,
            title,
            size=self.t.h1, color=text_color, bold=True,
            align=align, font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )
        # 强调线
        line_x = x if align == PP_ALIGN.LEFT else self.g.center_x(1.5)
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            line_x, y + 1.0, 1.5, 0.05,
            fill=self.c.accent,
        )
        return y + 1.3


# ============================================================
# 1. Cover Layout - 封面
# ============================================================

class CoverLayout(BaseLayout):
    """
    封面布局：渐变背景 + 大标题 + 强调线 + 装饰圆
    视觉焦点：居中大标题
    """

    def render(self, title="Pitch Deck", subtitle="", tagline="", date=""):
        # 渐变背景
        _set_gradient_bg(self.slide, self.c.bg_dark, darken(self.c.primary, 0.15))

        # 装饰圆 - 右上角（营造深度感）
        _add_shape(
            self.slide, MSO_SHAPE.OVAL,
            10.8, -1.2, 4.0, 4.0,
            fill=self.c.accent_muted,
        )

        # 装饰圆 - 左下角
        _add_shape(
            self.slide, MSO_SHAPE.OVAL,
            -1.0, 5.8, 3.0, 3.0,
            fill=lighten(self.c.accent, 0.7),
        )

        # 主标题
        tw = 10.0
        _add_text(
            self.slide,
            self.g.center_x(tw), 2.2, tw, 1.5,
            title,
            size=self.t.hero, color=self.c.text_on_dark, bold=True,
            align=PP_ALIGN.CENTER,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )

        # 强调线
        lw = 2.0
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.center_x(lw), 3.95, lw, 0.06,
            fill=self.c.accent,
        )

        # 副标题
        if subtitle:
            sw = 9.0
            _add_text(
                self.slide,
                self.g.center_x(sw), 4.35, sw, 0.8,
                subtitle,
                size=self.t.h3, color=lighten(self.c.text_on_dark, 0.2),
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
                line_mult=self.t.line_body,
            )

        # 标语
        if tagline:
            tgw = 8.0
            _add_text(
                self.slide,
                self.g.center_x(tgw), 5.3, tgw, 0.6,
                tagline,
                size=self.t.body, color=self.c.text_muted,
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

        # 日期
        if date:
            dw = 4.0
            _add_text(
                self.slide,
                self.g.center_x(dw), 6.4, dw, 0.5,
                date,
                size=self.t.caption, color=self.c.text_muted,
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )


# ============================================================
# 2. Problem Layout - 问题/痛点
# ============================================================

class ProblemLayout(BaseLayout):
    """
    痛点布局：深色背景 + 数据卡片冲击
    视觉焦点：大数字
    """

    def render(self, title="问题", description="", stats=None):
        stats = stats or []

        # 深色背景
        _set_bg(self.slide, self.c.bg_dark)

        # 顶部强调条
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            0, 0, SLIDE_W, 0.05,
            fill=self.c.accent,
        )

        # 标题
        _add_text(
            self.slide,
            self.g.margin_x, 0.5, 10, 0.9,
            title,
            size=self.t.h1, color=self.c.text_on_dark, bold=True,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )

        # 强调线
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.margin_x, 1.4, 1.5, 0.05,
            fill=self.c.accent,
        )

        # 数据卡片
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

                # 卡片背景
                card = _add_shape(
                    self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                    cx, cy, card_w, card_h,
                    fill=self.c.card_bg_dark, radius=0.08,
                )
                _add_shadow(card, blur=10, dist=3, alpha=15)

                # 大数字
                _add_text(
                    self.slide,
                    cx, cy + 0.35, card_w, 1.2,
                    stat.get("value", ""),
                    size=self.t.stat, color=self.c.accent, bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                    line_mult=self.t.line_stat,
                )

                # 标签
                _add_text(
                    self.slide,
                    cx, cy + 1.6, card_w, 0.6,
                    stat.get("label", ""),
                    size=self.t.body,
                    color=lighten(self.c.text_on_dark, 0.3),
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                )

        # 描述文字
        if description:
            _add_text(
                self.slide,
                self.g.margin_x, 5.3, self.g.content_w, 1.2,
                description,
                size=self.t.body,
                color=lighten(self.c.text_on_dark, 0.3),
                font_cn=self.t.font_cn, font_en=self.t.font_en,
                line_mult=self.t.line_body,
            )


# ============================================================
# 3. Solution Layout - 解决方案
# ============================================================

class SolutionLayout(BaseLayout):
    """
    方案布局：浅色背景 + 特性卡片组
    视觉焦点：中间特性卡片区
    """

    def render(self, title="解决方案", subtitle="", features=None):
        features = features or []

        _set_bg(self.slide, self.c.bg_light)

        # 标题
        _add_text(
            self.slide,
            self.g.margin_x, 0.5, 10, 0.9,
            title,
            size=self.t.h1, color=self.c.text_on_light, bold=True,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.margin_x, 1.4, 1.5, 0.05,
            fill=self.c.accent,
        )

        # 副标题
        if subtitle:
            _add_text(
                self.slide,
                self.g.margin_x, 1.7, self.g.content_w, 0.6,
                subtitle,
                size=self.t.body_lg, color=self.c.text_secondary,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

        # 特性卡片
        n = len(features)
        if n > 0:
            card_gap = self.s.xl
            card_w = min(3.8, (self.g.content_w - (n - 1) * card_gap) / n)
            card_h = 3.8
            cards_total_w = n * card_w + (n - 1) * card_gap
            start_x = self.g.center_x(cards_total_w)
            start_y = 2.5

            for i, feat in enumerate(features):
                fx = start_x + i * (card_w + card_gap)
                fy = start_y

                # 卡片
                card = _add_shape(
                    self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                    fx, fy, card_w, card_h,
                    fill=self.c.card_bg, radius=0.06,
                )
                _add_shadow(card, blur=8, dist=3, alpha=12)

                # 图标圆
                icon_d = 0.7
                icon_x = fx + (card_w - icon_d) / 2
                icon_y = fy + 0.4
                _add_shape(
                    self.slide, MSO_SHAPE.OVAL,
                    icon_x, icon_y, icon_d, icon_d,
                    fill=self.c.accent,
                )

                # 图标文字
                _add_text(
                    self.slide,
                    icon_x, icon_y + 0.08, icon_d, icon_d - 0.15,
                    feat.get("icon", ""),
                    size=22, color="#FFFFFF", bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                    line_mult=1.0,
                )

                # 特性标题
                _add_text(
                    self.slide,
                    fx + 0.25, fy + 1.3, card_w - 0.5, 0.6,
                    feat.get("title", ""),
                    size=self.t.h3, color=self.c.text_on_light, bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                )

                # 特性描述
                _add_text(
                    self.slide,
                    fx + 0.25, fy + 2.0, card_w - 0.5, 1.5,
                    feat.get("desc", ""),
                    size=self.t.body, color=self.c.text_muted,
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                    line_mult=self.t.line_body,
                )


# ============================================================
# 4. Data Layout - 数据指标
# ============================================================

class DataLayout(BaseLayout):
    """
    数据布局：浅色背景 + 大数字卡片 + 变化趋势
    视觉焦点：核心指标数字
    """

    def render(self, title="核心数据", subtitle="", metrics=None,
               description=""):
        metrics = metrics or []

        _set_bg(self.slide, self.c.bg_light)

        # 标题
        _add_text(
            self.slide,
            self.g.margin_x, 0.5, 10, 0.9,
            title,
            size=self.t.h1, color=self.c.text_on_light, bold=True,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.margin_x, 1.4, 1.5, 0.05,
            fill=self.c.accent,
        )

        if subtitle:
            _add_text(
                self.slide,
                self.g.margin_x, 1.7, self.g.content_w, 0.5,
                subtitle,
                size=self.t.body_lg, color=self.c.text_secondary,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

        # 指标卡片
        n = len(metrics)
        if n > 0:
            card_gap = self.s.lg
            card_w = (self.g.content_w - (n - 1) * card_gap) / n
            card_h = 2.5
            start_y = 2.5

            for i, m in enumerate(metrics):
                mx = self.g.margin_x + i * (card_w + card_gap)
                my = start_y

                # 卡片
                card = _add_shape(
                    self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                    mx, my, card_w, card_h,
                    fill=self.c.card_bg, radius=0.06,
                )
                _add_shadow(card, blur=6, dist=2, alpha=10)

                # 大数字
                _add_text(
                    self.slide,
                    mx, my + 0.3, card_w, 1.0,
                    m.get("value", ""),
                    size=self.t.stat, color=self.c.accent, bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                    line_mult=self.t.line_stat,
                )

                # 标签
                _add_text(
                    self.slide,
                    mx, my + 1.4, card_w, 0.5,
                    m.get("label", ""),
                    size=self.t.body, color=self.c.text_muted,
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                )

                # 变化趋势
                change = m.get("change", "")
                if change:
                    up = change.startswith("+") or change.startswith("^")
                    ch_color = self.c.success if up else self.c.error
                    _add_text(
                        self.slide,
                        mx, my + 1.9, card_w, 0.35,
                        change,
                        size=self.t.caption, color=ch_color, bold=True,
                        align=PP_ALIGN.CENTER,
                        font_cn=self.t.font_cn, font_en=self.t.font_en,
                    )

        # 描述
        if description:
            _add_text(
                self.slide,
                self.g.margin_x, 5.6, self.g.content_w, 0.8,
                description,
                size=self.t.body, color=self.c.text_secondary,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
                line_mult=self.t.line_body,
            )


# ============================================================
# 5. End Layout - 结尾/联系
# ============================================================

class EndLayout(BaseLayout):
    """
    结尾布局：渐变背景 + 感谢语 + 联系方式
    视觉焦点：居中感谢语
    """

    def render(self, title="谢谢", subtitle="", contact=None):
        contact = contact or {}

        # 渐变背景
        _set_gradient_bg(self.slide, self.c.bg_dark, darken(self.c.primary, 0.15))

        # 装饰圆
        _add_shape(
            self.slide, MSO_SHAPE.OVAL,
            11.5, 4.8, 3.5, 3.5,
            fill=self.c.accent_muted,
        )

        # 主标题
        tw = 10.0
        _add_text(
            self.slide,
            self.g.center_x(tw), 1.8, tw, 1.5,
            title,
            size=self.t.hero, color=self.c.text_on_dark, bold=True,
            align=PP_ALIGN.CENTER,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )

        # 强调线
        lw = 2.0
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.center_x(lw), 3.5, lw, 0.06,
            fill=self.c.accent,
        )

        # 副标题
        if subtitle:
            sw = 8.0
            _add_text(
                self.slide,
                self.g.center_x(sw), 3.85, sw, 0.6,
                subtitle,
                size=self.t.h3, color=lighten(self.c.text_on_dark, 0.3),
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

        # 联系方式
        label_map = {
            "email": "Email",
            "web": "Web",
            "phone": "Tel",
            "wechat": "WeChat",
        }
        if contact:
            cy = 4.8
            cw = 6.0
            cx = self.g.center_x(cw)

            for key, value in contact.items():
                label = label_map.get(key, key)
                text = f"{label}:  {value}"
                _add_text(
                    self.slide,
                    cx, cy, cw, 0.4,
                    text,
                    size=self.t.body,
                    color=lighten(self.c.text_on_dark, 0.3),
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                )
                cy += 0.42


# ============================================================
# 6. Team Layout - 核心团队
# ============================================================

class TeamLayout(BaseLayout):
    """
    团队布局：成员卡片网格
    视觉焦点：头像首字母 + 姓名/职位
    """

    def render(self, title="核心团队", members=None):
        members = members or []

        _set_bg(self.slide, self.c.bg_light)

        # 标题
        _add_text(
            self.slide,
            self.g.margin_x, 0.5, 10, 0.9,
            title,
            size=self.t.h1, color=self.c.text_on_light, bold=True,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.margin_x, 1.4, 1.5, 0.05,
            fill=self.c.accent,
        )

        n = len(members)
        if n == 0:
            return

        # 自适应列数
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

            # 卡片
            card = _add_shape(
                self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                mx, my, card_w, card_h,
                fill=self.c.card_bg, radius=0.06,
            )
            _add_shadow(card, blur=6, dist=2, alpha=10)

            # 头像圆
            avatar_d = min(0.9, card_w * 0.3)
            avatar_x = mx + (card_w - avatar_d) / 2
            avatar_y = my + 0.3
            avatar_color = member.get("color", self.c.accent)
            _add_shape(
                self.slide, MSO_SHAPE.OVAL,
                avatar_x, avatar_y, avatar_d, avatar_d,
                fill=avatar_color,
            )

            # 头像首字母
            name = member.get("name", "")
            initials = name[:1] if name else "?"
            _add_text(
                self.slide,
                avatar_x, avatar_y + 0.12, avatar_d, avatar_d - 0.25,
                initials,
                size=24, color="#FFFFFF", bold=True,
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
                line_mult=1.0,
            )

            # 姓名
            _add_text(
                self.slide,
                mx + 0.15, my + 1.35, card_w - 0.3, 0.45,
                name,
                size=self.t.h3, color=self.c.text_on_light, bold=True,
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

            # 职位
            _add_text(
                self.slide,
                mx + 0.15, my + 1.8, card_w - 0.3, 0.35,
                member.get("role", ""),
                size=self.t.caption, color=self.c.accent,
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

            # 简介
            if member.get("bio"):
                _add_text(
                    self.slide,
                    mx + 0.15, my + 2.2, card_w - 0.3, 0.7,
                    member.get("bio", ""),
                    size=self.t.small, color=self.c.text_muted,
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                    line_mult=self.t.line_body,
                )


# ============================================================
# 7. Timeline Layout - 时间线/里程碑
# ============================================================

class TimelineLayout(BaseLayout):
    """
    时间线布局：水平里程碑轴
    视觉焦点：节点圆点 + 日期/事件
    """

    def render(self, title="发展里程碑", milestones=None):
        milestones = milestones or []

        _set_bg(self.slide, self.c.bg_light)

        # 标题
        _add_text(
            self.slide,
            self.g.margin_x, 0.5, 10, 0.9,
            title,
            size=self.t.h1, color=self.c.text_on_light, bold=True,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.margin_x, 1.4, 1.5, 0.05,
            fill=self.c.accent,
        )

        n = len(milestones)
        if n == 0:
            return

        # 时间线轴
        line_y = 3.8
        pad = 0.8
        line_x1 = self.g.margin_x + pad
        line_x2 = self.g.margin_x + self.g.content_w - pad

        # 轴线
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            line_x1, line_y, line_x2 - line_x1, 0.04,
            fill=lighten(self.c.accent, 0.4),
        )

        # 节点间距
        spacing = (line_x2 - line_x1) / (n - 1) if n > 1 else 0
        marker_d = 0.3

        for i, ms in enumerate(milestones):
            cx = line_x1 + i * spacing

            # 节点圆 - 外圈
            _add_shape(
                self.slide, MSO_SHAPE.OVAL,
                cx - marker_d / 2, line_y - marker_d / 2 + 0.02,
                marker_d, marker_d,
                fill=self.c.accent,
            )
            # 节点圆 - 内圈白点
            inner_d = marker_d * 0.45
            _add_shape(
                self.slide, MSO_SHAPE.OVAL,
                cx - inner_d / 2, line_y - inner_d / 2 + 0.02,
                inner_d, inner_d,
                fill=self.c.bg_light,
            )

            # 日期（轴上方）
            _add_text(
                self.slide,
                cx - 0.9, line_y - 0.85, 1.8, 0.45,
                ms.get("date", ""),
                size=self.t.caption, color=self.c.accent, bold=True,
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

            # 事件标题（轴下方）
            _add_text(
                self.slide,
                cx - 0.9, line_y + 0.35, 1.8, 0.45,
                ms.get("title", ""),
                size=self.t.body, color=self.c.text_on_light, bold=True,
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

            # 事件描述
            desc = ms.get("desc", "")
            if desc:
                _add_text(
                    self.slide,
                    cx - 0.9, line_y + 0.8, 1.8, 0.5,
                    desc,
                    size=self.t.small, color=self.c.text_muted,
                    align=PP_ALIGN.CENTER,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                )

        # 起点装饰 - 左箭头隐含
        _add_shape(
            self.slide, MSO_SHAPE.OVAL,
            line_x1 - 0.1, line_y - 0.08, 0.2, 0.2,
            fill=self.c.accent,
        )
        # 终点装饰
        _add_shape(
            self.slide, MSO_SHAPE.OVAL,
            line_x2 - 0.1, line_y - 0.08, 0.2, 0.2,
            fill=self.c.accent,
        )


# ============================================================
# 8. Comparison Layout - 竞品对比
# ============================================================

class ComparisonLayout(BaseLayout):
    """
    竞品对比布局：特性矩阵
    视觉焦点：高亮的"我们"列
    """

    def render(self, title="竞争优势", headers=None, rows=None,
               highlight_col=1):
        headers = headers or []
        rows = rows or []

        _set_bg(self.slide, self.c.bg_light)

        # 标题
        _add_text(
            self.slide,
            self.g.margin_x, 0.5, 10, 0.9,
            title,
            size=self.t.h1, color=self.c.text_on_light, bold=True,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.margin_x, 1.4, 1.5, 0.05,
            fill=self.c.accent,
        )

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

        # 表头
        for ci in range(n_cols):
            hx = table_x + ci * col_w
            if ci == highlight_col:
                hbg = self.c.accent
                hcolor = "#FFFFFF"
            elif ci == 0:
                hbg = self.c.primary
                hcolor = "#FFFFFF"
            else:
                hbg = darken(self.c.card_bg, 0.08)
                hcolor = self.c.text_on_light

            _add_shape(
                self.slide, MSO_SHAPE.RECTANGLE,
                hx, table_y, col_w, header_h,
                fill=hbg,
            )
            _add_text(
                self.slide,
                hx, table_y + 0.12, col_w, header_h - 0.24,
                headers[ci],
                size=self.t.body, color=hcolor, bold=True,
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

        # 数据行
        for ri, row in enumerate(rows):
            ry = table_y + header_h + ri * row_h
            rbg = self.c.bg_light if ri % 2 == 0 else self.c.card_bg

            for ci in range(n_cols):
                rx = table_x + ci * col_w

                # 单元格背景
                cell_bg = rbg
                if ci == highlight_col:
                    cell_bg = lighten(self.c.accent, 0.85)
                _add_shape(
                    self.slide, MSO_SHAPE.RECTANGLE,
                    rx, ry, col_w, row_h,
                    fill=cell_bg,
                )

                if ci == 0:
                    # 特性名称
                    _add_text(
                        self.slide,
                        rx + 0.2, ry + 0.1, col_w - 0.4, row_h - 0.2,
                        row[0] if isinstance(row, (list, tuple)) else str(row),
                        size=self.t.body, color=self.c.text_on_light, bold=True,
                        font_cn=self.t.font_cn, font_en=self.t.font_en,
                    )
                else:
                    # 对比值
                    values = row[1] if isinstance(row, (list, tuple)) and len(row) > 1 else []
                    idx = ci - 1
                    has = values[idx] if idx < len(values) else False
                    symbol = "\u2713" if has else "\u2717"
                    sym_color = self.c.success if has else self.c.text_muted
                    if ci == highlight_col:
                        sym_color = self.c.accent if has else self.c.text_muted
                    _add_text(
                        self.slide,
                        rx, ry + 0.08, col_w, row_h - 0.16,
                        symbol,
                        size=self.t.body_lg, color=sym_color, bold=True,
                        align=PP_ALIGN.CENTER,
                        font_cn=self.t.font_cn, font_en=self.t.font_en,
                    )

        # 底部边框线
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            table_x, table_y + header_h + n_rows * row_h,
            table_w, 0.04,
            fill=self.c.accent,
        )


# ============================================================
# 9. Quote Layout - 引用/证言
# ============================================================

class QuoteLayout(BaseLayout):
    """
    引用布局：大字引用 + 来源
    视觉焦点：引号标记 + 引用文字
    """

    def render(self, quote="", author="", source="", dark=False):
        if dark:
            _set_bg(self.slide, self.c.bg_dark)
            text_color = self.c.text_on_dark
            muted_color = lighten(self.c.text_on_dark, 0.3)
        else:
            _set_bg(self.slide, self.c.bg_light)
            text_color = self.c.text_on_light
            muted_color = self.c.text_muted

        qw = 8.5
        qx = self.g.center_x(qw)

        # 大引号
        _add_text(
            self.slide,
            qx - 0.3, 1.3, qw, 1.0,
            "\u201C",
            size=80, color=self.c.accent, bold=True,
            align=PP_ALIGN.LEFT,
            font_en="Georgia",
            line_mult=1.0,
        )

        # 引用文字
        _add_text(
            self.slide,
            qx, 2.3, qw, 2.2,
            quote,
            size=self.t.h2, color=text_color,
            align=PP_ALIGN.LEFT,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=1.4,
        )

        # 强调线
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            qx, 4.8, 1.2, 0.05,
            fill=self.c.accent,
        )

        # 作者
        if author:
            _add_text(
                self.slide,
                qx, 5.1, qw, 0.45,
                author,
                size=self.t.body_lg, color=muted_color, bold=True,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

        # 来源
        if source:
            _add_text(
                self.slide,
                qx, 5.55, qw, 0.35,
                source,
                size=self.t.caption, color=self.c.text_muted,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )


# ============================================================
# 10. Section Layout - 章节分隔
# ============================================================

class SectionLayout(BaseLayout):
    """
    章节分隔布局：深色背景 + 章节编号 + 标题
    用于路演PPT的逻辑分段
    """

    def render(self, section_num="", title="", subtitle=""):
        _set_bg(self.slide, self.c.bg_dark)

        # 装饰圆
        _add_shape(
            self.slide, MSO_SHAPE.OVAL,
            -1.5, -1.5, 4.0, 4.0,
            fill=lighten(self.c.bg_dark, 0.15),
        )
        _add_shape(
            self.slide, MSO_SHAPE.OVAL,
            11.0, 5.0, 3.5, 3.5,
            fill=self.c.accent_muted,
        )

        # 章节编号
        if section_num:
            nw = 4.0
            _add_text(
                self.slide,
                self.g.center_x(nw), 2.3, nw, 0.6,
                section_num,
                size=self.t.caption, color=self.c.accent, bold=True,
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
                line_mult=1.0,
            )

        # 章节标题
        tw = 10.0
        ty = 2.9 if section_num else 2.5
        _add_text(
            self.slide,
            self.g.center_x(tw), ty, tw, 1.3,
            title,
            size=self.t.hero, color=self.c.text_on_dark, bold=True,
            align=PP_ALIGN.CENTER,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )

        # 强调线
        lw = 1.5
        ly = ty + 1.5
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.center_x(lw), ly, lw, 0.05,
            fill=self.c.accent,
        )

        # 副标题
        if subtitle:
            sw = 8.0
            _add_text(
                self.slide,
                self.g.center_x(sw), ly + 0.3, sw, 0.6,
                subtitle,
                size=self.t.h3, color=lighten(self.c.text_on_dark, 0.3),
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )


# ============================================================
# 11. Chart Layout - 图表展示
# ============================================================

class ChartLayout(BaseLayout):
    """
    图表布局：标题 + 图表图片 + 可选洞察卡片
    视觉焦点：图表数据可视化

    layout:
      "full"    - 图表占满内容区
      "left"    - 图表左侧(7栏) + 洞察右侧(5栏)
    """

    def render(self, title="", chart_path="", subtitle="",
               insights=None, layout="full"):
        insights = insights or []

        _set_bg(self.slide, self.c.bg_light)

        # 标题
        _add_text(
            self.slide,
            self.g.margin_x, 0.4, 10, 0.85,
            title,
            size=self.t.h1, color=self.c.text_on_light, bold=True,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.margin_x, 1.3, 1.5, 0.05,
            fill=self.c.accent,
        )

        if subtitle:
            _add_text(
                self.slide,
                self.g.margin_x, 1.55, self.g.content_w, 0.4,
                subtitle,
                size=self.t.body, color=self.c.text_secondary,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
            )

        if not chart_path:
            return

        if layout == "left" and insights:
            # 图表左侧 7 栏
            chart_w = self.g.span_w(7)
            chart_x = self.g.margin_x
            chart_y = 2.1
            chart_h = 4.8

            self.slide.shapes.add_picture(
                chart_path, Inches(chart_x), Inches(chart_y),
                Inches(chart_w), Inches(chart_h),
            )

            # 洞察卡片右侧 5 栏
            ins_x = self.g.col_x(7) + self.g.gutter
            ins_y = 2.3
            ins_w = self.g.span_w(5) - self.s.sm

            for idx, insight in enumerate(insights):
                iy = ins_y + idx * 1.1

                card = _add_shape(
                    self.slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                    ins_x, iy, ins_w, 0.95,
                    fill=self.c.card_bg, radius=0.06,
                )
                _add_shadow(card, blur=4, dist=1, alpha=8)

                # 洞察标题
                _add_text(
                    self.slide,
                    ins_x + 0.2, iy + 0.08, ins_w - 0.4, 0.4,
                    insight.get("title", ""),
                    size=self.t.body, color=self.c.text_on_light, bold=True,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                )
                # 洞察描述
                _add_text(
                    self.slide,
                    ins_x + 0.2, iy + 0.5, ins_w - 0.4, 0.4,
                    insight.get("desc", ""),
                    size=self.t.small, color=self.c.text_muted,
                    font_cn=self.t.font_cn, font_en=self.t.font_en,
                )
        else:
            # 图表全宽居中
            chart_w = self.g.content_w * 0.9
            chart_x = self.g.center_x(chart_w)
            chart_y = 1.8
            chart_h = 5.2

            self.slide.shapes.add_picture(
                chart_path, Inches(chart_x), Inches(chart_y),
                Inches(chart_w), Inches(chart_h),
            )


# ============================================================
# 12. Image Hero Layout - 全幅图片 + 文字覆盖
# ============================================================

class ImageHeroLayout(BaseLayout):
    """
    全幅图片布局：背景图 + 半透明遮罩 + 文字
    视觉焦点：大图冲击 + 简洁文字
    """

    def render(self, title="", subtitle="", image_path="",
               dark_overlay=True, overlay_alpha=0.45):
        if image_path:
            # 全幅背景图
            self.slide.shapes.add_picture(
                image_path,
                Inches(0), Inches(0),
                Inches(SLIDE_W), Inches(SLIDE_H),
            )

        if dark_overlay:
            # 半透明遮罩
            overlay = _add_shape(
                self.slide, MSO_SHAPE.RECTANGLE,
                0, 0, SLIDE_W, SLIDE_H,
                fill=self.c.bg_dark,
            )
            # 通过XML设置透明度
            spPr = overlay._element.spPr
            # 移除solidFill，用带alpha的替换
            for child in list(spPr):
                if child.tag.endswith('solidFill') or child.tag.endswith('}solidFill'):
                    spPr.remove(child)
            solidFill = spPr.makeelement(qn('a:solidFill'), {})
            srgbClr = solidFill.makeelement(qn('a:srgbClr'), {
                'val': self.c.bg_dark.lstrip('#')
            })
            alpha_val = int(overlay_alpha * 1000)
            alphaEl = srgbClr.makeelement(qn('a:alpha'), {'val': str(alpha_val)})
            srgbClr.append(alphaEl)
            solidFill.append(srgbClr)
            spPr.append(solidFill)

        # 标题
        tw = 10.0
        _add_text(
            self.slide,
            self.g.center_x(tw), 2.5, tw, 1.2,
            title,
            size=self.t.hero, color=self.c.text_on_dark, bold=True,
            align=PP_ALIGN.CENTER,
            font_cn=self.t.font_cn, font_en=self.t.font_en,
            line_mult=self.t.line_title,
        )

        # 强调线
        lw = 2.0
        _add_shape(
            self.slide, MSO_SHAPE.RECTANGLE,
            self.g.center_x(lw), 3.9, lw, 0.06,
            fill=self.c.accent,
        )

        # 副标题
        if subtitle:
            sw = 8.0
            _add_text(
                self.slide,
                self.g.center_x(sw), 4.2, sw, 0.8,
                subtitle,
                size=self.t.h3, color=lighten(self.c.text_on_dark, 0.2),
                align=PP_ALIGN.CENTER,
                font_cn=self.t.font_cn, font_en=self.t.font_en,
                line_mult=self.t.line_body,
            )
