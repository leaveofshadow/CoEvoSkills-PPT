"""
世界上最好的PPT排版引擎 - AI内容生成
支持：模板生成(默认) / Claude API / OpenAI API
输入主题，自动生成完整路演PPT内容。
"""

import json

# ============================================================
# Prompt Template
# ============================================================

PITCH_PROMPT = """你是一位顶级路演PPT内容专家。根据用户提供的产品/公司信息，生成一份完整的路演PPT内容。

要求：
- 内容精炼、有冲击力、投资人视角
- 数字和事实要有说服力（可以用合理的估算）
- 中文输出
- 严格按照JSON格式输出，不要包含markdown代码块标记

请生成以下JSON结构：

{
  "cover": {
    "title": "产品/公司名",
    "subtitle": "一句话描述（15字以内）",
    "tagline": "品牌标语",
    "date": "日期"
  },
  "problem": {
    "title": "行业痛点",
    "description": "2-3句描述核心痛点",
    "stats": [
      {"value": "数字", "label": "说明"},
      {"value": "数字", "label": "说明"},
      {"value": "数字", "label": "说明"}
    ]
  },
  "solution": {
    "title": "解决方案",
    "subtitle": "一句话概括",
    "features": [
      {"icon": "单个字母缩写", "title": "特性名", "desc": "一句话描述"},
      {"icon": "单个字母缩写", "title": "特性名", "desc": "一句话描述"},
      {"icon": "单个字母缩写", "title": "特性名", "desc": "一句话描述"}
    ]
  },
  "data": {
    "title": "核心数据",
    "subtitle": "数据说明",
    "metrics": [
      {"value": "指标值", "label": "指标名", "change": "+XX%"},
      {"value": "指标值", "label": "指标名", "change": "+XX%"}
    ],
    "description": "数据说明"
  },
  "competition": {
    "title": "竞争优势",
    "headers": ["特性", "我们", "竞品A", "竞品B"],
    "rows": [
      ["特性1", [true, false, false]],
      ["特性2", [true, true, false]],
      ["特性3", [true, false, true]],
      ["特性4", [true, true, false]]
    ]
  },
  "team": {
    "title": "核心团队",
    "members": [
      {"name": "姓名", "role": "职位", "bio": "一句话简介", "color": "#hex颜色"},
      {"name": "姓名", "role": "职位", "bio": "一句话简介", "color": "#hex颜色"},
      {"name": "姓名", "role": "职位", "bio": "一句话简介", "color": "#hex颜色"}
    ]
  },
  "timeline": {
    "title": "发展里程碑",
    "milestones": [
      {"date": "时间", "title": "事件", "desc": "简述"},
      {"date": "时间", "title": "事件", "desc": "简述"},
      {"date": "时间", "title": "事件", "desc": "简述"},
      {"date": "时间", "title": "事件", "desc": "简述"},
      {"date": "时间", "title": "事件", "desc": "简述"}
    ]
  },
  "quote": {
    "quote": "一句有冲击力的引用",
    "author": "引用来源",
    "source": "出处"
  },
  "end": {
    "title": "谢谢",
    "subtitle": "一句话",
    "contact": {
      "email": "邮箱",
      "web": "网址",
      "phone": "电话"
    }
  }
}

产品/公司信息如下："""


# ============================================================
# Template Generator (无需API)
# ============================================================

