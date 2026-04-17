"""
渲染辅助函数 — layouts.py 和 components/ 共用的底层原语

从 layouts.py 提取，供 Layout 类和 Component 类共同使用。
"""

from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from design_system import hex_to_rgb


def add_text(slide, x, y, w, h, text, size=16, color="#FFFFFF",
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
    rPr = run._r.get_or_add_rPr()
    for ea in rPr.findall(qn('a:ea')):
        rPr.remove(ea)
    ea_el = rPr.makeelement(qn('a:ea'), {'typeface': font_cn})
    rPr.append(ea_el)
    return txBox


def add_shape(slide, shape_type, x, y, w, h,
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


def add_shadow(shape, blur=6, dist=2, direction=270, alpha=25):
    """添加微妙投影"""
    blur_emu = int(blur * 12700)
    dist_emu = int(dist * 12700)
    dir_60k = int(direction * 60000)
    alpha_val = int(alpha * 1000)
    spPr = shape._element.spPr
    effectLst = spPr.makeelement(qn('a:effectLst'), {})
    outerShdw = effectLst.makeelement(qn('a:outerShdw'), {
        'blurRad': str(blur_emu), 'dist': str(dist_emu),
        'dir': str(dir_60k), 'algn': 'bl', 'rotWithShape': '0',
    })
    srgbClr = outerShdw.makeelement(qn('a:srgbClr'), {'val': '000000'})
    alphaEl = srgbClr.makeelement(qn('a:alpha'), {'val': str(alpha_val)})
    srgbClr.append(alphaEl)
    outerShdw.append(srgbClr)
    effectLst.append(outerShdw)
    spPr.append(effectLst)


def set_bg(slide, color_hex):
    """设置纯色背景"""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = hex_to_rgb(color_hex)


def set_gradient_bg(slide, c1_hex, c2_hex):
    """设置渐变背景"""
    bg = slide.background
    fill = bg.fill
    fill.gradient()
    fill.gradient_stops[0].color.rgb = hex_to_rgb(c1_hex)
    fill.gradient_stops[0].position = 0.0
    fill.gradient_stops[1].color.rgb = hex_to_rgb(c2_hex)
    fill.gradient_stops[1].position = 1.0


def set_vertical_center(txBox):
    """文本框内容垂直居中"""
    bodyPr = txBox.text_frame._txBody.find(qn('a:bodyPr'))
    if bodyPr is not None:
        bodyPr.set('anchor', 'ctr')


def center_in_region(region, width):
    """在区域内水平居中"""
    return region.x + (region.w - width) / 2
