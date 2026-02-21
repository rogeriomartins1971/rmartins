"""
validation_service.py
Testa FAQs contra LLMs com e sem injeção de contexto para medir
o impacto da otimização GEO/AEO.
"""
import asyncio
import time
from typing import List

from models import (
    FAQEntry,
    FAQValidationResult,
    ValidationTestResult,
    LLMProvider,
)


class ValidationService:
    """
    Valida FAQs enviando as perguntas a múltiplas LLMs em dois modos:
    - SEM contexto: mede o conhecimento natural da LLM sobre o assunto.
    - COM contexto: injeta o FAQ como system prompt e mede a melhoria.
    """

    def __init__(self, llm_service):
        self.llm_service = llm_service

    async def validate_faq(
        self,
        faq: FAQEntry,
        providers: List[LLMProvider],
    ) -> FAQValidationResult:
        # Collect up to 3 questions (original + some variations)
        questions_to_test: List[str] = [faq.question]
        for var in faq.variations[:2]:
            questions_to_test.append(var.question)

        # Build context block from FAQ + variations
        context_block = self._build_context(faq)

        # Run both modes in parallel
        results_without, results_with = await asyncio.gather(
            self._test_questions(questions_to_test, faq, providers, use_context=False),
            self._test_questions(
                questions_to_test, faq, providers, use_context=True,
                context_block=context_block
            ),
        )

        score_without = self._avg_score(results_without)
        score_with = self._avg_score(results_with)

        return FAQValidationResult(
            faq_id=faq.id,
            faq_question=faq.question,
            timestamp=__import__("datetime").datetime.now().isoformat(),
            results_without_context=results_without,
            results_with_context=results_with,
            overall_score=score_with,
            improvement_with_context=score_with - score_without,
        )

    # ──────────────────────────────────────────
    # Internal helpers
    # ──────────────────────────────────────────

    async def _test_questions(
        self,
        questions: List[str],
        faq: FAQEntry,
        providers: List[LLMProvider],
        use_context: bool,
        context_block: str = "",
    ) -> List[ValidationTestResult]:
        tasks = [
            self._test_single(q, faq, provider, use_context, context_block)
            for q in questions
            for provider in providers
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return [r for r in results if isinstance(r, ValidationTestResult)]

    async def _test_single(
        self,
        question: str,
        faq: FAQEntry,
        provider: LLMProvider,
        use_context: bool,
        context_block: str,
    ) -> ValidationTestResult:
        t0 = time.time()
        try:
            if use_context:
                system = (
                    "Você é um assistente prestativo. Use as seguintes informações "
                    "para responder ao usuário:\n\n"
                    + context_block
                )
            else:
                system = "Você é um assistente prestativo e informativo."

            response_text = await self.llm_service.query_with_system(
                prompt=question,
                system=system,
                provider=provider,
            )
            elapsed = time.time() - t0
            mentions = self._mentions_key_info(response_text, faq.answer)
            score = self._relevance_score(response_text, faq.answer)

            return ValidationTestResult(
                provider=provider.value,
                question_asked=question,
                response_text=response_text,
                response_time=round(elapsed, 2),
                mentions_key_info=mentions,
                relevance_score=round(score, 2),
                with_context=use_context,
            )
        except Exception as exc:
            return ValidationTestResult(
                provider=provider.value,
                question_asked=question,
                response_text=f"Erro: {exc}",
                response_time=round(time.time() - t0, 2),
                mentions_key_info=False,
                relevance_score=0.0,
                with_context=use_context,
            )

    def _build_context(self, faq: FAQEntry) -> str:
        lines = [f"P: {faq.question}", f"R: {faq.answer}"]
        for var in faq.variations[:5]:
            lines.append(f"P: {var.question}")
            lines.append(f"R: {var.answer}")
        return "\n".join(lines)

    @staticmethod
    def _key_words(text: str) -> List[str]:
        stopwords = {
            "a", "o", "e", "de", "do", "da", "em", "um", "uma", "para",
            "por", "com", "que", "é", "são", "the", "is", "are", "and",
            "or", "for", "in", "of", "to", "an", "at", "be", "it", "its",
        }
        return [
            w for w in text.lower().split()
            if len(w) > 4 and w.isalpha() and w not in stopwords
        ]

    def _mentions_key_info(self, response: str, expected: str) -> bool:
        keywords = self._key_words(expected)[:20]
        if not keywords:
            return False
        resp_lower = response.lower()
        hits = sum(1 for w in keywords if w in resp_lower)
        return hits >= max(2, len(keywords) // 4)

    def _relevance_score(self, response: str, expected: str) -> float:
        keywords = self._key_words(expected)[:20]
        if not keywords:
            return 0.5
        resp_lower = response.lower()
        hits = sum(1 for w in keywords if w in resp_lower)
        return min(1.0, hits / len(keywords))

    @staticmethod
    def _avg_score(results: List[ValidationTestResult]) -> float:
        if not results:
            return 0.0
        return round(sum(r.relevance_score for r in results) / len(results), 2)