class TemplateGenerator:
    """模板生成器 - 根据主题生成合理的占位内容"""

    def generate_pitch(self, topic: str, industry: str = "",
                       stage: str = "seed") -> dict:
        return {
            "cover": {
                "title": topic,
                "subtitle": f"新一代{industry}智能平台" if industry else "下一代智能解决方案",
                "tagline": "重新定义行业未来",
                "date": "2026年",
            },
            "problem": {
                "title": "行业痛点",
                "description": (
                    f"当前{industry}行业面临效率低下、成本高昂、体验不佳三大核心问题。"
                    "传统方案已无法满足快速增长的市场需求，行业急需技术革新。"
                ),
                "stats": [
                    {"value": "73%", "label": f"{industry}企业效率低于预期" if industry else "企业效率低于预期"},
                    {"value": "$3.6B", "label": "年均浪费成本"},
                    {"value": "45天", "label": "平均处理周期"},
                ],
            },
            "solution": {
                "title": "解决方案",
                "subtitle": f"基于AI的{topic}全流程解决方案",
                "features": [
                    {
                        "icon": "AI",
                        "title": "智能引擎",
                        "desc": "基于大模型的智能决策引擎，自动化处理核心业务流程",
                    },
                    {
                        "icon": "R",
                        "title": "实时分析",
                        "desc": "毫秒级数据处理，实时洞察业务变化趋势",
                    },
                    {
                        "icon": "E",
                        "title": "生态集成",
                        "desc": "开放API架构，无缝对接现有系统，快速部署上线",
                    },
                ],
            },
            "data": {
                "title": "业务数据",
                "subtitle": "上线以来的核心增长指标",
                "metrics": [
                    {"value": "5,000+", "label": "活跃用户", "change": "+320%"},
                    {"value": "96.8%", "label": "客户满意度", "change": "+18%"},
                    {"value": "$1.2M", "label": "年度收入", "change": "+580%"},
                    {"value": "< 2s", "label": "平均响应时间", "change": "-92%"},
                ],
                "description": "数据截至2026年Q1。",
            },
            "competition": {
                "title": "竞争优势",
                "headers": ["特性", topic, "传统方案A", "传统方案B"],
                "rows": [
                    ["AI智能分析", [True, False, False]],
                    ["实时数据处理", [True, False, True]],
                    ["开放API集成", [True, True, False]],
                    ["一键部署", [True, False, False]],
                    ["企业级安全", [True, True, True]],
                ],
            },
            "team": {
                "title": "核心团队",
                "members": [
                    {
                        "name": "张明",
                        "role": "CEO / 联合创始人",
                        "bio": "10年行业经验，前大厂VP",
                        "color": "#4A90D9",
                    },
                    {
                        "name": "李芳",
                        "role": "CTO / 联合创始人",
                        "bio": "AI博士，顶会论文20+",
                        "color": "#7B68EE",
                    },
                    {
                        "name": "王强",
                        "role": "COO",
                        "bio": "前咨询合伙人，运营专家",
                        "color": "#20B2AA",
                    },
                    {
                        "name": "赵婷",
                        "role": "CMO",
                        "bio": "品牌营销专家，增长黑客",
                        "color": "#FF6B6B",
                    },
                ],
            },
            "timeline": {
                "title": "发展里程碑",
                "milestones": [
                    {"date": "2025.Q1", "title": "项目启动", "desc": "核心团队组建"},
                    {"date": "2025.Q3", "title": "产品上线", "desc": "MVP版本发布"},
                    {"date": "2025.Q4", "title": "种子轮融资", "desc": "获得500万投资"},
                    {"date": "2026.Q1", "title": "用户增长", "desc": "突破5000用户"},
                    {"date": "2026.Q3", "title": "A轮融资", "desc": "目标2000万"},
                ],
            },
            "quote": {
                "quote": (
                    "在这个行业中，谁能率先将AI技术与业务深度融合，"
                    "谁就将定义下一个十年的竞争格局。"
                ),
                "author": "行业研究报告",
                "source": "2026年行业趋势白皮书",
            },
            "end": {
                "title": "谢谢",
                "subtitle": f"期待与您一起推动{topic}的未来",
                "contact": {
                    "email": f"hello@{topic.lower().replace(' ', '')}.com",
                    "web": f"www.{topic.lower().replace(' ', '')}.com",
                    "phone": "400-888-8888",
                },
            },
        }


# ============================================================
# AI Generator (Claude / OpenAI)
# ============================================================

