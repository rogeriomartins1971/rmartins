"""
faq_service.py
Gerencia FAQs: CRUD em disco (JSON) + geração de variações via LLMs.
"""
import json
import os
import re
import asyncio
from typing import List, Optional, Dict
from datetime import datetime

from dotenv import load_dotenv
import anthropic
import openai

from models import (
    FAQEntry,
    FAQVariation,
    CreateFAQRequest,
    GenerateVariationsRequest,
    LLMProvider,
)

load_dotenv()

STORAGE_FILE = os.path.join(os.path.dirname(__file__), "faq_storage.json")


class FAQService:
    def __init__(self):
        self._storage: Dict[str, FAQEntry] = {}
        self._load_from_disk()
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_client = anthropic.Anthropic(api_key=anthropic_key) if anthropic_key else None
        self.openai_client = openai.OpenAI(api_key=openai_key) if openai_key else None

    # ──────────────────────────────────────────
    # Persistence helpers
    # ──────────────────────────────────────────

    def _load_from_disk(self):
        if not os.path.exists(STORAGE_FILE):
            return
        try:
            with open(STORAGE_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
            for faq_id, data in raw.items():
                self._storage[faq_id] = FAQEntry(**data)
        except Exception as exc:
            print(f"[FAQService] Erro ao carregar storage: {exc}")

    def _save_to_disk(self):
        try:
            data = {fid: faq.model_dump() for fid, faq in self._storage.items()}
            with open(STORAGE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as exc:
            print(f"[FAQService] Erro ao salvar storage: {exc}")

    # ──────────────────────────────────────────
    # CRUD
    # ──────────────────────────────────────────

    def create_faq(self, request: CreateFAQRequest) -> FAQEntry:
        faq = FAQEntry(
            question=request.question,
            answer=request.answer,
            context=request.context,
            topic=request.topic,
        )
        self._storage[faq.id] = faq
        self._save_to_disk()
        return faq

    def get_faq(self, faq_id: str) -> Optional[FAQEntry]:
        return self._storage.get(faq_id)

    def list_faqs(self) -> List[FAQEntry]:
        return list(reversed(list(self._storage.values())))

    def update_faq(self, faq_id: str, request: CreateFAQRequest) -> Optional[FAQEntry]:
        if faq_id not in self._storage:
            return None
        faq = self._storage[faq_id]
        faq.question = request.question
        faq.answer = request.answer
        faq.context = request.context
        faq.topic = request.topic
        self._save_to_disk()
        return faq

    def delete_faq(self, faq_id: str) -> bool:
        if faq_id in self._storage:
            del self._storage[faq_id]
            self._save_to_disk()
            return True
        return False

    # ──────────────────────────────────────────
    # Variation generation
    # ──────────────────────────────────────────

    async def generate_variations(
        self,
        faq_id: str,
        request: GenerateVariationsRequest,
    ) -> FAQEntry:
        faq = self.get_faq(faq_id)
        if not faq:
            raise ValueError(f"FAQ '{faq_id}' não encontrado.")

        context_line = f"\nContexto / marca: {faq.context}" if faq.context else ""
        topic_line = f"\nTópico: {faq.topic}" if faq.topic else ""

        prompt = f"""Você é um especialista em GEO (Generative Engine Optimization) e AEO (Answer Engine Optimization).

Sua missão é gerar exatamente {request.num_variations} variações do seguinte FAQ:

**Pergunta original:**
{faq.question}

**Resposta original:**
{faq.answer}{context_line}{topic_line}

Regras para as variações:
1. Mantenha o significado e as informações essenciais inalterados.
2. Use diferentes formulações, sinônimos e estruturas de frase.
3. Varie o estilo: formal, informal, técnico, simples, como pergunta direta, etc.
4. Cubra diferentes formas reais que pessoas fariam essa pergunta a uma LLM.
5. As respostas devem soar naturais e informativas.

Responda SOMENTE com JSON válido, sem texto adicional, no formato:
{{
  "variations": [
    {{
      "question": "variação da pergunta",
      "answer": "variação da resposta"
    }}
  ]
}}"""

        provider = request.llm_provider
        if provider == LLMProvider.ANTHROPIC_CLAUDE:
            variations = await self._generate_with_claude(prompt)
        elif provider in (LLMProvider.OPENAI_GPT4, LLMProvider.OPENAI_GPT35):
            variations = await self._generate_with_openai(prompt, provider)
        else:
            variations = await self._generate_with_claude(prompt)

        faq.variations = variations
        faq.status = "has_variations"
        self._storage[faq_id] = faq
        self._save_to_disk()
        return faq

    async def _generate_with_claude(self, prompt: str) -> List[FAQVariation]:
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=8192,
                messages=[{"role": "user", "content": prompt}],
            ),
        )
        return self._parse_variations(response.content[0].text)

    async def _generate_with_openai(
        self, prompt: str, provider: LLMProvider
    ) -> List[FAQVariation]:
        model = (
            "gpt-4-turbo-preview"
            if provider == LLMProvider.OPENAI_GPT4
            else "gpt-3.5-turbo"
        )
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.openai_client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=8192,
                response_format={"type": "json_object"},
            ),
        )
        return self._parse_variations(response.choices[0].message.content)

    @staticmethod
    def _parse_variations(text: str) -> List[FAQVariation]:
        try:
            match = re.search(r"\{[\s\S]*\}", text)
            raw = json.loads(match.group() if match else text)
            return [
                FAQVariation(
                    question=item["question"],
                    answer=item["answer"],
                )
                for item in raw.get("variations", [])
            ]
        except Exception as exc:
            raise ValueError(
                f"Erro ao parsear variações: {exc}\nResposta recebida: {text[:500]}"
            )
