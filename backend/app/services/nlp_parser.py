import json
import re
from typing import Dict, List, Optional, Tuple
import asyncio
import aiohttp

from app.core.config import settings


class NLParser:
    """NLP parser for event text analysis"""

    def __init__(self):
        self.llm_model = settings.LLM_MODEL
        self.dataflow_url = settings.DATAFLOW_URL

    async def parse_event(self, text: str) -> Dict[str, float]:
        """
        Parse event text and extract impact vector

        Args:
            text: Event/news text

        Returns:
            Dictionary of entity -> impact score
        """
        # Try DataFlow first if available
        if settings.DATAFLOW_URL:
            try:
                return await self._parse_with_dataflow(text)
            except Exception as e:
                print(f"DataFlow parsing failed: {e}")

        # Fallback to LLM-based parsing
        return await self._parse_with_llm(text)

    async def _parse_with_dataflow(self, text: str) -> Dict[str, float]:
        """Parse using DataFlow pipeline"""
        # TODO: Implement DataFlow API call
        # This is a placeholder for DataFlow integration
        async with aiohttp.ClientSession() as session:
            payload = {
                "text": text,
                "pipeline": "event_impact_analysis"
            }
            async with session.post(
                f"{self.dataflow_url}/api/analyze",
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._extract_impacts_from_dataflow(data)
                else:
                    raise Exception(f"DataFlow API error: {response.status}")

    async def _parse_with_llm(self, text: str) -> Dict[str, float]:
        """Parse using LLM API"""
        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL
            )

            prompt = self._build_llm_prompt(text)

            response = await client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": "你是一个金融事件分析专家。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)
            return self._extract_impacts_from_llm(result)

        except Exception as e:
            print(f"LLM parsing failed: {e}")
            # Final fallback: rule-based extraction
            return self._parse_with_rules(text)

    def _build_llm_prompt(self, text: str) -> str:
        """Build prompt for LLM analysis"""
        return f"""
从以下新闻中抽取实体（公司/行业/商品）、情感极性（positive/negative/neutral）、强度（0-1）、确定性（0-1）。
输出JSON数组，每个元素包含：entity, type, polarity, strength, confidence。

规则：
1. 实体识别：提取提到的公司股票代码（如台积电→TSM/2330.TW）、行业（半导体）、商品（芯片）
2. 情感极性：positive=1, negative=-1, neutral=0
3. 强度：0-1，表示影响程度
4. 确定性：0-1，表示判断的置信度

新闻：{text}

输出示例：
[
  {{
    "entity": "TSM",
    "type": "company",
    "polarity": -1,
    "strength": 0.8,
    "confidence": 0.9
  }},
  {{
    "entity": "semiconductor_industry",
    "type": "industry",
    "polarity": -1,
    "strength": 0.7,
    "confidence": 0.8
  }}
]

现在分析上面的新闻：
"""

    def _extract_impacts_from_llm(self, llm_result: dict) -> Dict[str, float]:
        """Extract impacts from LLM response"""
        impacts = {}

        if isinstance(llm_result, list):
            items = llm_result
        elif "impacts" in llm_result:
            items = llm_result["impacts"]
        else:
            items = [llm_result]

        for item in items:
            if not isinstance(item, dict):
                continue

            entity = item.get("entity", "")
            polarity = item.get("polarity", 0)
            strength = item.get("strength", 0.5)
            confidence = item.get("confidence", 0.7)

            if entity and isinstance(polarity, (int, float)) and isinstance(strength, (int, float)):
                # Calculate impact score: polarity * strength * confidence
                impact = polarity * strength * confidence
                impacts[entity] = float(impact)

        return impacts

    def _extract_impacts_from_dataflow(self, dataflow_result: dict) -> Dict[str, float]:
        """Extract impacts from DataFlow response"""
        # TODO: Implement based on DataFlow output format
        # Placeholder implementation
        impacts = {}
        if "entities" in dataflow_result:
            for entity_info in dataflow_result["entities"]:
                entity = entity_info.get("id", "")
                impact = entity_info.get("impact_score", 0.0)
                if entity:
                    impacts[entity] = float(impact)
        return impacts

    def _parse_with_rules(self, text: str) -> Dict[str, float]:
        """Rule-based fallback parsing"""
        impacts = {}

        # Simple keyword matching for demonstration
        keywords = {
            "台积电": "TSM",
            "TSMC": "TSM",
            "英伟达": "NVDA",
            "NVIDIA": "NVDA",
            "英特尔": "INTC",
            "Intel": "INTC",
            "AMD": "AMD",
            "半导体": "semiconductor_industry",
            "芯片": "chip",
            "关税": "tariff",
            "特朗普": "trump_policy"
        }

        # Sentiment keywords
        positive_words = ["利好", "上涨", "增长", "突破", "创新高", "看好"]
        negative_words = ["利空", "下跌", "下滑", "跌破", "创新低", "看空"]

        text_lower = text.lower()

        # Check sentiment
        sentiment = 0
        for word in positive_words:
            if word in text:
                sentiment = 1
                break
        for word in negative_words:
            if word in text:
                sentiment = -1
                break

        # If no clear sentiment, use neutral
        if sentiment == 0:
            sentiment = 0

        # Match entities
        for keyword, entity in keywords.items():
            if keyword in text or keyword.lower() in text_lower:
                # Simple impact calculation
                impact = sentiment * 0.5  # Default strength 0.5
                impacts[entity] = float(impact)

        # If no entities found, add a generic impact
        if not impacts:
            impacts["general_event"] = float(sentiment * 0.3)

        return impacts

    async def analyze_sentiment(self, text: str) -> Tuple[float, float]:
        """
        Analyze sentiment of text

        Returns:
            Tuple of (sentiment_score, confidence)
            sentiment_score: -1 to 1
            confidence: 0 to 1
        """
        # Simple rule-based sentiment analysis
        positive_patterns = [
            r"利好", r"上涨", r"增长", r"突破", r"创新高", r"看好",
            r"positive", r"bullish", r"rise", r"gain"
        ]
        negative_patterns = [
            r"利空", r"下跌", r"下滑", r"跌破", r"创新低", r"看空",
            r"negative", r"bearish", r"fall", r"drop", r"decline"
        ]

        text_lower = text.lower()
        positive_count = sum(1 for pattern in positive_patterns if re.search(pattern, text_lower))
        negative_count = sum(1 for pattern in negative_patterns if re.search(pattern, text_lower))

        total = positive_count + negative_count
        if total > 0:
            sentiment = (positive_count - negative_count) / total
            confidence = min(total / 10, 1.0)  # More matches = higher confidence
        else:
            sentiment = 0.0
            confidence = 0.3

        return sentiment, confidence