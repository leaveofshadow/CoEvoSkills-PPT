# PPT排版引擎 + CoEvoSkills 协同进化系统 - 项目交接

## 项目状态
位于 `E:/work/person/note/paiban/ppt/`

## 使用方式

### CLI (Python template模式)
```bash
python run_coevo.py --brief "AI产品路演" --scenario product
python run_coevo.py --brief "年终总结" --scenario summary --rounds 3
python run_coevo.py --list-scenarios
```

### Claude Code Agent模式
在 Claude Code 会话中调用: `Skill("coevo")` 并传入主题

## 已完成

### 1. PPT排版引擎 (核心)
- `design_system.py` — 5套配色、黄金比例间距、12栏栅格
- `layouts.py` — 17种布局
- `layout_renderers.py` — 模板族装饰渲染
- `render_helpers.py` — 共享渲染原语 (add_text, add_shape, add_shadow等)
- `charts.py` — matplotlib 图表
- `images.py` — 图片处理
- `ai_content.py` — template/Claude/OpenAI provider
- `generator.py` — 链式API + from_ai() + add_composed()
- `main.py` — 演示脚本

### 2. CoEvoSkills 协同进化系统 (v2.0)
基于 CoEvoSkills (arXiv:2604.01687v2) + 可进化规则引擎

**三层进化架构**:
1. **配置进化** — Producer 改进 PPT 配置 (主题/布局/内容)
2. **规则进化** — RulesEngine 变异设计规则 (停滞时触发)
3. **测试升级** — Evaluator 逐轮增加评估标准

**Python 模块 (`coevo/`)**:
- `__init__.py` — 模块入口
- `skills.py` — 10种场景设计技能包 (含 composed_slides)
- `producer.py` — 生产者智能体 (5种改进策略 + 组合布局)
- `evaluator.py` — 评估者智能体 (5维度 + 3级规则升级)
- `orchestrator.py` — 编排器 (支持传统+组合两种config格式)
- `rules_engine.py` — 可进化规则引擎

**CLI**: `run_coevo.py`

**Claude Code 层 (`.claude/`)**:
- `rules/coevo-rules.md` — 可进化项目规则 (含 Composition API 文档)
- `agents/producer.md` — 生产者 (5种创新策略)
- `agents/evaluator.md` — 评估者 (信息隔离)
- `agents/color-specialist.md` — 配色专家
- `agents/layout-specialist.md` — 布局专家
- `agents/content-specialist.md` — 内容专家
- `skills/coevo.md` — 技能定义

### 3. 三层可插拔组合架构 (v3.0)

**PageTemplate × Component × Style = 一个区域的最终渲染**

新文件:
- `page_templates.py` — 5 种 PageTemplate (full, 2col, sidebar, hero_grid, dashboard_4)
- `composition.py` — Component ABC + ComponentRegistry + StyleOverride + CompositionEngine
- `render_helpers.py` — 共享渲染原语
- `components/` — 20 个可复用组件:
  - `text_components.py` — TitleBlock, DescriptionBlock, QuoteBlock
  - `hero_components.py` — CoverHero, SectionHero, EndHero
  - `card_components.py` — StatCards, MetricCards, FeatureCards, TeamCards
  - `table_components.py` — ComparisonTable
  - `diagram_components.py` — TimelineBar, ProcessFlow, FunnelDiagram, CycleDiagram, PyramidDiagram, MatrixGrid
  - `media_components.py` — ChartImage, HeroImage, InsightCards

用法:
```python
gen = PitchDeckGenerator(theme="deep_ocean")
gen.add_composed(
    template="2col",
    regions={
        "left": {"component": "metric_cards", "data": {"metrics": [...]}},
        "right": {"component": "stat_cards", "data": {"stats": [...]}}
    }
)
gen.add_end(title="谢谢").save("output.pptx")
```

Config JSON 组合格式 (与传统格式并存):
```json
{"template": "2col", "regions": {"left": {"component": "metric_cards", "data": {...}}}}
```

## 测试结果 (v2 差异化评分)

| 场景 | 初始分 | 最终分 | 收敛轮次 |
|------|--------|--------|----------|
| product | 7.3 | 7.8 | R2 |
| summary | 7.6 | 8.0 | R1 |
| 全部10场景 | 6.8-8.2 | 7.5-8.2 | R1-R3 |

## 文件清单 (22个)
| 文件 | 说明 |
|------|------|
| `render_helpers.py` | 共享渲染原语 |
| `page_templates.py` | 5 个 PageTemplate |
| `composition.py` | Component ABC + Registry + Engine |
| `components/` (7 文件) | 20 个组件 |
| `design_system.py` | 设计系统 |
| `layouts.py` | 17 种 Layout |
| `layout_renderers.py` | 模板族渲染器 |
| `generator.py` | 生成器 (含 add_composed) |
| `coevo/` (6 文件) | 协同进化系统 |
| `run_coevo.py` | CLI 入口 |
| `.claude/` (7 文件) | 规则+Agent+技能 |
| `.claude/HANDOFF.md` | 本文件 |
