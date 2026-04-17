"""
PPT 组件系统 — 从 Layout 提取的可复用渲染器

组件按功能分类:
  - text_components: 文本类 (TitleBlock, DescriptionBlock, QuoteBlock)
  - hero_components: 全页英雄区 (CoverHero, SectionHero, EndHero)
  - card_components: 卡片类 (StatCards, MetricCards, FeatureCards, TeamCards)
  - table_components: 表格类 (ComparisonTable)
  - diagram_components: 图表类 (TimelineBar, ProcessFlow, FunnelDiagram, CycleDiagram, PyramidDiagram, MatrixGrid)
  - media_components: 媒体类 (ChartImage, HeroImage, InsightCards)

每个组件继承自 composition.Component，实现 render(slide, region, ds, fr, style, **data)。
导入包后自动注册到 ComponentRegistry。
"""

from composition import ComponentRegistry

from .text_components import TitleBlock, DescriptionBlock, QuoteBlock
from .hero_components import CoverHero, SectionHero, EndHero
from .card_components import StatCards, MetricCards, FeatureCards, TeamCards
from .table_components import ComparisonTable
from .diagram_components import (
    TimelineBar,
    ProcessFlow,
    FunnelDiagram,
    CycleDiagram,
    PyramidDiagram,
    MatrixGrid,
)
from .media_components import (
    ChartImage,
    HeroImage,
    InsightCards,
)

# 自动注册所有组件到 ComponentRegistry
_ALL_COMPONENTS = [
    TitleBlock, DescriptionBlock, QuoteBlock,
    CoverHero, SectionHero, EndHero,
    StatCards, MetricCards, FeatureCards, TeamCards,
    ComparisonTable,
    TimelineBar, ProcessFlow, FunnelDiagram, CycleDiagram, PyramidDiagram, MatrixGrid,
    ChartImage, HeroImage, InsightCards,
]

for _comp_cls in _ALL_COMPONENTS:
    ComponentRegistry.register(_comp_cls())

__all__ = [
    "TitleBlock", "DescriptionBlock", "QuoteBlock",
    "CoverHero", "SectionHero", "EndHero",
    "StatCards", "MetricCards", "FeatureCards", "TeamCards",
    "ComparisonTable",
    "TimelineBar", "ProcessFlow", "FunnelDiagram", "CycleDiagram",
    "PyramidDiagram", "MatrixGrid",
    "ChartImage", "HeroImage", "InsightCards",
]
