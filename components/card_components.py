"""
卡片组件 — 从 Layout 类提取的可复用卡片渲染器

组件:
  - StatCards:     暗色统计卡片 (Problem Layout)
  - MetricCards:   亮色指标卡片 (Data Layout)
  - FeatureCards:  图标特性卡片 (Solution Layout)
  - TeamCards:     团队成员卡片 (Team Layout)
"""

from composition import Component, StyleOverride
from page_templates import Region
from render_helpers import add_text, add_shape, add_shadow, center_in_region
from design_system import hex_to_rgb, lighten, darken, SLIDE_W, SLIDE_H
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


class StatCards(Component):
    """暗色统计卡片 — 大数值 + 标签 + 进度条 + 连接符"""

    name = "stat_cards"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               stats=None, **kwargs) -> float:
        """
        渲染暗色统计卡片行

        Args:
            stats: [{"value": "78%", "label": "市场占有率"}, ...]
        """
        stats = stats or []
        if not stats:
            return region.y

        n = len(stats)
        card_gap = ds.spacing.lg
        card_w = (region.w - (n - 1) * card_gap) / n
        card_h = 2.5

        for i, stat in enumerate(stats):
            cx = region.x + i * (card_w + card_gap)
            cy = region.y

            # 卡片背景
            if fr:
                fr.render_card_dark(cx, cy, card_w, card_h)
            else:
                card = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                cx, cy, card_w, card_h,
                                fill=ds.colors.card_bg_dark, radius=0.08)
                add_shadow(card, blur=10, dist=3, alpha=15)

            # 统计值
            add_text(slide, cx, cy + 0.35, card_w, 1.2,
                    stat.get("value", ""),
                    size=ds.typography.stat,
                    color=ds.colors.accent,
                    bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en,
                    line_mult=ds.typography.line_stat)

            # 标签
            add_text(slide, cx, cy + 1.6, card_w, 0.6,
                    stat.get("label", ""),
                    size=ds.typography.body,
                    color=lighten(ds.colors.text_on_dark, 0.3),
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en)

            # 迷你进度条
            bar_x = cx + 0.2
            bar_w = card_w - 0.4
            bar_y = cy + 2.25
            bar_h = 0.06
            add_shape(slide, MSO_SHAPE.RECTANGLE, bar_x, bar_y, bar_w, bar_h,
                     fill=lighten(ds.colors.accent, 0.7))
            add_shape(slide, MSO_SHAPE.RECTANGLE, bar_x, bar_y, bar_w * 0.7, bar_h,
                     fill=ds.colors.accent)

            # 卡片间连接符
            if i < n - 1:
                connector_x = cx + card_w + card_gap * 0.15
                connector_y = cy + card_h / 2 - 0.15
                add_text(slide, connector_x, connector_y, card_gap * 0.7, 0.3,
                        "›", size=20, color=lighten(ds.colors.accent, 0.5), bold=True,
                        align=PP_ALIGN.CENTER,
                        font_cn=ds.typography.font_cn,
                        font_en=ds.typography.font_en,
                        line_mult=1.0)

        return region.y + card_h


