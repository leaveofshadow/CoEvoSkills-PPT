"""
Hero Components — Full-page hero section components extracted from Layout classes.

Components:
  - CoverHero: Full-page cover with title, subtitle, tagline, date (from CoverLayout)
  - SectionHero: Section divider with number, title, subtitle (from SectionLayout)
  - EndHero: End slide with title, subtitle, contact info (from EndLayout)
"""

from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

from composition import Component, StyleOverride
from page_templates import Region
from render_helpers import add_text, add_shape, set_gradient_bg, center_in_region
from design_system import hex_to_rgb, lighten, darken, SLIDE_W, SLIDE_H


class CoverHero(Component):
    """
    Full-page cover with title, subtitle, tagline, date.
    Extracted from CoverLayout (lines 143-181).

    Renders:
      1. Gradient background
      2. Decorative oval shapes
      3. Title centered
      4. Accent bar
      5. Optional subtitle, tagline, date

    Returns bottom y coordinate.
    """
    name = "cover_hero"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               title: str = "", subtitle: str = "", tagline: str = "", date: str = "", **data) -> float:
        # Set gradient background
        if fr and hasattr(fr, 'render_bg_cover'):
            fr.render_bg_cover()
            if hasattr(fr, 'render_accent_decorations'):
                fr.render_accent_decorations()
        else:
            set_gradient_bg(slide, ds.colors.bg_dark, darken(ds.colors.primary, 0.15))
            # Add decorative oval shapes
            add_shape(slide, MSO_SHAPE.OVAL, 10.8, -1.2, 4.0, 4.0, fill=ds.colors.accent_light)
            add_shape(slide, MSO_SHAPE.OVAL, -1.0, 5.8, 3.0, 3.0, fill=lighten(ds.colors.accent, 0.7))

        # Render title centered at region.y + 1.6
        tw = 10.0
        title_y = region.y + 1.6
        add_text(slide, center_in_region(region, tw), title_y, tw, 1.5, title,
                 size=ds.typography.hero, color=ds.colors.text_on_dark, bold=True,
                 align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                 line_mult=ds.typography.line_title)

        # Render accent bar below title
        lw = 2.0
        accent_bar_y = title_y + 1.75
        if fr and hasattr(fr, 'render_accent_bar'):
            fr.render_accent_bar(center_in_region(region, lw), accent_bar_y, lw)
        else:
            add_shape(slide, MSO_SHAPE.RECTANGLE, center_in_region(region, lw), accent_bar_y,
                     lw, 0.06, fill=ds.colors.accent)

        bottom_y = accent_bar_y + 0.06

        # Render subtitle if present
        if subtitle:
            sw = 9.0
            add_text(slide, center_in_region(region, sw), bottom_y + 0.35, sw, 0.8, subtitle,
                     size=ds.typography.h3, color=lighten(ds.colors.text_on_dark, 0.2),
                     align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                     line_mult=ds.typography.line_body)
            bottom_y += 1.15

        # Render tagline if present
        if tagline:
            tgw = 8.0
            add_text(slide, center_in_region(region, tgw), bottom_y + 0.5, tgw, 0.6, tagline,
                     size=ds.typography.body, color=ds.colors.text_muted,
                     align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            bottom_y += 1.1

        # Render date if present
        if date:
            dw = 4.0
            add_text(slide, center_in_region(region, dw), bottom_y + 0.4, dw, 0.5, date,
                     size=ds.typography.caption, color=ds.colors.text_muted,
                     align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            bottom_y += 0.9

        return bottom_y


class SectionHero(Component):
    """
    Section divider with number, title, subtitle.
    Extracted from SectionLayout (lines 734-766).

    Renders:
      1. Dark background with decorative shapes
      2. Section number (optional)
      3. Title (hero size, centered)
      4. Accent bar
      5. Subtitle (optional)

    Returns bottom y coordinate.
    """
    name = "section_hero"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               section_num: str = "", title: str = "", subtitle: str = "", **data) -> float:
        # Set dark background with decorative shapes
        if fr and hasattr(fr, 'render_bg_section'):
            fr.render_bg_section()
            if hasattr(fr, 'render_accent_decorations_for_section'):
                fr.render_accent_decorations_for_section()
        else:
            from render_helpers import set_bg
            set_bg(slide, ds.colors.bg_dark)
            add_shape(slide, MSO_SHAPE.OVAL, -1.5, -1.5, 4.0, 4.0, fill=lighten(ds.colors.bg_dark, 0.15))
            add_shape(slide, MSO_SHAPE.OVAL, 11.0, 5.0, 3.5, 3.5, fill=ds.colors.accent_muted)

        bottom_y = region.y

        # Render section number if present
        if section_num:
            nw = 4.0
            add_text(slide, center_in_region(region, nw), bottom_y + 0.3, nw, 0.6, section_num,
                     size=ds.typography.caption, color=ds.colors.accent, bold=True,
                     align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                     line_mult=1.0)
            bottom_y += 0.9

        # Render title
        tw = 10.0
        title_y = bottom_y + 0.3
        add_text(slide, center_in_region(region, tw), title_y, tw, 1.3, title,
                 size=ds.typography.hero, color=ds.colors.text_on_dark, bold=True,
                 align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                 line_mult=ds.typography.line_title)

        # Render accent bar
        lw = 1.5
        accent_bar_y = title_y + 1.5
        if fr and hasattr(fr, 'render_accent_bar'):
            fr.render_accent_bar(center_in_region(region, lw), accent_bar_y, lw)
        else:
            add_shape(slide, MSO_SHAPE.RECTANGLE, center_in_region(region, lw), accent_bar_y,
                     lw, 0.05, fill=ds.colors.accent)

        bottom_y = accent_bar_y + 0.05

        # Render subtitle if present
        if subtitle:
            sw = 8.0
            add_text(slide, center_in_region(region, sw), bottom_y + 0.25, sw, 0.6, subtitle,
                     size=ds.typography.h3, color=lighten(ds.colors.text_on_dark, 0.3),
                     align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            bottom_y += 0.85

        return bottom_y


class EndHero(Component):
    """
    End slide with title, subtitle, contact info.
    Extracted from EndLayout (lines 427-466).

    Renders:
      1. Gradient background
      2. Title centered
      3. Accent bar
      4. Subtitle (optional)
      5. Contact items centered below

    Returns bottom y coordinate.
    """
    name = "end_hero"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               title: str = "", subtitle: str = "", contact: dict = None, **data) -> float:
        contact = contact or {}

        # Set gradient background
        if fr and hasattr(fr, 'render_bg_cover'):
            fr.render_bg_cover()
            if hasattr(fr, 'render_accent_decorations'):
                fr.render_accent_decorations()
        else:
            set_gradient_bg(slide, ds.colors.bg_dark, darken(ds.colors.primary, 0.15))
            add_shape(slide, MSO_SHAPE.OVAL, 11.5, 4.8, 3.5, 3.5, fill=ds.colors.accent_muted)

        # Render title centered
        tw = 10.0
        title_y = region.y + 1.2
        add_text(slide, center_in_region(region, tw), title_y, tw, 1.5, title,
                 size=ds.typography.hero, color=ds.colors.text_on_dark, bold=True,
                 align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                 line_mult=ds.typography.line_title)

        # Render accent bar
        lw = 2.0
        accent_bar_y = title_y + 1.7
        if fr and hasattr(fr, 'render_accent_bar'):
            fr.render_accent_bar(center_in_region(region, lw), accent_bar_y, lw)
        else:
            add_shape(slide, MSO_SHAPE.RECTANGLE, center_in_region(region, lw), accent_bar_y,
                     lw, 0.06, fill=ds.colors.accent)

        bottom_y = accent_bar_y + 0.06

        # Render subtitle if present
        if subtitle:
            sw = 8.0
            add_text(slide, center_in_region(region, sw), bottom_y + 0.25, sw, 0.6, subtitle,
                     size=ds.typography.h3, color=lighten(ds.colors.text_on_dark, 0.3),
                     align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            bottom_y += 0.85

        # Render contact items
        label_map = {"email": "Email", "web": "Web", "phone": "Tel", "wechat": "WeChat"}
        if contact:
            cy = bottom_y + 0.5
            cw = 6.0
            cx = center_in_region(region, cw)
            for key, value in contact.items():
                label = label_map.get(key, key)
                add_text(slide, cx, cy, cw, 0.4, f"{label}:  {value}",
                         size=ds.typography.body, color=lighten(ds.colors.text_on_dark, 0.3),
                         align=PP_ALIGN.CENTER, font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
                cy += 0.42
            bottom_y = cy

        return bottom_y
