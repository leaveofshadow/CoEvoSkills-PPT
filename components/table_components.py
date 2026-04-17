"""
表格组件 — 从 Layout 类提取的可复用表格渲染器

组件:
  - ComparisonTable: 对比表格 (Comparison Layout)
"""

from composition import Component, StyleOverride
from page_templates import Region
from render_helpers import add_text, add_shape, center_in_region
from design_system import hex_to_rgb, lighten, darken, SLIDE_W, SLIDE_H
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


class ComparisonTable(Component):
    """对比表格 — 表头 + 数据行 + 勾选/叉号图标 + 高亮列"""

    name = "comparison_table"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               headers=None, rows=None, highlight_col=1, **kwargs) -> float:
        """
        渲染对比表格

        Args:
            headers: ["能力", "方案A", "我们", "方案B"]
            rows: [["特性1", [False, True, True]], ["特性2", [True, False, True]]]
            highlight_col: 高亮列索引 (1-based, 默认=1 表示第二列)
        """
        headers = headers or []
        rows = rows or []

        n_cols = len(headers)
        n_rows = len(rows)

        if n_cols == 0 or n_rows == 0:
            return region.y

        table_x = region.x
        table_y = region.y
        table_w = region.w
        header_h = 0.65
        row_h = 0.6
        col_w = table_w / n_cols

        # 渲染表头
        for ci in range(n_cols):
            hx = table_x + ci * col_w

            # 确定表头背景色和文字色
            if ci == highlight_col:
                hbg, hcolor = ds.colors.accent, "#FFFFFF"
                # 高亮列顶部星标装饰
                star_y = table_y - 0.28
                add_text(slide, hx, star_y, col_w, 0.25, "★",
                        size=12, color=ds.colors.accent, bold=True,
                        align=PP_ALIGN.CENTER,
                        font_cn=ds.typography.font_cn,
                        font_en=ds.typography.font_en,
                        line_mult=1.0)
            elif ci == 0:
                hbg, hcolor = ds.colors.primary, "#FFFFFF"
            else:
                hbg, hcolor = darken(ds.colors.card_bg, 0.08), ds.colors.text_on_light

            # 表头背景
            add_shape(slide, MSO_SHAPE.RECTANGLE, hx, table_y, col_w, header_h, fill=hbg)

            # 表头文字
            add_text(slide, hx, table_y + 0.12, col_w, header_h - 0.24, headers[ci],
                    size=ds.typography.body, color=hcolor, bold=True,
                    align=PP_ALIGN.CENTER,
                    font_cn=ds.typography.font_cn,
                    font_en=ds.typography.font_en)

        # 渲染数据行
        for ri, row in enumerate(rows):
            ry = table_y + header_h + ri * row_h
            rbg = ds.colors.bg_light if ri % 2 == 0 else ds.colors.card_bg

            for ci in range(n_cols):
                rx = table_x + ci * col_w

                # 单元格背景
                cell_bg = lighten(ds.colors.accent, 0.85) if ci == highlight_col else rbg
                add_shape(slide, MSO_SHAPE.RECTANGLE, rx, ry, col_w, row_h, fill=cell_bg)

                # 第一列：文本
                if ci == 0:
                    row_text = row[0] if isinstance(row, (list, tuple)) else str(row)
                    add_text(slide, rx + 0.2, ry + 0.1, col_w - 0.4, row_h - 0.2,
                            row_text,
                            size=ds.typography.body,
                            color=ds.colors.text_on_light,
                            bold=True,
                            font_cn=ds.typography.font_cn,
                            font_en=ds.typography.font_en)
                else:
                    # 其他列：勾选/叉号图标
                    values = row[1] if isinstance(row, (list, tuple)) and len(row) > 1 else []
                    idx = ci - 1
                    has = values[idx] if idx < len(values) else False

                    icon_d = 0.28
                    icon_x = rx + (col_w - icon_d) / 2
                    icon_y = ry + (row_h - icon_d) / 2

                    if has:
                        icon_fill = ds.colors.success if ci != highlight_col else lighten(ds.colors.accent, 0.9)
                        add_shape(slide, MSO_SHAPE.OVAL,
                                 icon_x, icon_y, icon_d, icon_d, fill=icon_fill)
                        add_text(slide, icon_x, icon_y + 0.02, icon_d, icon_d - 0.04,
                                "✓", size=12, color="#FFFFFF", bold=True,
                                align=PP_ALIGN.CENTER,
                                font_cn=ds.typography.font_cn,
                                font_en=ds.typography.font_en,
                                line_mult=1.0)
                    else:
                        icon_fill = lighten(ds.colors.text_muted, 0.6)
                        add_shape(slide, MSO_SHAPE.OVAL,
                                 icon_x, icon_y, icon_d, icon_d, fill=icon_fill)
                        add_text(slide, icon_x, icon_y + 0.02, icon_d, icon_d - 0.04,
                                "✗", size=10, color="#FFFFFF", bold=True,
                                align=PP_ALIGN.CENTER,
                                font_cn=ds.typography.font_cn,
                                font_en=ds.typography.font_en,
                                line_mult=1.0)

        # 底部强调线
        bottom_y = table_y + header_h + n_rows * row_h
        add_shape(slide, MSO_SHAPE.RECTANGLE,
                 table_x, bottom_y, table_w, 0.04, fill=ds.colors.accent)

        return bottom_y + 0.04