class MetricCards(Component):
    """亮色指标卡片 — 数值 + 标签 + 进度条 + 变化指示器"""

    name = "metric_cards"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               metrics=None, **kwargs) -> float:
        """
        渲染亮色指标卡片行

        Args:
            metrics: [{"value": "10M+", "label": "用户量", "change": "+150%"}, ...]
        """
        metrics = metrics or []
        if not metrics:
            return region.y

        n = len(metrics)
        card_gap = ds.spacing.lg
        card_w = (region.w - (n - 1) * card_gap) / n
        card_h = 2.8

        for i, m in enumerate(metrics):
            mx = region.x + i * (card_w + card_gap)
            my = region.y

            # 卡片背景
            if fr:
                fr.render_card(mx, my, card_w, card_h)
            else:
                card = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                mx, my, card_w, card_h,
                                fill=ds.colors.card_bg, radius=0.06)
                add_shadow(card, blur=6, dist=2, alpha=10)

            # 数值
            add_text(slide, mx, my + 0.25, card_w, 1.0,
                    m.get("value", ""),
                    size=ds.typography.stat,
                    color=ds.colors.accent,
                    bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en,
                    line_mult=ds.typography.line_stat)

            # 标签
            add_text(slide, mx, my + 1.3, card_w, 0.5,
                    m.get("label", ""),
                    size=ds.typography.body,
                    color=ds.colors.text_muted,
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en)

            # 迷你进度条背景
            bar_x = mx + 0.2
            bar_w = card_w - 0.4
            bar_y = my + 1.9
            bar_h = 0.07
            add_shape(slide, MSO_SHAPE.RECTANGLE, bar_x, bar_y, bar_w, bar_h,
                     fill=lighten(ds.colors.accent, 0.8))

            # 计算进度
            pct = 0.5
            change = m.get("change", "")
            if change:
                try:
                    pct = min(1.0, abs(float(change.replace('+', '').replace('%', '').replace('x', ''))) / 200)
                except (ValueError, AttributeError):
                    pct = 0.5

            # 进度条前景
            add_shape(slide, MSO_SHAPE.RECTANGLE, bar_x, bar_y, bar_w * max(0.1, pct), bar_h,
                     fill=ds.colors.accent)

            # 变化值
            if change:
                up = change.startswith("+") or change.startswith("^")
                ch_color = ds.colors.success if up else ds.colors.error
                arrow_sym = "▲" if up else "▼"
                add_text(slide, mx, my + 2.15, card_w, 0.35,
                        f"{arrow_sym} {change}",
                        size=ds.typography.caption,
                        color=ch_color,
                        bold=True,
                        align=PP_ALIGN.CENTER,
                        font_cn=ds.typography.font_cn,
                        font_en=ds.typography.font_en)

            # 顶部装饰线
            add_shape(slide, MSO_SHAPE.RECTANGLE,
                     mx + 0.3, my + 0.08, card_w - 0.6, 0.04,
                     fill=ds.colors.accent)

        return region.y + card_h


class FeatureCards(Component):
    """图标特性卡片 — 圆形图标 + 标题 + 描述 + 箭头 + 流程线"""

    name = "feature_cards"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               features=None, **kwargs) -> float:
        """
        渲染特性卡片行

        Args:
            features: [{"icon": "🎯", "title": "精准定位", "desc": "详细描述"}, ...]
        """
        features = features or []
        if not features:
            return region.y

        n = len(features)
        card_gap = ds.spacing.xl
        arrow_gap = 0.35
        card_w = min(3.5, (region.w - (n - 1) * (card_gap + arrow_gap)) / n)
        card_h = 3.8
        cards_total_w = n * card_w + (n - 1) * (card_gap + arrow_gap)
        start_x = center_in_region(region, cards_total_w)
        start_y = region.y

        for i, feat in enumerate(features):
            fx = start_x + i * (card_w + card_gap + arrow_gap)
            fy = start_y

            # 卡片背景
            if fr:
                fr.render_card(fx, fy, card_w, card_h)
            else:
                card = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                fx, fy, card_w, card_h,
                                fill=ds.colors.card_bg, radius=0.06)
                add_shadow(card, blur=8, dist=3, alpha=12)

            # 图标
            icon_d = 0.7
            icon_x = fx + (card_w - icon_d) / 2
            icon_y = fy + 0.4
            if fr:
                fr.render_icon(feat.get("icon", ""), icon_x + icon_d / 2, icon_y, icon_d)
            else:
                add_shape(slide, MSO_SHAPE.OVAL, icon_x, icon_y, icon_d, icon_d, fill=ds.colors.accent)
                add_text(slide, icon_x, icon_y + 0.08, icon_d, icon_d - 0.15,
                        feat.get("icon", ""),
                        size=22, color="#FFFFFF", bold=True,
                        align=PP_ALIGN.CENTER,
                        font_cn=ds.typography.font_cn,
                        font_en=ds.typography.font_en,
                        line_mult=1.0)

            # 标题
            add_text(slide, fx + 0.25, fy + 1.3, card_w - 0.5, 0.6,
                    feat.get("title", ""),
                    size=ds.typography.h3,
                    color=ds.colors.text_on_light,
                    bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en)

            # 描述
            add_text(slide, fx + 0.25, fy + 2.0, card_w - 0.5, 1.5,
                    feat.get("desc", ""),
                    size=ds.typography.body,
                    color=ds.colors.text_muted,
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en,
                    line_mult=ds.typography.line_body)

            # 箭头连接器
            if i < n - 1:
                ax = fx + card_w + 0.05
                ay = fy + card_h / 2
                if fr:
                    fr.render_chevron_arrow(ax, ay, arrow_gap - 0.05, 0.35,
                                          color=lighten(ds.colors.accent, 0.4))
                else:
                    add_shape(slide, MSO_SHAPE.CHEVRON,
                             ax, ay - 0.175, arrow_gap - 0.05, 0.35,
                             fill=lighten(ds.colors.accent, 0.4))

        # 底部流程线
        if n >= 2:
            flow_y = start_y + card_h + 0.25
            add_shape(slide, MSO_SHAPE.RECTANGLE,
                     start_x, flow_y, cards_total_w, 0.04,
                     fill=lighten(ds.colors.accent, 0.3))
            add_shape(slide, MSO_SHAPE.OVAL,
                     start_x - 0.06, flow_y - 0.04, 0.12, 0.12,
                     fill=ds.colors.accent)
            add_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                     start_x + cards_total_w - 0.01, flow_y - 0.08, 0.16, 0.16,
                     fill=ds.colors.accent)

        return region.y + card_h + 0.3


