# CoEvoSkills PPT 协同进化 - 项目规则

> **注意: 本文件中的规则都是可进化的。**

## 项目目录结构

```
ppt/
├── coevo/                    # 进化引擎
│   ├── orchestrator.py       # 协同进化编排器 (Algorithm 1)
│   ├── producer.py           # 生产者智能体 (设计/改进 PPT)
│   ├── evaluator.py          # 评估者智能体 (评分/反馈)
│   ├── skills.py             # 设计技能包 (10场景模板库)
│   ├── rules_engine.py       # 可进化规则引擎
│   ├── archiver.py           # 输出归档 (outputs/ + coevo_logs/)
│   └── git_utils.py          # Git 自动提交
├── components/               # 渲染组件 (20种)
│   ├── card_components.py    # stat_cards, metric_cards, feature_cards, insight_cards
│   ├── table_components.py   # comparison_table
│   ├── diagram_components.py # process_flow, funnel, cycle, pyramid, matrix, timeline_bar
│   ├── text_components.py    # title_block, description_block, quote_block
│   ├── hero_components.py    # cover_hero, section_hero, end_hero
│   └── media_components.py   # chart_image, hero_image
├── template_families/        # 模板族 (5套视觉风格)
│   ├── elegant.py            # 优雅 (默认)
│   ├── geometric.py          # 几何
│   ├── bold.py               # 粗犷
│   ├── minimalist.py         # 极简
│   └── tech.py               # 科技
├── assets/                   # 静态资源 (图表图片等)
├── outputs/                  # PPTX 输出 (gitignored, 按场景归档)
│   ├── demos/                # 演示输出
│   └── <scenario>/           # 各场景进化输出 + 归档
├── coevo_logs/               # 进化日志 (gitignored, JSON)
├── generator.py              # 核心生成器 (PitchDeckGenerator)
├── layouts.py                # 17种布局定义
├── layout_renderers.py       # 布局渲染器
├── composition.py            # 组合引擎 (PageTemplate × Component)
├── page_templates.py         # 5种页面模板 (full/2col/sidebar/hero_grid/dashboard_4)
├── render_helpers.py         # 渲染辅助工具
├── design_system.py          # 设计系统 (5主题 + 模板族)
├── charts.py                 # 图表生成 (柱状图/折线图/饼图/漏斗图)
├── images.py                 # 图片处理
├── ai_content.py             # AI 内容生成 (Claude/OpenAI/模板)
├── run_coevo.py              # CLI 入口 (协同进化)
└── main.py                   # CLI 入口 (演示/手动生成)
```
> 规则通过 `coevo/rules_engine.py` 管理，当 PPT 进化停滞时，规则本身也会发生变异。
> 主题-场景映射、布局序列、API参数模式都会随进化轮次自动优化。
> 查看规则进化历史: `coevo_logs/` 中的 `rule_mutations` 字段。

## 规则进化机制

规则进化遵循 CoEvoSkills 的协同进化:
1. **PPT进化停滞** → 触发规则变异
2. **变异类型**: 主题映射调整、布局序列增删、API参数优化、场景关联修改
3. **效果追踪**: 记录每次变异的原因和分数变化
4. **版本管理**: 规则从 v0 逐步进化，可回滚

## PPT 引擎 API 参考

### 生成器调用方式
```python
from generator import PitchDeckGenerator
gen = PitchDeckGenerator(theme="deep_ocean", title="演示标题")
gen.add_cover(title="...", subtitle="...", tagline="...", date="...")
gen.save("output.pptx")
```

### 12 种布局及参数
| 布局 | 方法 | 必需参数 | 可选参数 |
|------|------|----------|----------|
| Cover | add_cover | title | subtitle, tagline, date |
| Section | add_section | section_num, title | subtitle |
| Problem | add_problem | title | description, stats |
| Solution | add_solution | title | subtitle, features |
| Data | add_data | title | subtitle, metrics, description |
| Comparison | add_comparison | title, headers, rows | highlight_col |
| Team | add_team | title | members |
| Timeline | add_timeline | title | milestones |
| Quote | add_quote | quote | author, source, dark |
| Chart | add_chart | title | chart_path, subtitle, insights, layout |
| ImageHero | add_image_hero | title | subtitle, image_path, dark_overlay |
| End | add_end | title | subtitle, contact |

### 5 套主题
- `deep_ocean` - 深海蓝 (默认)
- `sunset` - 日落紫
- `forest` - 森林绿
- `corporate` - 商务金
- `minimal` - 极简黑

### 数据格式规范

**stats** (Problem布局的统计数据):
```json
[{"value": "78%", "label": "市场占有率"}]
```

