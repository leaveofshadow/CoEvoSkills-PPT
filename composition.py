"""
组合引擎 — PageTemplate × Component × Style 三层可插拔架构

核心概念:
  - Component:  纯渲染器，接受 Region 坐标，在指定区域渲染
  - StyleOverride: 区域级样式覆盖，None 值回退到 DesignSystem 默认
  - ComponentRegistry: 全局组件注册表
  - CompositionEngine: 编排模板 + 组件 + 样式，完成单页渲染
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Type

from page_templates import Region


# ============================================================
# StyleOverride — 区域级样式覆盖
# ============================================================

@dataclass
class StyleOverride:
    """区域级视觉覆盖 — None 值回退到 DesignSystem + FamilyRenderer 默认"""
    bg_color: Optional[str] = None
    text_color: Optional[str] = None
    text_secondary: Optional[str] = None
    accent_color: Optional[str] = None
    card_style: Optional[str] = None       # 覆盖 family card style
    border_radius: Optional[float] = None
    dark_mode: Optional[bool] = None       # 强制暗色/亮色
    title_size: Optional[int] = None       # 覆盖标题字号
    body_size: Optional[int] = None        # 覆盖正文字号
    padding: Optional[float] = None        # 区域内边距


# ============================================================
# Component — 组件抽象基类
# ============================================================

class Component(ABC):
    """
    可复用渲染组件。

    签名: render(slide, region, ds, fr, style, **data)
      - slide:   python-pptx Slide 对象
      - region:  Region 命名区域 (x, y, w, h)
      - ds:      DesignSystem 完整设计系统
      - fr:      FamilyRenderer (可 None)
      - style:   StyleOverride 区域样式覆盖 (可 None)
      - **data:  组件特有内容数据

    返回: 渲染内容底部的 y 坐标 (用于垂直堆叠)
    """
    name: str = ""  # 子类必须设置唯一标识

    @abstractmethod
    def render(self, slide, region: Region, ds, fr, style: Optional[StyleOverride] = None,
               **data) -> float:
        """在 region 区域内渲染组件内容，返回底部 y 坐标"""
        ...

    def _resolve_color(self, ds, style: Optional[StyleOverride], attr: str, default: str) -> str:
        """解析样式覆盖链: style.attr → ds.colors → default"""
        if style:
            val = getattr(style, attr, None)
            if val is not None:
                return val
        return default

    def _is_dark(self, ds, style: Optional[StyleOverride]) -> bool:
        """判断当前区域是否暗色模式"""
        if style and style.dark_mode is not None:
            return style.dark_mode
        return False


# ============================================================
# ComponentRegistry — 全局组件注册表
# ============================================================

class ComponentRegistry:
    """组件注册表 — 按名称查找组件"""
    _components: Dict[str, Component] = {}

    @classmethod
    def register(cls, component: Component):
        if not component.name:
            raise ValueError(f"组件 {component.__class__.__name__} 必须设置 name 属性")
        cls._components[component.name] = component

    @classmethod
    def get(cls, name: str) -> Component:
        comp = cls._components.get(name)
        if comp is None:
            raise ValueError(
                f"未知组件 '{name}'。可选: {list(cls._components.keys())}"
            )
        return comp

    @classmethod
    def list(cls) -> List[str]:
        return list(cls._components.keys())

    @classmethod
    def has(cls, name: str) -> bool:
        return name in cls._components

    @classmethod
    def clear(cls):
        """清空注册表 (仅用于测试)"""
        cls._components.clear()


# ============================================================
# CompositionEngine — 组合引擎
# ============================================================

class CompositionEngine:
    """
    编排 PageTemplate + Component + StyleOverride 完成单页渲染。

    用法:
        engine = CompositionEngine()
        engine.render(slide, ds, fr, template, region_configs)

    region_configs 格式:
        {
            "left": {"component": "metric_cards", "style": {"dark_mode": True}, "data": {...}},
            "right": {"component": "chart_image", "data": {...}}
        }
    """

    def render(self, slide, ds, fr, template, region_configs: Dict[str, dict]) -> None:
        """
        渲染一页的组合内容。

        Args:
            slide: python-pptx Slide
            ds: DesignSystem
            fr: FamilyRenderer (可 None)
            template: PageTemplate 实例
            region_configs: {区域名: {component, style?, data?}}
        """
        regions = template.regions(ds.grid, ds.spacing)

        for region_name, config in region_configs.items():
            if region_name not in regions:
                continue

            region = regions[region_name]
            component_name = config.get("component", "")
            style_dict = config.get("style", {})
            data_dict = config.get("data", {})

            component = ComponentRegistry.get(component_name)
            style = StyleOverride(**style_dict) if style_dict else None

            # 渲染区域背景 (如果有)
            if style and style.bg_color:
                from render_helpers import add_shape
                from pptx.enum.shapes import MSO_SHAPE
                from pptx.util import Inches
                add_shape(
                    slide, MSO_SHAPE.RECTANGLE,
                    region.x, region.y, region.w, region.h,
                    fill=style.bg_color,
                )

            component.render(slide, region, ds, fr, style, **data_dict)
