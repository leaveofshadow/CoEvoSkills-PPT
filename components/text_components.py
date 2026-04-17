"""
Text Components — Reusable text rendering components extracted from Layout classes.

Components:
  - TitleBlock: Title with accent bar (from ProblemLayout, SolutionLayout, DataLayout)
  - DescriptionBlock: Icon + description text (from ProblemLayout)
  - QuoteBlock: Full-page centered quote (from QuoteLayout)
"""

from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

from composition import Component, StyleOverride
from page_templates import Region
from render_helpers import add_text, add_shape, set_bg, center_in_region
from design_system import hex_to_rgb, lighten, darken, SLIDE_W, SLIDE_H


class TitleBlock(Component):
    """
    Title with accent bar — used in ProblemLayout, SolutionLayout, DataLayout, etc.

    Renders:
      1. Title text at region.y
      2. Accent bar below title (width 1.5, height 0.05)
      3. Optional subtitle

    Returns bottom y coordinate of rendered content.
    """
    name = "title_block"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               title: str = "", subtitle: str = "", **data) -> float:
        # Determine text colors based on dark_mode
        is_dark = self._is_dark(ds, style)
        title_color = self._resolve_color(ds, style, "text_color",
                                           ds.colors.text_on_dark if is_dark else ds.colors.text_on_light)
        subtitle_color = self._resolve_color(ds, style, "text_secondary",
                                              lighten(ds.colors.text_on_dark, 0.3) if is_dark else ds.colors.text_secondary)

        # Render title
        title_size = style.title_size if style and style.title_size else ds.typography.h1
        add_text(slide, region.x, region.y, region.w, 0.9, title,
                 size=title_size, color=title_color, bold=True,
                 font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                 line_mult=ds.typography.line_title)

        # Render accent bar
        accent_bar_x = region.x
        accent_bar_y = region.y + 0.9
        accent_bar_width = 1.5
        accent_bar_height = 0.05

        if fr and hasattr(fr, 'render_accent_bar'):
            fr.render_accent_bar(accent_bar_x, accent_bar_y, accent_bar_width)
        else:
            accent_color = self._resolve_color(ds, style, "accent_color", ds.colors.accent)
            add_shape(slide, MSO_SHAPE.RECTANGLE, accent_bar_x, accent_bar_y,
                     accent_bar_width, accent_bar_height, fill=accent_color)

        # Render subtitle if provided
        bottom_y = accent_bar_y + accent_bar_height + 0.05
        if subtitle:
            subtitle_size = style.body_size if style and style.body_size else ds.typography.body_lg
            add_text(slide, region.x, bottom_y + 0.2, region.w, 0.6, subtitle,
                     size=subtitle_size, color=subtitle_color,
                     font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            bottom_y += 0.8

        return bottom_y


class DescriptionBlock(Component):
    """
    Icon + description text — extracted from ProblemLayout (lines 248-255).

    Renders:
      1. Icon at (region.x, region.y), width 0.5
      2. Description text at (region.x + 0.45, region.y), width region.w - 0.45

    Returns bottom y coordinate.
    """
    name = "description_block"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               description: str = "", icon: str = "⚠", **data) -> float:
        # Determine colors
        is_dark = self._is_dark(ds, style)
        icon_color = self._resolve_color(ds, style, "accent_color", ds.colors.accent)
        text_color = self._resolve_color(ds, style, "text_secondary",
                                          lighten(ds.colors.text_on_dark, 0.3) if is_dark else ds.colors.text_secondary)

        # Render icon
        add_text(slide, region.x, region.y, 0.5, 0.4, icon,
                 size=16, color=icon_color,
                 font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)

        # Render description
        add_text(slide, region.x + 0.45, region.y, region.w - 0.45, 1.4, description,
                 size=ds.typography.body, color=text_color,
                 font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                 line_mult=ds.typography.line_body)

        return region.y + 1.4


class QuoteBlock(Component):
    """
    Full-page centered quote — extracted from QuoteLayout (lines 690-728).

    Renders:
      1. Background based on dark parameter
      2. Opening quote mark
      3. Quote text centered
      4. Accent bar
      5. Author and source

    Returns bottom y coordinate.
    """
    name = "quote_block"

    def render(self, slide, region: Region, ds, fr, style: StyleOverride = None,
               quote: str = "", author: str = "", source: str = "", dark: bool = False, **data) -> float:
        # Determine colors and background
        is_dark = dark or self._is_dark(ds, style)
        text_color = self._resolve_color(ds, style, "text_color",
                                          ds.colors.text_on_dark if is_dark else ds.colors.text_on_light)
        muted_color = self._resolve_color(ds, style, "text_secondary",
                                           lighten(ds.colors.text_on_dark, 0.3) if is_dark else ds.colors.text_muted)
        bg_color = self._resolve_color(ds, style, "bg_color",
                                        ds.colors.bg_dark if is_dark else ds.colors.bg_light)

        # Set background
        if fr and hasattr(fr, 'render_bg_content'):
            fr.render_bg_content(is_dark_page=is_dark)
        else:
            set_bg(slide, bg_color)

        # Calculate centered position
        qw = 8.5
        qx = center_in_region(region, qw)

        # Render opening quote mark
        add_text(slide, qx - 0.3, region.y + 0.3, qw, 1.0, "\u201C",
                 size=80, color=ds.colors.accent, bold=True, align=PP_ALIGN.LEFT,
                 font_en="Georgia", line_mult=1.0)

        # Render quote text
        add_text(slide, qx, region.y + 1.3, qw, 2.2, quote,
                 size=ds.typography.h2, color=text_color, align=PP_ALIGN.LEFT,
                 font_cn=ds.typography.font_cn, font_en=ds.typography.font_en,
                 line_mult=1.4)

        # Render accent bar
        accent_bar_y = region.y + 3.8
        if fr and hasattr(fr, 'render_accent_bar'):
            fr.render_accent_bar(qx, accent_bar_y, 1.2)
        else:
            add_shape(slide, MSO_SHAPE.RECTANGLE, qx, accent_bar_y, 1.2, 0.05, fill=ds.colors.accent)

        bottom_y = accent_bar_y + 0.05

        # Render author
        if author:
            add_text(slide, qx, bottom_y + 0.25, qw, 0.45, author,
                     size=ds.typography.body_lg, color=muted_color, bold=True,
                     font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            bottom_y += 0.45

        # Render source
        if source:
            add_text(slide, qx, bottom_y + 0.1, qw, 0.35, source,
                     size=ds.typography.caption, color=ds.colors.text_muted,
                     font_cn=ds.typography.font_cn, font_en=ds.typography.font_en)
            bottom_y += 0.35

        return bottom_y
