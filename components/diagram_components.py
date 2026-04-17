"""
Diagram Components — 时间线、流程、漏斗、循环、金字塔、矩阵

从 layouts.py 提取的可复用图表组件。
每个组件继承自 composition.Component，在指定 Region 内渲染。
"""

from composition import Component
from page_templates import Region
from render_helpers import add_text, add_shape, add_shadow, center_in_region
from design_system import hex_to_rgb, lighten, darken, SLIDE_W, SLIDE_H
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import math


class TimelineBar(Component):
    """
    时间线条形图组件

    Parameters:
        milestones: 列表，每项包含 "date", "title", 可选 "desc", "highlight"
    """
    name = "timeline_bar"

    def render(self, slide, region: Region, ds, fr, style=None, milestones=None, **kwargs):
        if not milestones:
            return region.y

        n = len(milestones)
        if n == 0:
            return region.y

        line_y = region.y + (region.h * 0.45)
        pad = 0.8
        line_x1 = region.x + pad
        line_x2 = region.x + region.w - pad

        # 主连接线（分段绘制，节点间用箭头）
        spacing = (line_x2 - line_x1) / (n - 1) if n > 1 else 0

        # 绘制节点间的连接线和箭头
        for i in range(n - 1):
            seg_x1 = line_x1 + i * spacing + 0.2
            seg_x2 = line_x1 + (i + 1) * spacing - 0.2
            add_shape(slide, MSO_SHAPE.RECTANGLE, seg_x1, line_y - 0.02, seg_x2 - seg_x1, 0.04,
                     fill=lighten(ds.colors.accent, 0.4))
            # 小箭头头
            tri_s = 0.14
            add_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                     seg_x2 - tri_s, line_y - tri_s / 2, tri_s, tri_s,
                     fill=ds.colors.accent)

        marker_d = 0.3
        for i, ms in enumerate(milestones):
            cx = line_x1 + i * spacing
            is_highlight = ms.get("highlight", False)

            # 高亮里程碑用更大的圆环
            if is_highlight:
                outer_d = marker_d * 1.6
                add_shape(slide, MSO_SHAPE.OVAL, cx - outer_d / 2, line_y - outer_d / 2 + 0.02,
                         outer_d, outer_d, fill=lighten(ds.colors.accent, 0.3))
                add_shape(slide, MSO_SHAPE.OVAL, cx - marker_d / 2, line_y - marker_d / 2 + 0.02,
                         marker_d, marker_d, fill=ds.colors.accent)
            else:
                add_shape(slide, MSO_SHAPE.OVAL, cx - marker_d / 2, line_y - marker_d / 2 + 0.02,
                         marker_d, marker_d, fill=ds.colors.accent)

            inner_d = marker_d * 0.45
            add_shape(slide, MSO_SHAPE.OVAL, cx - inner_d / 2, line_y - inner_d / 2 + 0.02,
                     inner_d, inner_d, fill=ds.colors.bg_light)

            # 日期
            add_text(slide, cx - 0.9, line_y - 0.85, 1.8, 0.45, ms.get("date", ""),
                    size=ds.typography.caption, color=ds.colors.accent, bold=True,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            # 标题
            title_color = ds.colors.text_on_light if not is_highlight else ds.colors.accent
            add_text(slide, cx - 0.9, line_y + 0.35, 1.8, 0.45, ms.get("title", ""),
                    size=ds.typography.body, color=title_color, bold=True,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            # 描述
            desc = ms.get("desc", "")
            if desc:
                add_text(slide, cx - 0.9, line_y + 0.8, 1.8, 0.5, desc,
                        size=ds.typography.small, color=ds.colors.text_muted,
                        align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

        # 起始点
        add_shape(slide, MSO_SHAPE.OVAL, line_x1 - 0.1, line_y - 0.08, 0.2, 0.2, fill=ds.colors.accent)

        # 终点箭头
        add_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                 line_x2 - 0.08, line_y - 0.08, 0.2, 0.16, fill=ds.colors.accent)

        return line_y + 1.5


class ProcessFlow(Component):
    """
    流程箭头图组件

    Parameters:
        steps: 列表，每项包含 "title", 可选 "num", "desc"
    """
    name = "process_flow"

    def render(self, slide, region: Region, ds, fr, style=None, steps=None, **kwargs):
        if not steps:
            return region.y

        n = len(steps)
        if n == 0:
            return region.y

        # 计算卡片尺寸
        arrow_gap = 0.5
        card_w = min(2.6, (region.w - (n - 1) * arrow_gap) / n)
        card_h = 2.2
        cards_total_w = n * card_w + (n - 1) * arrow_gap
        start_x = center_in_region(region, cards_total_w)
        start_y = region.y + 0.3

        for i, step in enumerate(steps):
            sx = start_x + i * (card_w + arrow_gap)
            sy = start_y

            # 卡片背景
            if fr:
                fr.render_card(sx, sy, card_w, card_h)
            else:
                card = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                                sx, sy, card_w, card_h, fill=ds.colors.card_bg, radius=0.06)
                add_shadow(card, blur=6, dist=2, alpha=10)

            # 序号圆圈
            circle_d = 0.4
            circle_x = sx + (card_w - circle_d) / 2
            circle_y = sy + 0.2
            add_shape(slide, MSO_SHAPE.OVAL,
                     circle_x, circle_y, circle_d, circle_d, fill=ds.colors.accent)

            num_text = step.get("num", str(i + 1).zfill(2))
            add_text(slide, circle_x, circle_y + 0.04, circle_d, circle_d - 0.08,
                    num_text, size=12, color="#FFFFFF", bold=True,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en, line_mult=1.0)

            # 步骤标题
            add_text(slide, sx + 0.1, sy + 0.75, card_w - 0.2, 0.5,
                    step.get("title", ""), size=ds.typography.body, color=ds.colors.text_on_light, bold=True,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            # 步骤描述
            desc = step.get("desc", "")
            if desc:
                add_text(slide, sx + 0.1, sy + 1.3, card_w - 0.2, 0.7,
                        desc, size=ds.typography.small, color=ds.colors.text_muted,
                        align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                        line_mult=ds.typography.line_body)

            # 箭头连接器（最后一个不需要）
            if i < n - 1:
                arrow_x = sx + card_w + 0.05
                arrow_y = sy + card_h / 2
                if fr:
                    fr.render_chevron_arrow(arrow_x, arrow_y, arrow_gap - 0.1, 0.35,
                                          color=lighten(ds.colors.accent, 0.3))
                else:
                    add_shape(slide, MSO_SHAPE.CHEVRON,
                             arrow_x, arrow_y - 0.175, arrow_gap - 0.1, 0.35,
                             fill=lighten(ds.colors.accent, 0.3))

        # 底部流程线
        if n >= 2:
            flow_label_y = start_y + card_h + 0.3
            lw = cards_total_w
            add_shape(slide, MSO_SHAPE.RECTANGLE,
                     start_x, flow_label_y, lw, 0.04, fill=lighten(ds.colors.accent, 0.3))
            # 起始标记
            add_shape(slide, MSO_SHAPE.OVAL,
                     start_x - 0.08, flow_label_y - 0.06, 0.16, 0.16, fill=ds.colors.accent)
            # 结束箭头
            add_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                     start_x + lw - 0.01, flow_label_y - 0.1, 0.2, 0.2, fill=ds.colors.accent)

        return flow_label_y if n >= 2 else start_y + card_h


class FunnelDiagram(Component):
    """
    漏斗图组件

    Parameters:
        stages: 列表，每项包含 "label", 可选 "value", "pct"
    """
    name = "funnel_diagram"

    def render(self, slide, region: Region, ds, fr, style=None, stages=None, **kwargs):
        if not stages:
            return region.y

        n = len(stages)
        if n == 0:
            return region.y

        max_w = region.w * 0.75
        min_w = max_w * 0.3
        layer_h = min(1.1, region.h / n)
        gap = 0.12
        start_y = region.y

        for i, stage in enumerate(stages):
            # 宽度从大到小
            pct = stage.get("pct", 100)
            if i == 0:
                w = max_w
            else:
                w = max(min_w, max_w * (pct / stages[0].get("pct", 100)))

            ly = start_y + i * (layer_h + gap)
            # 颜色从深到浅
            lighten_factor = i * 0.12
            color = lighten(ds.colors.primary, lighten_factor)

            # 居中矩形
            cx = region.x + region.w / 2
            rx = cx - w / 2

            add_shape(slide, MSO_SHAPE.RECTANGLE,
                     rx, ly, w, layer_h, fill=color)

            # 左侧标签
            add_text(slide, rx + 0.3, ly + 0.1, w * 0.5, layer_h - 0.2,
                    stage.get("label", ""), size=ds.typography.body, color="#FFFFFF", bold=True,
                    font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            # 右侧数值
            value = stage.get("value", "")
            if value:
                add_text(slide, rx + w * 0.55, ly + 0.1, w * 0.4, layer_h - 0.2,
                        value, size=ds.typography.body_lg, color="#FFFFFF", bold=True,
                        align=PP_ALIGN.RIGHT, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            # 右侧百分比标注
            if pct and pct < 100:
                pct_text = f"{pct}%"
                add_text(slide, rx + w + 0.2, ly + 0.1, 1.5, layer_h - 0.2,
                        pct_text, size=ds.typography.small, color=ds.colors.accent, bold=True,
                        font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            # 层间箭头
            if i < n - 1:
                arrow_y = ly + layer_h + gap / 2
                tri_s = 0.18
                add_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                         cx - tri_s / 2, arrow_y - tri_s / 2, tri_s, tri_s,
                         fill=lighten(ds.colors.accent, 0.4))

        # 左侧纵轴标注
        if n >= 2:
            axis_x = region.x
            axis_y1 = start_y
            axis_y2 = start_y + (n - 1) * (layer_h + gap) + layer_h
            add_shape(slide, MSO_SHAPE.RECTANGLE,
                     axis_x, axis_y1, 0.04, axis_y2 - axis_y1, fill=ds.colors.accent)
            add_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                     axis_x - 0.08, axis_y2, 0.2, 0.2, fill=ds.colors.accent)

        return axis_y2 if n >= 2 else start_y + n * (layer_h + gap)


class CycleDiagram(Component):
    """
    循环流程图组件

    Parameters:
        center: 中心节点文字
        items: 列表，每项包含 "label"
    """
    name = "cycle_diagram"

    def render(self, slide, region: Region, ds, fr, style=None, center="", items=None, **kwargs):
        if not items:
            return region.y

        n = len(items)
        if n == 0:
            return region.y

        # 圆心和半径
        cx = region.x + region.w / 2
        cy = region.y + region.h / 2
        r = min(region.w, region.h) * 0.3
        node_r = 0.55

        # 中心节点
        if center:
            center_r = 0.8
            add_shape(slide, MSO_SHAPE.OVAL,
                     cx - center_r, cy - center_r, center_r * 2, center_r * 2,
                     fill=ds.colors.primary)
            add_text(slide, cx - center_r, cy - 0.2, center_r * 2, 0.4,
                    center, size=ds.typography.body, color="#FFFFFF", bold=True,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

        # 环形轨道（浅色圆环）
        orbit_w = 0.06
        add_shape(slide, MSO_SHAPE.OVAL,
                 cx - r - orbit_w / 2, cy - r - orbit_w / 2,
                 (r + orbit_w / 2) * 2, (r + orbit_w / 2) * 2,
                 line=lighten(ds.colors.accent, 0.3), line_w=1.5)

        # 节点
        for i, item in enumerate(items):
            angle = -math.pi / 2 + 2 * math.pi * i / n  # 从顶部开始
            nx = cx + r * math.cos(angle)
            ny = cy + r * math.sin(angle)

            # 节点圆形
            fill = lighten(ds.colors.accent, 0.15 * i) if i > 0 else ds.colors.accent
            add_shape(slide, MSO_SHAPE.OVAL,
                     nx - node_r, ny - node_r, node_r * 2, node_r * 2, fill=fill)

            # 节点文字
            add_text(slide, nx - node_r, ny - 0.15, node_r * 2, 0.3,
                    item.get("label", ""), size=ds.typography.caption, color="#FFFFFF", bold=True,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en, line_mult=1.0)

            # 弧形箭头（指向下一个节点）
            next_angle = -math.pi / 2 + 2 * math.pi * ((i + 1) % n) / n
            a_start = angle + 0.3 * (2 * math.pi / n)
            a_end = next_angle - 0.3 * (2 * math.pi / n)
            # 箭头起点和终点
            ax1 = cx + r * math.cos(a_start)
            ay1 = cy + r * math.sin(a_start)
            ax2 = cx + r * math.cos(a_end)
            ay2 = cy + r * math.sin(a_end)
            # 用细矩形近似弧线
            line_len = math.sqrt((ax2 - ax1) ** 2 + (ay2 - ay1) ** 2)
            if line_len > 0.3:
                add_shape(slide, MSO_SHAPE.RECTANGLE,
                         min(ax1, ax2) - 0.02, min(ay1, ay2) - 0.02,
                         max(abs(ax2 - ax1), 0.04), max(abs(ay2 - ay1), 0.04),
                         fill=lighten(ds.colors.accent, 0.4))
                # 箭头头部
                tri_s = 0.16
                add_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                         ax2 - tri_s / 2, ay2 - tri_s / 2, tri_s, tri_s,
                         fill=ds.colors.accent)

        return region.y + region.h


class PyramidDiagram(Component):
    """
    金字塔/层级图组件

    Parameters:
        levels: 列表，每项包含 "label", 可选 "desc"（从下到上顺序）
    """
    name = "pyramid_diagram"

    def render(self, slide, region: Region, ds, fr, style=None, levels=None, **kwargs):
        if not levels:
            return region.y

        n = len(levels)
        if n == 0:
            return region.y

        max_w = region.w * 0.85
        min_w = max_w * 0.3
        layer_h = min(1.2, region.h / n)
        gap = 0.08
        total_h = n * layer_h + (n - 1) * gap
        start_y = region.y

        # 从底部到顶部绘制（levels[0] 在最底层）
        for i in range(n - 1, -1, -1):
            level = levels[i]
            # 从底层到顶层，宽度递减
            visual_idx = n - 1 - i  # 0=底层, n-1=顶层
            w = max_w - visual_idx * (max_w - min_w) / (n - 1) if n > 1 else max_w
            ly = start_y + i * (layer_h + gap)

            # 颜色：底层深色，顶层浅色
            lighten_factor = visual_idx * 0.1
            color = lighten(ds.colors.primary, lighten_factor)

            # 居中梯形
            cx = region.x + region.w / 2
            rx = cx - w / 2
            add_shape(slide, MSO_SHAPE.TRAPEZOID,
                     rx, ly, w, layer_h, fill=color)

            # 标签
            text_color = "#FFFFFF"
            label = level.get("label", "")
            if label:
                add_text(slide, rx + 0.3, ly + 0.05, w * 0.5, layer_h * 0.55,
                        label, size=ds.typography.body, color=text_color, bold=True,
                        font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            desc = level.get("desc", "")
            if desc:
                add_text(slide, rx + 0.3, ly + layer_h * 0.45, w * 0.5, layer_h * 0.5,
                        desc, size=ds.typography.small, color=lighten(text_color, 0.3),
                        font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            # 左侧层级编号
            level_num = str(visual_idx + 1)
            add_text(slide, rx - 0.6, ly + layer_h * 0.25, 0.5, layer_h * 0.5,
                    f"L{level_num}", size=ds.typography.caption, color=ds.colors.accent, bold=True,
                    align=PP_ALIGN.RIGHT, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

        # 右侧标注箭头（从下到上）
        arrow_x = region.x + region.w / 2 + max_w / 2 + 0.3
        if n >= 2:
            top_y = start_y + 0 * (layer_h + gap)
            bot_y = start_y + (n - 1) * (layer_h + gap) + layer_h
            add_shape(slide, MSO_SHAPE.RECTANGLE,
                     arrow_x, top_y, 0.04, bot_y - top_y, fill=ds.colors.accent)
            add_shape(slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                     arrow_x - 0.08, top_y - 0.2, 0.2, 0.2, fill=ds.colors.accent)
            add_text(slide, arrow_x + 0.15, (top_y + bot_y) / 2 - 0.2, 1.0, 0.4,
                    "进阶", size=ds.typography.caption, color=ds.colors.accent,
                    font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

        return bot_y if n >= 2 else start_y + n * (layer_h + gap)


class MatrixGrid(Component):
    """
    二维矩阵图组件

    Parameters:
        x_axis: X轴标签
        y_axis: Y轴标签
        cells: 列表，每项包含 "x", "y", "title", 可选 "desc"
    """
    name = "matrix_grid"

    def render(self, slide, region: Region, ds, fr, style=None, x_axis="", y_axis="", cells=None, **kwargs):
        if not cells:
            return region.y

        # 2x2 矩阵
        matrix_x = region.x + 1.2
        matrix_y = region.y
        matrix_w = region.w - 1.5
        matrix_h = region.h - 0.5
        cell_gap = 0.15
        cell_w = (matrix_w - cell_gap) / 2
        cell_h = (matrix_h - cell_gap) / 2

        # 网格背景色（4象限）
        quadrant_colors = {
            (0, 0): lighten(ds.colors.success, 0.85),   # 左上：快速赢
            (1, 0): lighten(ds.colors.accent, 0.85),    # 右上：重点项目
            (0, 1): lighten(ds.colors.card_bg, 0.02),    # 左下：填空项
            (1, 1): lighten(ds.colors.card_bg, 0.02),    # 右下：暂缓
        }

        # 绘制单元格
        for cell in cells:
            gx = cell.get("x", 0)
            gy = cell.get("y", 0)
            cx = matrix_x + gx * (cell_w + cell_gap)
            cy = matrix_y + gy * (cell_h + cell_gap)
            bg = quadrant_colors.get((gx, gy), ds.colors.card_bg)

            add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                     cx, cy, cell_w, cell_h, fill=bg, radius=0.03)

            # 标题
            cell_title = cell.get("title", "")
            if cell_title:
                title_color = ds.colors.text_on_light
                add_text(slide, cx + 0.2, cy + 0.2, cell_w - 0.4, 0.5,
                        cell_title, size=ds.typography.body_lg, color=title_color, bold=True,
                        font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

            # 描述
            desc = cell.get("desc", "")
            if desc:
                add_text(slide, cx + 0.2, cy + 0.75, cell_w - 0.4, 0.6,
                        desc, size=ds.typography.small, color=ds.colors.text_muted,
                        font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                        line_mult=ds.typography.line_body)

            # 象限小图标
            if gx == 0 and gy == 0:
                add_text(slide, cx + cell_w - 0.5, cy + 0.1, 0.4, 0.3,
                        "★", size=16, color=ds.colors.success, bold=True,
                        align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            elif gx == 1 and gy == 0:
                add_text(slide, cx + cell_w - 0.5, cy + 0.1, 0.4, 0.3,
                        "◆", size=16, color=ds.colors.accent, bold=True,
                        align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

        # Y 轴标签（左侧）
        if y_axis:
            ya_x = matrix_x - 1.1
            add_text(slide, ya_x, matrix_y + matrix_h / 2 - 0.3, 1.0, 0.6,
                    y_axis, size=ds.typography.body, color=ds.colors.text_muted, bold=True,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            # 上下标注
            add_text(slide, ya_x, matrix_y - 0.3, 1.0, 0.3,
                    "高", size=ds.typography.caption, color=ds.colors.accent,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            add_text(slide, ya_x, matrix_y + matrix_h + 0.05, 1.0, 0.3,
                    "低", size=ds.typography.caption, color=ds.colors.text_muted,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            # Y轴线
            add_shape(slide, MSO_SHAPE.RECTANGLE,
                     matrix_x - 0.08, matrix_y, 0.04, matrix_h, fill=ds.colors.accent)

        # X 轴标签（底部）
        if x_axis:
            xa_y = matrix_y + matrix_h + 0.3
            add_text(slide, matrix_x, xa_y, matrix_w, 0.4,
                    x_axis, size=ds.typography.body, color=ds.colors.text_muted, bold=True,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            # 左右标注
            add_text(slide, matrix_x - 0.3, xa_y + 0.4, 0.8, 0.3,
                    "低", size=ds.typography.caption, color=ds.colors.text_muted,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            add_text(slide, matrix_x + matrix_w - 0.5, xa_y + 0.4, 0.8, 0.3,
                    "高", size=ds.typography.caption, color=ds.colors.accent,
                    align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            # X轴线
            add_shape(slide, MSO_SHAPE.RECTANGLE,
                     matrix_x, matrix_y - 0.08, matrix_w, 0.04, fill=ds.colors.accent)

        return matrix_y + matrix_h + 0.8