**features** (Solution布局的特性卡片):
```json
[{"icon": "🎯", "title": "精准定位", "desc": "详细描述"}]
```

**metrics** (Data布局的指标):
```json
[{"value": "10M+", "label": "用户量", "change": "+150%"}]
```

**comparison rows** (Comparison布局):
```json
{"headers": ["能力", "方案A", "我们", "方案B"], "rows": [["特性1", [false, true, true]]]}
```
注意: rows 每行格式为 `[特性名称, [布尔值列表]]`

**team members** (Team布局):
```json
[{"name": "张三", "role": "CEO", "bio": "简介", "color": "#00D4AA"}]
```

**timeline milestones** (Timeline布局):
```json
[{"date": "2026 Q1", "title": "启动", "desc": "描述"}]
```
注意: 使用 `date` 而非 `phase`

**contact** (End布局):
```json
{"email": "x@x.com", "web": "www.x.com", "phone": "138-xxxx", "wechat": "wxid"}
```

### 组合 API (Composition)

除 17 种固定布局外，支持 PageTemplate × Component × Style 自由组合:

```python
gen.add_composed(
    template="2col",
    regions={
        "left": {"component": "metric_cards", "data": {"metrics": [...]}},
        "right": {"component": "stat_cards", "data": {"stats": [...]}}
    }
)
```

**5 种 PageTemplate:**
| 模板 | 区域 | 用途 |
|------|------|------|
| `full` | content | 单区域全页 (等同传统布局) |
| `2col` | left, right | 左右分栏 (默认 7:5) |
| `sidebar` | main, sidebar | 主区域+侧边栏 (默认 7:3) |
| `hero_grid` | hero, col0, col1, col2 | 英雄区+3栏网格 |
| `dashboard_4` | tl, tr, bl, br | 2×2 等分网格 |

**20 种 Component:**
| 组件名 | 说明 |
|--------|------|
| `title_block` | 标题+装饰线+副标题 |
| `description_block` | 图标+描述文本 |
| `quote_block` | 居中引言 |
| `cover_hero` | 封面 (标题+副标题+标语+日期) |
| `section_hero` | 章节分隔页 |
| `end_hero` | 结束页+联系方式 |
| `stat_cards` | 暗色统计卡片+进度条 |
| `metric_cards` | 亮色指标卡片+变化值 |
| `feature_cards` | 特性卡片+箭头连接 |
| `team_cards` | 团队成员网格 |
| `comparison_table` | 对比表格+勾叉图标 |
| `timeline_bar` | 水平时间线 |
| `process_flow` | 流程步骤图 |
| `funnel_diagram` | 漏斗图 |
| `cycle_diagram` | 循环流程图 |
| `pyramid_diagram` | 金字塔层级图 |
| `matrix_grid` | 2×2 矩阵图 |
| `chart_image` | 图表图片 |
| `hero_image` | 全屏英雄图+遮罩 |
| `insight_cards` | 堆叠洞察卡片 |

**Config JSON 组合格式** (与传统格式并存):
```json
{
  "template": "2col",
  "style": {"bg_color": "#152238"},
  "regions": {
    "left": {"component": "metric_cards", "data": {"metrics": [...]}},
    "right": {"component": "stat_cards", "data": {"stats": [...]}}
  }
}
```

传统格式 `{"layout": "data", "data": {...}}` 继续有效。

## 信息隔离原则 (CoEvoSkills)

评估者智能体 **只能** 看到:
- PPT 配置 JSON (布局、内容、主题)
- 需求简报

评估者 **不能** 看到:
- 生产者的推理过程
- 生成代码
- 进化历史决策

## 进化循环约束

- 最大轮次: 5 (可配置)
- 通过阈值: 7.5/10 (可配置)
- 停滞检测窗口: 3 轮
- 停滞阈值: 分数差 < 0.3
- Best snapshot 永远保留

## 场景映射

| 场景键 | 场景名 | 推荐主题 |
|--------|--------|----------|
| product | 产品路演 | deep_ocean, sunset, minimal |
| business | 商务汇报 | corporate, deep_ocean, forest |
| academic | 论文答辩 | deep_ocean, minimal, forest |
| work_report | 述职报告 | corporate, deep_ocean, minimal |
| company | 公司介绍 | deep_ocean, corporate, sunset |
| marketing | 营销策划 | sunset, deep_ocean, minimal |
| personal | 个人简历 | minimal, deep_ocean, forest |
| training | 培训课件 | forest, deep_ocean, corporate |
| tech | 技术分享 | minimal, deep_ocean, sunset |
| summary | 年终总结 | sunset, corporate, deep_ocean |
