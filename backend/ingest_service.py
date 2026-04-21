"""
ingest_service.py
Exporta FAQs como datasets de fine-tuning (OpenAI JSONL, JSONL genérico, CSV)
e opcionalmente submete um job de fine-tuning à API da OpenAI.
"""
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime

import openai
from dotenv import load_dotenv

from models import FAQEntry, IngestRequest, IngestResult, ExportFormat

load_dotenv()


class IngestService:
    def __init__(self):
        openai_key = os.getenv("OPENAI_API_KEY")
        self.openai_client = openai.OpenAI(api_key=openai_key) if openai_key else None

    # ──────────────────────────────────────────
    # Public methods
    # ──────────────────────────────────────────

    def export_faqs(
        self,
        faqs: List[FAQEntry],
        request: IngestRequest,
    ) -> IngestResult:
        system_prompt = (
            request.system_prompt
            or "Você é um assistente útil que responde perguntas com precisão e clareza."
        )
        pairs = self._collect_pairs(faqs, request.include_variations)

        if request.export_format == ExportFormat.OPENAI_FINETUNE:
            data = self._to_openai_finetune(pairs, system_prompt)
        elif request.export_format == ExportFormat.JSONL:
            data = self._to_jsonl(pairs)
        else:  # CSV
            data = self._to_csv(pairs)

        return IngestResult(
            faq_ids=[f.id for f in faqs],
            total_pairs=len(pairs),
            export_format=request.export_format.value,
            data=data,
            timestamp=datetime.now().isoformat(),
        )

    async def submit_finetune_job(
        self,
        faqs: List[FAQEntry],
        system_prompt: str,
        model: str = "gpt-3.5-turbo",
    ) -> str:
        """
        Envia um job de fine-tuning para a OpenAI.
        Retorna o job_id.
        """
        pairs = self._collect_pairs(faqs, include_variations=True)
        training_records = self._to_openai_finetune(pairs, system_prompt)

        # Serialise to JSONL bytes
        jsonl_bytes = "\n".join(
            json.dumps(r, ensure_ascii=False) for r in training_records
        ).encode("utf-8")

        # Upload training file
        file_resp = self.openai_client.files.create(
            file=("geo_aeo_training.jsonl", jsonl_bytes, "application/jsonl"),
            purpose="fine-tune",
        )

        # Create fine-tuning job
        job = self.openai_client.fine_tuning.jobs.create(
            training_file=file_resp.id,
            model=model,
        )
        return job.id

    # ──────────────────────────────────────────
    # Private helpers
    # ──────────────────────────────────────────

    @staticmethod
    def _collect_pairs(
        faqs: List[FAQEntry], include_variations: bool
    ) -> List[Dict[str, str]]:
        pairs: List[Dict[str, str]] = []
        for faq in faqs:
            pairs.append({"question": faq.question, "answer": faq.answer})
            if include_variations:
                for var in faq.variations:
                    pairs.append({"question": var.question, "answer": var.answer})
        return pairs

    @staticmethod
    def _to_openai_finetune(
        pairs: List[Dict[str, str]], system_prompt: str
    ) -> List[Dict[str, Any]]:
        return [
            {
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": p["question"]},
                    {"role": "assistant", "content": p["answer"]},
                ]
            }
            for p in pairs
        ]

    @staticmethod
    def _to_jsonl(pairs: List[Dict[str, str]]) -> List[Dict[str, str]]:
        return pairs

    @staticmethod
    def _to_csv(pairs: List[Dict[str, str]]) -> List[List[str]]:
        rows = [["question", "answer"]]
        rows.extend([p["question"], p["answer"]] for p in pairs)
        return rows
