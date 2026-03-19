#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LLM integration module for DigitalProfile using Zhipu GLM-4-flash."""

import os
import json
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import re


@dataclass
class LLMResponse:
    """Response from LLM."""

    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str


class ZhipuClient:
    """Zhipu GLM-4-flash API client."""

    SYSTEM_PROMPT = """你是一个专业的个人数字画像分析助手。你的任务是分析用户提供的文档内容，提取有价值的信息来构建个人画像。

请始终以结构化的JSON格式输出结果，确保：
1. 信息准确，基于提供的文档内容
2. 分类合理，层次清晰
3. 置信度评分客观（0-1之间）
4. 提供具体的证据支持

输出语言应与输入文档的语言保持一致。"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "glm-4-flash",
        temperature: float = 0.7,
        max_tokens: int = 4000,
        timeout: int = 60,
    ):
        """Initialize Zhipu client.

        Args:
            api_key: Zhipu API key (defaults to ZHIPU_API_KEY env var)
            model: Model name
            temperature: Generation temperature
            max_tokens: Maximum tokens to generate
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or os.getenv("ZHIPU_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Zhipu API key not provided. Set ZHIPU_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

        # Initialize client
        self._init_client()

        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.5  # 500ms between requests

    def _init_client(self) -> None:
        """Initialize Zhipu AI client."""
        try:
            from zhipuai import ZhipuAI

            self.client = ZhipuAI(api_key=self.api_key)

        except ImportError:
            raise ImportError(
                "zhipuai not installed. Install with: pip install zhipuai"
            )

    def _rate_limit(self) -> None:
        """Apply rate limiting."""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_request_interval:
            time.sleep(self.min_request_interval - elapsed)
        self.last_request_time = time.time()

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Send chat completion request.

        Args:
            messages: List of message dictionaries
            temperature: Override default temperature
            max_tokens: Override default max tokens

        Returns:
            LLMResponse object
        """
        self._rate_limit()

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens,
            )

            return LLMResponse(
                content=response.choices[0].message.content,
                model=response.model,
                usage={
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens,
                },
                finish_reason=response.choices[0].finish_reason,
            )

        except Exception as e:
            raise RuntimeError(f"Zhipu API error: {e}")

    def analyze(
        self,
        prompt: str,
        context: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        """Analyze content with optional context.

        Args:
            prompt: User prompt
            context: Additional context
            system_prompt: Custom system prompt

        Returns:
            Analysis result
        """
        messages = [
            {"role": "system", "content": system_prompt or self.SYSTEM_PROMPT},
        ]

        if context:
            messages.append({
                "role": "user",
                "content": f"上下文信息：\n{context}\n\n问题：{prompt}",
            })
        else:
            messages.append({"role": "user", "content": prompt})

        response = self.chat(messages)
        return response.content

    def extract_knowledge_domains(self, content: str) -> Dict[str, Any]:
        """Extract knowledge domains from content.

        Args:
            content: Document content

        Returns:
            Extracted knowledge domains
        """
        prompt = """分析以下文档内容，提取知识领域信息。

请识别：
1. 主要知识领域（如：机器学习、前端开发、项目管理等）
2. 每个领域的熟练程度（beginner/intermediate/expert）
3. 关键术语和概念
4. 支持证据

以JSON格式输出：
{
  "domains": [
    {
      "name": "领域名称",
      "level": "熟练程度",
      "keywords": ["关键词1", "关键词2"],
      "evidence": "支持证据",
      "confidence": 0.85
    }
  ]
}

文档内容：
"""
        result = self.analyze(prompt + content[:10000])  # Limit content length

        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', result)
            if json_match:
                return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

        return {"domains": [], "raw_response": result}

    def extract_skills(self, content: str) -> Dict[str, Any]:
        """Extract skills from content.

        Args:
            content: Document/content to analyze

        Returns:
            Extracted skills
        """
        prompt = """分析以下内容，推断技术技能。

请识别：
1. 编程语言和框架
2. 工具和软件
3. 技能熟练度（beginner/intermediate/advanced/expert）

以JSON格式输出：
{
  "skills": [
    {
      "name": "技能名称",
      "category": "programming/framework/tool/etc",
      "level": "熟练程度",
      "evidence": "支持证据",
      "confidence": 0.90
    }
  ]
}

内容：
"""
        result = self.analyze(prompt + content[:10000])

        try:
            json_match = re.search(r'\{[\s\S]*\}', result)
            if json_match:
                return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

        return {"skills": [], "raw_response": result}

    def extract_projects(self, content: str) -> Dict[str, Any]:
        """Extract project experiences from content.

        Args:
            content: Document content

        Returns:
            Extracted projects
        """
        prompt = """分析以下内容，识别项目经历。

请提取：
1. 项目名称
2. 项目描述
3. 用户角色
4. 使用的技术
5. 时间范围（如果能确定）

以JSON格式输出：
{
  "projects": [
    {
      "name": "项目名称",
      "description": "项目描述",
      "role": "角色",
      "technologies": ["技术1", "技术2"],
      "time_period": "时间范围",
      "confidence": 0.80
    }
  ]
}

内容：
"""
        result = self.analyze(prompt + content[:10000])

        try:
            json_match = re.search(r'\{[\s\S]*\}', result)
            if json_match:
                return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

        return {"projects": [], "raw_response": result}

    def generate_summary(self, content: str) -> str:
        """Generate a summary of the content.

        Args:
            content: Content to summarize

        Returns:
            Summary text
        """
        prompt = f"""请用简洁的语言总结以下内容（不超过200字）：

{content[:5000]}

总结："""

        return self.analyze(prompt)

    def answer_question(
        self,
        question: str,
        context: List[str],
        include_sources: bool = True,
    ) -> Dict[str, Any]:
        """Answer a question based on context.

        Args:
            question: User question
            context: List of relevant context chunks
            include_sources: Whether to include source citations

        Returns:
            Answer with optional sources
        """
        context_text = "\n\n---\n\n".join(context[:5])  # Limit context

        prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明。

上下文：
{context_text}

问题：{question}

请提供准确、有帮助的回答。"""

        answer = self.analyze(prompt)

        result = {
            "question": question,
            "answer": answer,
        }

        if include_sources and context:
            result["sources"] = [c[:200] + "..." for c in context[:3]]

        return result
