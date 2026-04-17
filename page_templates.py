"""
页面模板系统 — 定义幻灯片区域划分

PageTemplate 像 CSS Grid：定义命名区域，每个区域有 (x, y, w, h)。
Component 在 Region 内渲染，不决策位置。

内置模板:
  - FullTemplate      单区域，覆盖整页内容区
  - TwoColTemplate    左右分栏 (可调比例)
  - SidebarTemplate   主区域 + 侧边栏
  - HeroGridTemplate  大区域 + 下方网格
  - Dashboard4Template 2×2 等分网格
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple, Type


@dataclass
class Region:
    """幻灯片上的一个命名矩形区域"""
    name: str
    x: float
    y: float
    w: float
    h: float
    bg_color: Optional[str] = None

    def sub_region(self, name: str, x_off: float = 0, y_off: float = 0,
                   w: Optional[float] = None, h: Optional[float] = None,
                   bg_color: Optional[str] = None) -> "Region":
        """基于当前区域创建子区域"""
        return Region(
            name=name,
            x=self.x + x_off,
            y=self.y + y_off,
            w=w if w is not None else self.w - x_off,
            h=h if h is not None else self.h - y_off,
            bg_color=bg_color or self.bg_color,
        )


class PageTemplate(ABC):
    """页面模板 — 定义命名区域划分"""

    @abstractmethod
    def regions(self, grid, spacing) -> Dict[str, Region]:
        """根据 Grid + Spacing 计算区域位置"""
        ...


class FullTemplate(PageTemplate):
    """单区域模板 — 覆盖整页内容区（最常用，等同现有布局）"""

    def regions(self, grid, spacing) -> Dict[str, Region]:
        return {
            "content": Region(
                name="content",
                x=grid.margin_x,
                y=grid.margin_y,
                w=grid.content_w,
                h=grid.content_h,
            )
        }


class TwoColTemplate(PageTemplate):
    """左右分栏模板 — 默认 7:5 比例"""

    def __init__(self, ratio: Tuple[int, int] = (7, 5)):
        self.ratio = ratio

    def regions(self, grid, spacing) -> Dict[str, Region]:
        total = self.ratio[0] + self.ratio[1]
        gap = spacing.lg
        left_w = grid.content_w * (self.ratio[0] / total) - gap / 2
        right_w = grid.content_w * (self.ratio[1] / total) - gap / 2

        return {
            "left": Region(
                name="left",
                x=grid.margin_x,
                y=grid.margin_y,
                w=left_w,
                h=grid.content_h,
            ),
            "right": Region(
                name="right",
                x=grid.margin_x + left_w + gap,
                y=grid.margin_y,
                w=right_w,
                h=grid.content_h,
            ),
        }


class SidebarTemplate(PageTemplate):
    """主区域 + 侧边栏模板 — 默认主区域占 70%"""

    def __init__(self, main_ratio: float = 0.7):
        self.main_ratio = main_ratio

    def regions(self, grid, spacing) -> Dict[str, Region]:
        gap = spacing.lg
        main_w = grid.content_w * self.main_ratio - gap / 2
        side_w = grid.content_w * (1 - self.main_ratio) - gap / 2

        return {
            "main": Region(
                name="main",
                x=grid.margin_x,
                y=grid.margin_y,
                w=main_w,
                h=grid.content_h,
            ),
            "sidebar": Region(
                name="sidebar",
                x=grid.margin_x + main_w + gap,
                y=grid.margin_y,
                w=side_w,
                h=grid.content_h,
            ),
        }


class HeroGridTemplate(PageTemplate):
    """英雄区 + 下方网格模板 — 上 60% 大区域，下 40% 3 栏网格"""

    def regions(self, grid, spacing) -> Dict[str, Region]:
        gap = spacing.lg
        hero_h = grid.content_h * 0.55
        grid_h = grid.content_h - hero_h - gap

        # 下方 3 栏
        col_w = (grid.content_w - 2 * gap) / 3

        regions = {
            "hero": Region(
                name="hero",
                x=grid.margin_x,
                y=grid.margin_y,
                w=grid.content_w,
                h=hero_h,
            ),
        }
        for i in range(3):
            regions[f"col{i}"] = Region(
                name=f"col{i}",
                x=grid.margin_x + i * (col_w + gap),
                y=grid.margin_y + hero_h + gap,
                w=col_w,
                h=grid_h,
            )
        return regions


class Dashboard4Template(PageTemplate):
    """2×2 等分网格模板"""

    def regions(self, grid, spacing) -> Dict[str, Region]:
        gap = spacing.lg
        col_w = (grid.content_w - gap) / 2
        row_h = (grid.content_h - gap) / 2

        return {
            "tl": Region("tl", grid.margin_x, grid.margin_y, col_w, row_h),
            "tr": Region("tr", grid.margin_x + col_w + gap, grid.margin_y, col_w, row_h),
            "bl": Region("bl", grid.margin_x, grid.margin_y + row_h + gap, col_w, row_h),
            "br": Region("br", grid.margin_x + col_w + gap, grid.margin_y + row_h + gap, col_w, row_h),
        }


# ============================================================
# 模板注册表 + 工厂函数
# ============================================================

_TEMPLATE_REGISTRY: Dict[str, Type[PageTemplate]] = {
    "full": FullTemplate,
    "2col": TwoColTemplate,
    "sidebar": SidebarTemplate,
    "hero_grid": HeroGridTemplate,
    "dashboard_4": Dashboard4Template,
}


def register_template(name: str, template_cls: Type[PageTemplate]):
    """注册自定义模板"""
    _TEMPLATE_REGISTRY[name] = template_cls


def get_template(name: str, **params) -> PageTemplate:
    """根据名称获取模板实例"""
    cls = _TEMPLATE_REGISTRY.get(name)
    if cls is None:
        raise ValueError(
            f"未知模板 '{name}'。可选: {list(_TEMPLATE_REGISTRY.keys())}"
        )
    return cls(**params)


def list_templates() -> list:
    """列出所有可用模板"""
    return list(_TEMPLATE_REGISTRY.keys())
