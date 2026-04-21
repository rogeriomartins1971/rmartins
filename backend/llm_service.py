import os
import time
import asyncio
from typing import List
from dotenv import load_dotenv
import openai
import anthropic
import google.generativeai as genai
import cohere
from models import LLMProvider, LLMResponse, BrandMention

load_dotenv()


class LLMService:
    def __init__(self):
        openai_key = os.getenv("OPENAI_API_KEY")
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        google_key = os.getenv("GOOGLE_API_KEY")
        cohere_key = os.getenv("COHERE_API_KEY")

        self.openai_client = openai.OpenAI(api_key=openai_key) if openai_key else None
        self.anthropic_client = anthropic.Anthropic(api_key=anthropic_key) if anthropic_key else None
        if google_key:
            genai.configure(api_key=google_key)
        self.cohere_client = cohere.Client(cohere_key) if cohere_key else None

    # ──────────────────────────────────────────
    # Generic helper used by ValidationService
    # ──────────────────────────────────────────

    async def query_with_system(
        self,
        prompt: str,
        system: str,
        provider: LLMProvider,
    ) -> str:
        """
        Send a prompt to the given LLM using a custom system message.
        Returns the raw response text.
        """
        loop = asyncio.get_event_loop()

        if provider in (LLMProvider.OPENAI_GPT4, LLMProvider.OPENAI_GPT35):
            model = (
                "gpt-4-turbo-preview"
                if provider == LLMProvider.OPENAI_GPT4
                else "gpt-3.5-turbo"
            )
            resp = await loop.run_in_executor(
                None,
                lambda: self.openai_client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.7,
                    max_tokens=1500,
                ),
            )
            return resp.choices[0].message.content

        elif provider == LLMProvider.ANTHROPIC_CLAUDE:
            resp = await loop.run_in_executor(
                None,
                lambda: self.anthropic_client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=1500,
                    system=system,
                    messages=[{"role": "user", "content": prompt}],
                ),
            )
            return resp.content[0].text

        elif provider == LLMProvider.GOOGLE_GEMINI:
            full_prompt = f"{system}\n\n{prompt}"
            model_obj = genai.GenerativeModel("gemini-pro")
            resp = await loop.run_in_executor(
                None, lambda: model_obj.generate_content(full_prompt)
            )
            return resp.text

        elif provider == LLMProvider.COHERE_COMMAND:
            resp = await loop.run_in_executor(
                None,
                lambda: self.cohere_client.chat(
                    message=prompt,
                    preamble=system,
                    model="command",
                    temperature=0.7,
                ),
            )
            return resp.text

        raise ValueError(f"Provider desconhecido: {provider}")

    # ──────────────────────────────────────────
    # Brand Ranking helpers (existing)
    # ──────────────────────────────────────────

    async def query_openai_gpt4(self, prompt: str) -> LLMResponse:
        start_time = time.time()
        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.openai_client.chat.completions.create(
                    model="gpt-4-turbo-preview",
                    messages=[
                        {
                            "role": "system",
                            "content": "Você é um assistente especializado em análise de mercado e recomendações de produtos/serviços.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.7,
                    max_tokens=1500,
                ),
            )
            return LLMResponse(
                provider="OpenAI GPT-4",
                response_text=response.choices[0].message.content,
                mentions=[],
                total_tokens=response.usage.total_tokens,
                response_time=time.time() - start_time,
            )
        except Exception as e:
            return LLMResponse(
                provider="OpenAI GPT-4",
                response_text=f"Erro: {e}",
                mentions=[],
                response_time=time.time() - start_time,
            )

    async def query_openai_gpt35(self, prompt: str) -> LLMResponse:
        start_time = time.time()
        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {
                            "role": "system",
                            "content": "Você é um assistente especializado em análise de mercado e recomendações de produtos/serviços.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.7,
                    max_tokens=1500,
                ),
            )
            return LLMResponse(
                provider="OpenAI GPT-3.5",
                response_text=response.choices[0].message.content,
                mentions=[],
                total_tokens=response.usage.total_tokens,
                response_time=time.time() - start_time,
            )
        except Exception as e:
            return LLMResponse(
                provider="OpenAI GPT-3.5",
                response_text=f"Erro: {e}",
                mentions=[],
                response_time=time.time() - start_time,
            )

    async def query_anthropic_claude(self, prompt: str) -> LLMResponse:
        start_time = time.time()
        try:
            loop = asyncio.get_event_loop()
            message = await loop.run_in_executor(
                None,
                lambda: self.anthropic_client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=1500,
                    system="Você é um assistente especializado em análise de mercado e recomendações de produtos/serviços.",
                    messages=[{"role": "user", "content": prompt}],
                ),
            )
            return LLMResponse(
                provider="Anthropic Claude",
                response_text=message.content[0].text,
                mentions=[],
                total_tokens=message.usage.input_tokens + message.usage.output_tokens,
                response_time=time.time() - start_time,
            )
        except Exception as e:
            return LLMResponse(
                provider="Anthropic Claude",
                response_text=f"Erro: {e}",
                mentions=[],
                response_time=time.time() - start_time,
            )

    async def query_google_gemini(self, prompt: str) -> LLMResponse:
        start_time = time.time()
        try:
            loop = asyncio.get_event_loop()
            model = genai.GenerativeModel("gemini-pro")
            response = await loop.run_in_executor(
                None, lambda: model.generate_content(prompt)
            )
            return LLMResponse(
                provider="Google Gemini",
                response_text=response.text,
                mentions=[],
                response_time=time.time() - start_time,
            )
        except Exception as e:
            return LLMResponse(
                provider="Google Gemini",
                response_text=f"Erro: {e}",
                mentions=[],
                response_time=time.time() - start_time,
            )

    async def query_cohere(self, prompt: str) -> LLMResponse:
        start_time = time.time()
        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.cohere_client.chat(
                    message=prompt,
                    model="command",
                    temperature=0.7,
                ),
            )
            return LLMResponse(
                provider="Cohere Command",
                response_text=response.text,
                mentions=[],
                response_time=time.time() - start_time,
            )
        except Exception as e:
            return LLMResponse(
                provider="Cohere Command",
                response_text=f"Erro: {e}",
                mentions=[],
                response_time=time.time() - start_time,
            )

    async def query_all_llms(
        self, prompt: str, providers: List[LLMProvider]
    ) -> List[LLMResponse]:
        tasks = []
        for provider in providers:
            if provider == LLMProvider.OPENAI_GPT4:
                tasks.append(self.query_openai_gpt4(prompt))
            elif provider == LLMProvider.OPENAI_GPT35:
                tasks.append(self.query_openai_gpt35(prompt))
            elif provider == LLMProvider.ANTHROPIC_CLAUDE:
                tasks.append(self.query_anthropic_claude(prompt))
            elif provider == LLMProvider.GOOGLE_GEMINI:
                tasks.append(self.query_google_gemini(prompt))
            elif provider == LLMProvider.COHERE_COMMAND:
                tasks.append(self.query_cohere(prompt))
        return list(await asyncio.gather(*tasks))
