from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List
import uvicorn

from models import (
    # Brand Ranking
    BrandAnalysisRequest, AnalysisResult, LLMResponse,
    # GEO / AEO
    FAQEntry, CreateFAQRequest, GenerateVariationsRequest,
    FAQValidationResult, ValidateFAQRequest,
    IngestRequest, IngestResult,
)
from llm_service import LLMService
from analyzer import BrandAnalyzer
from faq_service import FAQService
from validation_service import ValidationService
from ingest_service import IngestService

app = FastAPI(
    title="GEO & AEO SaaS + Brand Ranking",
    description=(
        "Plataforma de Generative Engine Optimization (GEO) e "
        "Answer Engine Optimization (AEO) com análise de ranking de marcas."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Service instances ──────────────────────────────────────────────────────────
llm_service = LLMService()
analyzer = BrandAnalyzer()
faq_service = FAQService()
validation_service = ValidationService(llm_service)
ingest_service = IngestService()


# ══════════════════════════════════════════════════════════════════════════════
# Root / Health
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/")
async def root():
    return {
        "message": "GEO & AEO SaaS API",
        "version": "2.0.0",
        "modules": {
            "geo_aeo": "/api/geo",
            "brand_ranking": "/api/analyze",
            "health": "/health",
        },
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# ══════════════════════════════════════════════════════════════════════════════
# Brand Ranking (existing)
# ══════════════════════════════════════════════════════════════════════════════

@app.post("/api/analyze", response_model=AnalysisResult)
async def analyze_brand_ranking(request: BrandAnalysisRequest):
    """Analisa o ranqueamento de marcas nas respostas das LLMs."""
    try:
        all_brands = [request.brand] + request.competitors
        llm_responses = await llm_service.query_all_llms(
            prompt=request.query,
            providers=request.llm_providers,
        )
        for response in llm_responses:
            response.mentions = analyzer.extract_brand_mentions(
                text=response.response_text, brands=all_brands
            )
        rankings = analyzer.analyze_rankings(llm_responses, all_brands)
        winner = analyzer.determine_winner(rankings)
        summary = analyzer.generate_summary(rankings, llm_responses)

        return AnalysisResult(
            query=request.query,
            timestamp=datetime.now().isoformat(),
            llm_responses=llm_responses,
            rankings=rankings,
            winner=winner,
            summary=summary,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar análise: {e}")


@app.get("/api/providers")
async def get_available_providers():
    return {
        "providers": [
            {"id": "openai_gpt4",      "name": "OpenAI GPT-4",      "status": "available"},
            {"id": "openai_gpt35",     "name": "OpenAI GPT-3.5",    "status": "available"},
            {"id": "anthropic_claude", "name": "Anthropic Claude",  "status": "available"},
            {"id": "google_gemini",    "name": "Google Gemini",     "status": "available"},
            {"id": "cohere_command",   "name": "Cohere Command",    "status": "available"},
        ]
    }


# ══════════════════════════════════════════════════════════════════════════════
# GEO / AEO – FAQ Management
# ══════════════════════════════════════════════════════════════════════════════

@app.post("/api/geo/faq", response_model=FAQEntry, tags=["GEO/AEO"])
async def create_faq(request: CreateFAQRequest):
    """Cria um novo par FAQ (pergunta + resposta)."""
    return faq_service.create_faq(request)


@app.get("/api/geo/faq", response_model=List[FAQEntry], tags=["GEO/AEO"])
async def list_faqs():
    """Lista todos os FAQs cadastrados."""
    return faq_service.list_faqs()


@app.get("/api/geo/faq/{faq_id}", response_model=FAQEntry, tags=["GEO/AEO"])
async def get_faq(faq_id: str):
    """Retorna um FAQ específico."""
    faq = faq_service.get_faq(faq_id)
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ não encontrado.")
    return faq


@app.put("/api/geo/faq/{faq_id}", response_model=FAQEntry, tags=["GEO/AEO"])
async def update_faq(faq_id: str, request: CreateFAQRequest):
    """Atualiza um FAQ existente."""
    faq = faq_service.update_faq(faq_id, request)
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ não encontrado.")
    return faq


@app.delete("/api/geo/faq/{faq_id}", tags=["GEO/AEO"])
async def delete_faq(faq_id: str):
    """Remove um FAQ."""
    if not faq_service.delete_faq(faq_id):
        raise HTTPException(status_code=404, detail="FAQ não encontrado.")
    return {"message": "FAQ removido com sucesso."}


# ══════════════════════════════════════════════════════════════════════════════
# GEO / AEO – Variation Generation
# ══════════════════════════════════════════════════════════════════════════════

@app.post("/api/geo/faq/{faq_id}/variations", response_model=FAQEntry, tags=["GEO/AEO"])
async def generate_variations(faq_id: str, request: GenerateVariationsRequest):
    """
    Gera N variações do FAQ usando uma LLM.
    As variações são armazenadas junto ao FAQ.
    """
    try:
        return await faq_service.generate_variations(faq_id, request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao gerar variações: {e}")


# ══════════════════════════════════════════════════════════════════════════════
# GEO / AEO – Validation
# ══════════════════════════════════════════════════════════════════════════════

@app.post("/api/geo/faq/{faq_id}/validate", response_model=FAQValidationResult, tags=["GEO/AEO"])
async def validate_faq(faq_id: str, request: ValidateFAQRequest):
    """
    Valida um FAQ testando-o contra LLMs.
    Compara respostas com e sem injeção de contexto (FAQ como system prompt).
    """
    faq = faq_service.get_faq(faq_id)
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ não encontrado.")
    try:
        return await validation_service.validate_faq(faq, request.llm_providers)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na validação: {e}")


# ══════════════════════════════════════════════════════════════════════════════
# GEO / AEO – Ingest / Export
# ══════════════════════════════════════════════════════════════════════════════

@app.post("/api/geo/ingest", response_model=IngestResult, tags=["GEO/AEO"])
async def ingest_faqs(request: IngestRequest):
    """
    Exporta FAQs selecionados como dataset de fine-tuning (OpenAI JSONL, JSONL, CSV).
    Se submit_finetune=true e export_format=openai_finetune, submete um job de
    fine-tuning diretamente à API da OpenAI.
    """
    faqs = [faq_service.get_faq(fid) for fid in request.faq_ids]
    faqs = [f for f in faqs if f is not None]
    if not faqs:
        raise HTTPException(status_code=404, detail="Nenhum FAQ encontrado para os IDs informados.")

    try:
        result = ingest_service.export_faqs(faqs, request)

        if request.submit_finetune and request.export_format.value == "openai_finetune":
            system_prompt = (
                request.system_prompt
                or "Você é um assistente útil que responde perguntas com precisão e clareza."
            )
            job_id = await ingest_service.submit_finetune_job(faqs, system_prompt)
            result.finetune_job_id = job_id

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao exportar/ingerir FAQs: {e}")


@app.get("/api/geo/stats", tags=["GEO/AEO"])
async def geo_stats():
    """Retorna estatísticas gerais dos FAQs cadastrados."""
    faqs = faq_service.list_faqs()
    total_variations = sum(len(f.variations) for f in faqs)
    statuses = {}
    for f in faqs:
        statuses[f.status] = statuses.get(f.status, 0) + 1
    return {
        "total_faqs": len(faqs),
        "total_variations": total_variations,
        "status_breakdown": statuses,
        "timestamp": datetime.now().isoformat(),
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
