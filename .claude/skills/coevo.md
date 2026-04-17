# /coevo - CoEvoSkills PPT 协同进化技能

使用 CoEvoSkills 协同进化架构，设计并生成世界上最好的PPT。

## 用法
```
/cooe <主题描述>
/cooe AI产品路演
/coeo 年终总结 --scenario summary
```

## 工作流程

### Step 1: 解析输入
- 提取PPT主题(brief)和可选场景(scenario)
- 如果用户未指定场景，根据主题关键词自动推断:
  - 产品/路演/pitch → product
  - 汇报/商务/报告 → business
  - 论文/答辩/开题 → academic
  - 述职 → work_report
  - 公司/介绍 → company
  - 营销/策划/市场 → marketing
  - 简历/自我介绍 → personal
  - 培训/课件 → training
  - 技术/分享/架构 → tech
  - 总结/年终/回顾 → summary

### Step 2: 运行协同进化循环

你(Claude Code)是编排器。按以下流程执行:

```
Round 0: Producer Agent 生成初始PPT配置
Round 1-N: 循环 {
  1. 用 Agent 工具加载 evaluator agent 评估配置
  2. 如果评估通过 (score >= 7.5 且无维度 < 4): 结束
  3. 用 Agent 工具加载 producer agent 改进配置
  4. (可选) 如果某维度 < 5, 派生对应子智能体协助
  5. 更新 best_config
}
最终: 用 generator.py 生成PPT文件
```

### Step 3: Agent 工具调用方式

#### 生产者 Agent
```
Agent(
  description="PPT设计-Producer",
  prompt="你是PPT生产者智能体。请阅读 .claude/agents/producer.md 获取完整指令。

需求简报: <brief>
场景: <scenario>
评估反馈: <上一轮的feedback JSON，首轮为null>

请输出完整的PPT配置JSON，包含theme和slides数组。",
  subagent_type="general-purpose"
)
```

#### 评估者 Agent
```
Agent(
  description="PPT评估-Evaluator",
  prompt="你是PPT评估者智能体。请阅读 .claude/agents/evaluator.md 获取完整指令。

需求简报: <brief>
PPT配置:
<config JSON>

请输出评估结果JSON。",
  subagent_type="general-purpose"
)
```

#### 子智能体 (按需派生)
```
Agent(
  description="PPT配色专家",
  prompt="你是配色专家子智能体。请阅读 .claude/agents/color-specialist.md 获取完整指令。

输入: <当前配置+评估反馈>",
  subagent_type="general-purpose"
)
```

### Step 4: 生成PPT文件

获得最终配置后，运行Python生成PPT:
```python
cd E:/work/person/note/paiban/ppt/
python run_coevo.py --brief "<brief>" --scenario <scenario> --output "output_<scenario>.pptx"
```

或直接用Python代码:
```python
from generator import PitchDeckGenerator
# 用最终配置生成PPT
```

### Step 5: 保存进化日志

将完整的进化过程保存到 `coevo_logs/` 目录:
- 每轮的配置、评分、改进记录
- 最终的最优配置
- 收敛状态

## Python 辅助模块

当不使用 Claude Code Agent 时，可以直接用 Python 模块:

```bash
# Template模式 (无需API key)
python run_coevo.py --brief "AI产品" --scenario product --provider template

# Claude模式
python run_coevo.py --brief "AI产品" --scenario product --provider claude --api-key sk-xxx

# 查看所有场景
python run_coevo.py --list-scenarios
```

## 进化日志格式

```json
{
  "best_config": {...},
  "best_score": 8.2,
  "converged": true,
  "total_rounds": 3,
  "log": [
    {
      "round": 1,
      "score": 6.8,
      "passed": false,
      "severity": "major",
      "theme": "deep_ocean",
      "slide_count": 8,
      "layouts": ["cover", "problem", ...],
      "dimensions": {"hierarchy": 7, ...},
      "improvements": ["..."]
    }
  ]
}
```

## 注意事项

1. **信息隔离**: 评估者只能看到PPT配置JSON，不能看到生产者的推理
2. **Best snapshot**: 始终追踪最高分配置，后续轮次退化时不丢失最优
3. **停滞检测**: 连续3轮分数差 < 0.3 时触发算法替代
4. **上下文容量**: 累积反馈不超过10条，超出时裁剪最早的
5. **测试升级**: 评估标准随轮次递增，后期评估更严格
