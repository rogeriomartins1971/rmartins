from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from enum import Enum


class LLMProvider(str, Enum):
    OPENAI_GPT4 = "openai_gpt4"
    OPENAI_GPT35 = "openai_gpt35"
    ANTHROPIC_CLAUDE = "anthropic_claude"
    GOOGLE_GEMINI = "google_gemini"
    COHERE_COMMAND = "cohere_command"


class BrandAnalysisRequest(BaseModel):
    brand: str = Field(..., description="Nome da marca principal a ser analisada")
    competitors: List[str] = Field(..., description="Lista de concorrentes")
    query: str = Field(..., description="Pergunta/prompt para enviar às LLMs")
    llm_providers: List[LLMProvider] = Field(
        default=[
            LLMProvider.OPENAI_GPT4,
            LLMProvider.ANTHROPIC_CLAUDE,
            LLMProvider.GOOGLE_GEMINI
        ],
        description="LLMs a serem consultadas"
    )


class BrandMention(BaseModel):
    brand: str
    position: int
    context: str
    sentiment_score: float


class LLMResponse(BaseModel):
    provider: str
    response_text: str
    mentions: List[BrandMention]
    total_tokens: Optional[int] = None
    response_time: float


class RankingAnalysis(BaseModel):
    brand: str
    average_position: float
    mention_count: int
    top_position_count: int
    sentiment_average: float
    llm_rankings: Dict[str, int]


class AnalysisResult(BaseModel):
    query: str
    timestamp: str
    llm_responses: List[LLMResponse]
    rankings: List[RankingAnalysis]
    winner: str
    summary: Dict[str, any]
