import os
import time
import asyncio
from typing import List, Dict
from dotenv import load_dotenv
import openai
import anthropic
import google.generativeai as genai
import cohere
from models import LLMProvider, LLMResponse, BrandMention

load_dotenv()


class LLMService:
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.anthropic_client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        self.cohere_client = cohere.Client(os.getenv("COHERE_API_KEY"))

    async def query_openai_gpt4(self, prompt: str) -> LLMResponse:
        """Consulta OpenAI GPT-4"""
        start_time = time.time()
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "Você é um assistente especializado em análise de mercado e recomendações de produtos/serviços."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )

            response_text = response.choices[0].message.content
            response_time = time.time() - start_time

            return LLMResponse(
                provider="OpenAI GPT-4",
                response_text=response_text,
                mentions=[],
                total_tokens=response.usage.total_tokens,
                response_time=response_time
            )
        except Exception as e:
            print(f"Erro ao consultar OpenAI GPT-4: {str(e)}")
            return LLMResponse(
                provider="OpenAI GPT-4",
                response_text=f"Erro: {str(e)}",
                mentions=[],
                response_time=time.time() - start_time
            )

    async def query_openai_gpt35(self, prompt: str) -> LLMResponse:
        """Consulta OpenAI GPT-3.5"""
        start_time = time.time()
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Você é um assistente especializado em análise de mercado e recomendações de produtos/serviços."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )

            response_text = response.choices[0].message.content
            response_time = time.time() - start_time

            return LLMResponse(
                provider="OpenAI GPT-3.5",
                response_text=response_text,
                mentions=[],
                total_tokens=response.usage.total_tokens,
                response_time=response_time
            )
        except Exception as e:
            print(f"Erro ao consultar OpenAI GPT-3.5: {str(e)}")
            return LLMResponse(
                provider="OpenAI GPT-3.5",
                response_text=f"Erro: {str(e)}",
                mentions=[],
                response_time=time.time() - start_time
            )

    async def query_anthropic_claude(self, prompt: str) -> LLMResponse:
        """Consulta Anthropic Claude"""
        start_time = time.time()
        try:
            message = self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1500,
                temperature=0.7,
                system="Você é um assistente especializado em análise de mercado e recomendações de produtos/serviços.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = message.content[0].text
            response_time = time.time() - start_time

            return LLMResponse(
                provider="Anthropic Claude",
                response_text=response_text,
                mentions=[],
                total_tokens=message.usage.input_tokens + message.usage.output_tokens,
                response_time=response_time
            )
        except Exception as e:
            print(f"Erro ao consultar Anthropic Claude: {str(e)}")
            return LLMResponse(
                provider="Anthropic Claude",
                response_text=f"Erro: {str(e)}",
                mentions=[],
                response_time=time.time() - start_time
            )

    async def query_google_gemini(self, prompt: str) -> LLMResponse:
        """Consulta Google Gemini"""
        start_time = time.time()
        try:
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(prompt)

            response_text = response.text
            response_time = time.time() - start_time

            return LLMResponse(
                provider="Google Gemini",
                response_text=response_text,
                mentions=[],
                response_time=response_time
            )
        except Exception as e:
            print(f"Erro ao consultar Google Gemini: {str(e)}")
            return LLMResponse(
                provider="Google Gemini",
                response_text=f"Erro: {str(e)}",
                mentions=[],
                response_time=time.time() - start_time
            )

    async def query_cohere(self, prompt: str) -> LLMResponse:
        """Consulta Cohere Command"""
        start_time = time.time()
        try:
            response = self.cohere_client.chat(
                message=prompt,
                model="command",
                temperature=0.7,
            )

            response_text = response.text
            response_time = time.time() - start_time

            return LLMResponse(
                provider="Cohere Command",
                response_text=response_text,
                mentions=[],
                response_time=response_time
            )
        except Exception as e:
            print(f"Erro ao consultar Cohere: {str(e)}")
            return LLMResponse(
                provider="Cohere Command",
                response_text=f"Erro: {str(e)}",
                mentions=[],
                response_time=time.time() - start_time
            )

    async def query_all_llms(self, prompt: str, providers: List[LLMProvider]) -> List[LLMResponse]:
        """Consulta múltiplas LLMs em paralelo"""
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

        responses = await asyncio.gather(*tasks)
        return responses
