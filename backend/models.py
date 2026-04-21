from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum
import uuid
from datetime import datetime


class LLMProvider(str, Enum):
    OPENAI_GPT4 = "openai_gpt4"
    OPENAI_GPT35 = "openai_gpt35"
    ANTHROPIC_CLAUDE = "anthropic_claude"
    GOOGLE_GEMINI = "google_gemini"
    COHERE_COMMAND = "cohere_command"


# ─────────────────────────────────────────────
# Brand Ranking models (existing)
# ─────────────────────────────────────────────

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
    summary: Dict[str, Any]


# ─────────────────────────────────────────────
# GEO / AEO models (new)
# ─────────────────────────────────────────────

class FAQVariation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str
    answer: str


class FAQEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str
    answer: str
    context: Optional[str] = None   # e.g. brand name, product, niche
    topic: Optional[str] = None     # category / tag
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    variations: List[FAQVariation] = []
    status: str = "pending"         # pending | has_variations | validated


class CreateFAQRequest(BaseModel):
    question: str = Field(..., description="Pergunta original do FAQ")
    answer: str = Field(..., description="Resposta original do FAQ")
    context: Optional[str] = Field(None, description="Contexto adicional (empresa, produto, nicho)")
    topic: Optional[str] = Field(None, description="Tópico / categoria")


class GenerateVariationsRequest(BaseModel):
    num_variations: int = Field(default=10, ge=1, le=50, description="Número de variações a gerar")
    llm_provider: LLMProvider = Field(default=LLMProvider.ANTHROPIC_CLAUDE)


class ValidationTestResult(BaseModel):
    provider: str
    question_asked: str
    response_text: str
    response_time: float
    mentions_key_info: bool
    relevance_score: float
    with_context: bool


class FAQValidationResult(BaseModel):
    faq_id: str
    faq_question: str
    timestamp: str
    results_without_context: List[ValidationTestResult]
    results_with_context: List[ValidationTestResult]
    overall_score: float
    improvement_with_context: float


class ExportFormat(str, Enum):
    OPENAI_FINETUNE = "openai_finetune"
    JSONL = "jsonl"
    CSV = "csv"


class IngestRequest(BaseModel):
    faq_ids: List[str]
    llm_providers: List[LLMProvider] = Field(default=[LLMProvider.OPENAI_GPT35])
    export_format: ExportFormat = ExportFormat.OPENAI_FINETUNE
    system_prompt: Optional[str] = None
    include_variations: bool = True
    submit_finetune: bool = False    # actually send to OpenAI fine-tuning API


class IngestResult(BaseModel):
    faq_ids: List[str]
    total_pairs: int
    export_format: str
    data: Any
    finetune_job_id: Optional[str] = None
    timestamp: str


class ValidateFAQRequest(BaseModel):
    llm_providers: List[LLMProvider] = Field(default=[LLMProvider.ANTHROPIC_CLAUDE])
