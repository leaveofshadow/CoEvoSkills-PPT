"""
Media Components — 图片、图表、洞察卡片

从 layouts.py 提取的可复用媒体组件。
每个组件继承自 composition.Component，在指定 Region 内渲染。
"""

from composition import Component
from page_templates import Region
from render_helpers import add_text, add_shape, add_shadow, center_in_region
from design_system import hex_to_rgb, lighten, darken, SLIDE_W, SLIDE_H
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from pptx.oxml.ns import qn


class ChartImage(Component):
    """
    图表图片组件

    Parameters:
        chart_path: 图片文件路径
        layout: 布局模式 ("full" 或 "left")
    """
    name = "chart_image"

    def render(self, slide, region: Region, ds, fr, style=None, chart_path="", layout="full", **kwargs):
        if not chart_path:
            return region.y

        if layout == "full":
            chart_w = region.w * 0.9
            chart_x = center_in_region(region, chart_w)
            chart_y = region.y + 0.3
            chart_h = region.h - 0.6
            slide.shapes.add_picture(chart_path, Inches(chart_x), Inches(chart_y), Inches(chart_w), Inches(chart_h))
            return chart_y + chart_h
        else:  # layout == "left"
            chart_w = region.w * 0.7
            chart_x = region.x
            chart_y = region.y + 0.3
            chart_h = region.h - 0.6
            slide.shapes.add_picture(chart_path, Inches(chart_x), Inches(chart_y), Inches(chart_w), Inches(chart_h))
            return chart_y + chart_h


class HeroImage(Component):
    """
    全屏英雄图组件

    Parameters:
        image_path: 图片文件路径
        title: 主标题
        subtitle: 副标题
        dark_overlay: 是否添加暗色遮罩
        overlay_alpha: 遮罩透明度
    """
    name = "hero_image"

    def render(self, slide, region: Region, ds, fr, style=None, image_path="", title="",
               subtitle="", dark_overlay=True, overlay_alpha=0.45, **kwargs):
        # 全屏图片
        if image_path:
            slide.shapes.add_picture(image_path, Inches(region.x), Inches(region.y), Inches(region.w), Inches(region.h))

        # 暗色遮罩
        if dark_overlay:
            overlay = add_shape(slide, MSO_SHAPE.RECTANGLE, region.x, region.y, region.w, region.h, fill=ds.colors.bg_dark)
            spPr = overlay._element.spPr
            for child in list(spPr):
                if child.tag.endswith('solidFill') or child.tag.endswith('}solidFill'):
                    spPr.remove(child)
            solidFill = spPr.makeelement(qn('a:solidFill'), {})
            srgbClr = solidFill.makeelement(qn('a:srgbClr'), {'val': ds.colors.bg_dark.lstrip('#')})
            alphaEl = srgbClr.makeelement(qn('a:alpha'), {'val': str(int(overlay_alpha * 1000))})
            srgbClr.append(alphaEl)
            solidFill.append(srgbClr)
            spPr.append(solidFill)

        # 主标题
        if title:
            tw = min(10.0, region.w - 1.0)
            tx = center_in_region(region, tw)
            ty = region.y + region.h * 0.3
            add_text(slide, tx, ty, tw, 1.2, title,
                    size=ds.typography.hero, color=ds.colors.text_on_dark, bold=True,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                    line_mult=ds.typography.line_title)

        # 强调条
        lw = 2.0
        lx = center_in_region(region, lw)
        ly = region.y + region.h * 0.5
        if fr:
            fr.render_accent_bar(lx, ly, lw)
        else:
            add_shape(slide, MSO_SHAPE.RECTANGLE, lx, ly, lw, 0.06, fill=ds.colors.accent)

        # 副标题
        if subtitle:
            sw = min(8.0, region.w - 2.0)
            sx = center_in_region(region, sw)
            sy = ly + 0.3
            add_text(slide, sx, sy, sw, 0.8, subtitle,
                    size=ds.typography.h3, color=lighten(ds.colors.text_on_dark, 0.2),
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                    line_mult=ds.typography.line_body)

        return region.y + region.h


class InsightCards(Component):
    """
    洞察卡片组件

    Parameters:
        insights: 列表，每项包含 "title" 和 "desc"
    """
    name = "insight_cards"

    def render(self, slide, region: Region, ds, fr, style=None, insights=None, **kwargs):
        if not insights:
            return region.y

        n = len(insights)
        if n == 0:
            return region.y

        card_h = 0.95
        card_gap = 0.15
        current_y = region.y

        for idx, insight in enumerate(insights):
            iy = current_y + idx * (card_h + card_gap)

            # 卡片背景
            if fr:
                fr.render_card(region.x, iy, region.w, card_h)
            else:
                card = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                region.x, iy, region.w, card_h, fill=ds.colors.card_bg, radius=0.06)
                add_shadow(card, blur=4, dist=1, alpha=8)

            # 标题
            add_text(slide, region.x + 0.2, iy + 0.08, region.w - 0.4, 0.4,
                    insight.get("title", ""), size=ds.typography.body, color=ds.colors.text_on_light, bold=True,
                    font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            # 描述
            add_text(slide, region.x + 0.2, iy + 0.5, region.w - 0.4, 0.4,
                    insight.get("desc", ""), size=ds.typography.small, color=ds.colors.text_muted,
                    font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

        bottom_y = current_y + n * (card_h + card_gap)
        return bottom_y