class TeamCards(Component):
    """团队成员卡片 — 头像 + 名字 + 角色 + 简介"""

    name = "team_cards"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               members=None, **kwargs) -> float:
        """
        渲染团队成员卡片网格

        Args:
            members: [{"name": "张三", "role": "CEO", "bio": "简介", "color": "#00D4AA"}, ...]
        """
        members = members or []
        if not members:
            return region.y

        n = len(members)
        cols = min(n, 4)
        rows_count = (n + cols - 1) // cols
        card_gap_x = ds.spacing.xl
        card_gap_y = ds.spacing.lg
        card_w = min(2.8, (region.w - (cols - 1) * card_gap_x) / cols)
        card_h = min(3.2, (region.h - (rows_count - 1) * card_gap_y) / rows_count)
        cards_total_w = cols * card_w + (cols - 1) * card_gap_x
        start_x = center_in_region(region, cards_total_w)
        start_y = region.y

        for i, member in enumerate(members):
            row, col = divmod(i, cols)
            mx = start_x + col * (card_w + card_gap_x)
            my = start_y + row * (card_h + card_gap_y)

            # 卡片背景
            if fr:
                fr.render_card(mx, my, card_w, card_h)
            else:
                card = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                mx, my, card_w, card_h,
                                fill=ds.colors.card_bg, radius=0.06)
                add_shadow(card, blur=6, dist=2, alpha=10)

            # 头像圆圈
            avatar_d = min(0.9, card_w * 0.3)
            avatar_x = mx + (card_w - avatar_d) / 2
            avatar_y = my + 0.3
            avatar_color = member.get("color", ds.colors.accent)
            add_shape(slide, MSO_SHAPE.OVAL, avatar_x, avatar_y, avatar_d, avatar_d, fill=avatar_color)

            # 头像首字母
            name = member.get("name", "")
            add_text(slide, avatar_x, avatar_y + 0.12, avatar_d, avatar_d - 0.25,
                    name[:1] if name else "?",
                    size=24, color="#FFFFFF", bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en,
                    line_mult=1.0)

            # 名字
            add_text(slide, mx + 0.15, my + 1.35, card_w - 0.3, 0.45,
                    name,
                    size=ds.typography.h3,
                    color=ds.colors.text_on_light,
                    bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en)

            # 角色
            add_text(slide, mx + 0.15, my + 1.8, card_w - 0.3, 0.35,
                    member.get("role", ""),
                    size=ds.typography.caption,
                    color=ds.colors.accent,
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en)

            # 简介
            if member.get("bio"):
                add_text(slide, mx + 0.15, my + 2.2, card_w - 0.3, 0.7,
                        member.get("bio", ""),
                        size=ds.typography.small,
                        color=ds.colors.text_muted,
                        align=PP_ALIGN.CENTER,
                        font_cn=ds.typography.font_cn,
                        font_en=ds.typography.font_en,
                        line_mult=ds.typography.line_body)

        # 返回网格底部
        total_h = rows_count * card_h + (rows_count - 1) * card_gap_y
        return region.y + total_h
