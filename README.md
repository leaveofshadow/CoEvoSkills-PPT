# CoEvoSkills PPT - 协同进化排版引擎

基于 CoEvoSkills 算法的智能 PPT 自动生成系统。通过 Producer-Evaluator 双智能体协同进化，自动设计、评估、优化 PPT 排版方案，无需手动调整布局。

## 核心特性

- **协同进化引擎** - Producer 生成方案，Evaluator 精细评分，多轮迭代直至达标
- **17 种固定布局** - Cover / Section / Problem / Solution / Data / Comparison / Team / Timeline / Quote / Chart / ImageHero / End + 5 种扩展布局
- **自由组合系统** - 5 种 PageTemplate x 20 种 Component，灵活拼装页面
- **5 套视觉主题** - 深海蓝 / 日落紫 / 森林绿 / 商务金 / 极简黑
- **5 套模板族** - Elegant / Geometric / Bold / Minimalist / Tech，独立装饰风格
- **10 种场景模板** - 产品路演、商务汇报、论文答辩、年终总结等开箱即用
- **可进化规则** - 进化停滞时规则自动变异，突破局部最优
- **3 种内容源** - 内置模板 / Claude API / OpenAI API

## 快速开始

### 安装依赖

```bash
pip install python-pptx
```

### CLI 进化生成

```bash
# 产品路演 (默认场景)
python run_coevo.py --brief "AI产品路演" --scenario product

# 年终总结，指定模板族
python run_coevo.py --brief "2026年终总结" --scenario summary --family bold

# 论文答辩，指定主题
python run_coevo.py --brief "深度学习论文答辩" --scenario academic --theme minimal

# 列出所有场景
python run_coevo.py --list-scenarios
```

### 手动生成

```python
from generator import PitchDeckGenerator

gen = PitchDeckGenerator(theme="deep_ocean", title="产品路演")

gen.add_cover(title="AI驱动增长", subtitle="智能营销平台",
              tagline="让数据说话", date="2026.04")
gen.add_problem(title="市场痛点", description="传统营销效率低下",
                stats=[{"value": "78%", "label": "成本浪费"}])
gen.add_solution(title="我们的方案", subtitle="AI赋能全链路",
                 features=[{"icon": "🎯", "title": "精准定位", "desc": "AI用户画像分析"}])
gen.add_data(title="核心数据", metrics=[
    {"value": "10M+", "label": "用户量", "change": "+150%"},
    {"value": "99.9%", "label": "可用性", "change": "+0.5%"},
])
gen.add_end(title="感谢关注", contact={
    "email": "hello@example.com", "web": "www.example.com"
})

gen.save("output.pptx")
```

### 组合 API

自由组合页面模板和组件：

```python
gen.add_composed(
    template="2col",
    regions={
        "left": {"component": "metric_cards", "data": {
            "metrics": [
                {"value": "10M+", "label": "用户", "change": "+150%"},
                {"value": "99%", "label": "留存", "change": "+12%"},
            ]
        }},
        "right": {"component": "stat_cards", "data": {
            "stats": [
                {"value": "78%", "label": "市场占有"},
                {"value": "3.2亿", "label": "营收"},
            ]
        }}
    }
)
```

## 项目结构

```
ppt/
├── coevo/                    # 进化引擎
│   ├── orchestrator.py       # 编排器 (Algorithm 1)
│   ├── producer.py           # 生产者 (设计/改进 PPT)
│   ├── evaluator.py          # 评估者 (评分/反馈)
│   ├── skills.py             # 设计技能包 (10场景模板库)
│   ├── rules_engine.py       # 可进化规则引擎
│   ├── archiver.py           # 输出归档
│   └── git_utils.py          # Git 自动提交
├── components/               # 渲染组件 (20种)
├── template_families/        # 模板族 (5套视觉风格)
├── assets/                   # 静态资源
├── outputs/                  # PPTX 输出 (按场景归档)
├── coevo_logs/               # 进化日志 (JSON)
├── generator.py              # 核心生成器
├── layouts.py                # 布局定义 (17种)
├── composition.py            # 组合引擎
├── page_templates.py         # 页面模板 (5种)
├── design_system.py          # 设计系统
├── charts.py                 # 图表生成
├── ai_content.py             # AI 内容生成
├── run_coevo.py              # CLI 入口 (进化)
└── main.py                   # CLI 入口 (手动)
```

## 协同进化原理

```
┌──────────┐    PPT配置    ┌──────────┐
│ Producer │ ──────────► │ Evaluator│
│  生产者   │              │  评估者   │
│          │ ◄────────── │          │
│          │   评分+反馈   │          │
└────┬─────┘              └──────────┘
     │                         │
     │  改进方案               │  分数达标?
     │                         │
     ▼                         ▼
  下一轮迭代              输出最佳方案
```

1. **Producer** 根据需求简报生成 PPT 配置 (布局序列、内容、主题)
2. **Evaluator** 基于场景维度精细评分 (template x scene + component x scene)
3. 评分未达标 → Producer 改进方案 → 重新评估
4. 进化停滞 → 规则引擎自动变异 → 突破局部最优
5. 达标或达到最大轮次 → 输出最佳方案 → 生成 PPTX

## 支持场景

| 场景 | 说明 | 命令 |
|------|------|------|
| product | 产品路演 | `--scenario product` |
| business | 商务汇报 | `--scenario business` |
| academic | 论文答辩 | `--scenario academic` |
| work_report | 述职报告 | `--scenario work_report` |
| company | 公司介绍 | `--scenario company` |
| marketing | 营销策划 | `--scenario marketing` |
| personal | 个人简历 | `--scenario personal` |
| training | 培训课件 | `--scenario training` |
| tech | 技术分享 | `--scenario tech` |
| summary | 年终总结 | `--scenario summary` |

## CLI 参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--brief` | PPT 主题/需求简报 | (必填) |
| `--scenario` | 场景类型 | `product` |
| `--theme` | 视觉主题 | 自动选择 |
| `--family` | 模板族 | 自动选择 |
| `--rounds` | 最大进化轮次 | `5` |
| `--threshold` | 通过阈值 | `7.5` |
| `--provider` | 内容提供者 | `template` |
| `--output` | 输出路径 | 自动归档 |
| `--no-commit` | 跳过 Git 提交 | `false` |

## 依赖

- Python 3.10+
- python-pptx
- (可选) anthropic - Claude API 内容生成
- (可选) openai - OpenAI API 内容生成