class AIGenerator:
    """AI驱动的内容生成器 — 支持 Anthropic / OpenAI / ZhiPu (BigModel)"""

    def __init__(self, provider: str = "anthropic", api_key: str = None,
                 model: str = None, base_url: str = None):
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.base_url = base_url

    def generate_pitch(self, topic: str, industry: str = "",
                       stage: str = "seed") -> dict:
        user_msg = f"产品/公司名称：{topic}\n"
        if industry:
            user_msg += f"所属行业：{industry}\n"
        user_msg += f"融资阶段：{stage}\n"

        return self._call_llm_with_system(PITCH_PROMPT, user_msg)

    def _call_llm(self, prompt: str) -> str:
        """通用LLM调用 — 返回原始文本"""
        if self.provider in ("anthropic", "zhipu"):
            return self._call_anthropic_raw(prompt)
        elif self.provider == "openai":
            return self._call_openai_raw(prompt)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")

    def _call_llm_with_system(self, system: str, user_msg: str) -> dict:
        """带system prompt的LLM调用 — 返回解析后的JSON"""
        if self.provider in ("anthropic", "zhipu"):
            text = self._call_anthropic_raw(user_msg, system=system)
        elif self.provider == "openai":
            text = self._call_openai_raw(user_msg, system=system)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
        return self._parse_json(text)

    def _get_anthropic_client(self):
        """创建 Anthropic 兼容客户端 (支持 ZhiPu)"""
        import anthropic
        api_key = self.api_key or self._env_key("ANTHROPIC_API_KEY")
        kwargs = {"api_key": api_key}
        if self.base_url:
            kwargs["base_url"] = self.base_url
        return anthropic.Anthropic(**kwargs)

    def _get_anthropic_model(self) -> str:
        if self.model:
            return self.model
        if self.provider == "zhipu":
            return "glm-5.1"
        return "claude-sonnet-4-20250514"

    def _call_anthropic_raw(self, user_msg: str, system: str = "") -> str:
        """Anthropic API 原始调用"""
        client = self._get_anthropic_client()
        model = self._get_anthropic_model()
        kwargs = {
            "model": model,
            "max_tokens": 4096,
            "messages": [{"role": "user", "content": user_msg}],
        }
        if system:
            kwargs["system"] = system
        response = client.messages.create(**kwargs)
        return response.content[0].text

    def _call_openai_raw(self, user_msg: str, system: str = "") -> str:
        """OpenAI API 原始调用"""
        from openai import OpenAI
        api_key = self.api_key or self._env_key("OPENAI_API_KEY")
        client = OpenAI(api_key=api_key)
        model = self.model or "gpt-4o"
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": user_msg})
        response = client.chat.completions.create(
            model=model,
            messages=messages,
        )
        return response.choices[0].message.content

    @staticmethod

    @staticmethod
    def _env_key(name: str) -> str:
        import os
        key = os.environ.get(name)
        if not key:
            raise ValueError(
                f"API key not found. Set {name} env var or pass api_key param."
            )
        return key

    @staticmethod
    def _parse_json(text: str) -> dict:
        """解析AI返回的JSON（容错处理）"""
        # 去除可能的markdown代码块标记
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            text = "\n".join(lines)
        return json.loads(text)


# ============================================================
# Factory
# ============================================================

def create_generator(provider: str = "template", api_key: str = None,
                     model: str = None, base_url: str = None):
    """
    创建内容生成器

    provider: "template" (默认) | "anthropic" | "openai" | "zhipu"
    api_key: API密钥
    model: 模型名称
    base_url: 自定义API地址
    """
    if provider == "template":
        return TemplateGenerator()
    elif provider == "zhipu":
        return AIGenerator(
            provider="zhipu",
            api_key=api_key,
            model=model or "glm-5.1",
            base_url=base_url or "https://open.bigmodel.cn/api/anthropic",
        )
    else:
        return AIGenerator(provider=provider, api_key=api_key, model=model, base_url=base_url)
