import re
from typing import List, Dict, Tuple
from models import BrandMention, LLMResponse, RankingAnalysis
from collections import defaultdict


class BrandAnalyzer:
    """Analisa respostas das LLMs para ranquear marcas"""

    def __init__(self):
        self.sentiment_keywords = {
            'positive': ['melhor', 'excelente', 'ótimo', 'superior', 'recomendo', 'líder',
                        'qualidade', 'inovador', 'confiável', 'best', 'excellent', 'great',
                        'top', 'leading', 'recommended', 'quality', 'innovative'],
            'negative': ['pior', 'ruim', 'inferior', 'não recomendo', 'problema', 'worst',
                        'bad', 'poor', 'issue', 'disappointing']
        }

    def extract_brand_mentions(self, text: str, brands: List[str]) -> List[BrandMention]:
        """Extrai menções de marcas do texto e analisa contexto"""
        mentions = []
        text_lower = text.lower()

        for brand in brands:
            brand_lower = brand.lower()

            # Encontra todas as ocorrências da marca
            pattern = r'\b' + re.escape(brand_lower) + r'\b'
            matches = list(re.finditer(pattern, text_lower))

            if matches:
                # Pega a primeira menção para análise de posição
                first_match = matches[0]

                # Calcula posição relativa (quanto menor, melhor)
                position = text_lower[:first_match.start()].count('\n') + 1

                # Extrai contexto ao redor da menção
                start = max(0, first_match.start() - 100)
                end = min(len(text), first_match.end() + 100)
                context = text[start:end]

                # Analisa sentimento baseado em palavras-chave
                sentiment = self._analyze_sentiment(context)

                mentions.append(BrandMention(
                    brand=brand,
                    position=position,
                    context=context,
                    sentiment_score=sentiment
                ))

        # Ordena por posição de aparição no texto
        mentions.sort(key=lambda x: x.position)

        # Atualiza posições para ranking (1 = primeiro mencionado)
        for idx, mention in enumerate(mentions):
            mention.position = idx + 1

        return mentions

    def _analyze_sentiment(self, text: str) -> float:
        """Analisa sentimento do contexto (-1 a 1)"""
        text_lower = text.lower()
        positive_count = sum(1 for word in self.sentiment_keywords['positive'] if word in text_lower)
        negative_count = sum(1 for word in self.sentiment_keywords['negative'] if word in text_lower)

        total = positive_count + negative_count
        if total == 0:
            return 0.0

        return (positive_count - negative_count) / total

    def analyze_rankings(self, llm_responses: List[LLMResponse], all_brands: List[str]) -> List[RankingAnalysis]:
        """Analisa e agrega rankings de todas as LLMs"""
        brand_stats = defaultdict(lambda: {
            'positions': [],
            'mentions': 0,
            'top_positions': 0,
            'sentiments': [],
            'llm_rankings': {}
        })

        # Coleta estatísticas de cada resposta
        for response in llm_responses:
            for mention in response.mentions:
                stats = brand_stats[mention.brand]
                stats['positions'].append(mention.position)
                stats['mentions'] += 1
                stats['sentiments'].append(mention.sentiment_score)
                stats['llm_rankings'][response.provider] = mention.position

                if mention.position == 1:
                    stats['top_positions'] += 1

        # Calcula análises finais
        rankings = []
        for brand in all_brands:
            stats = brand_stats[brand]

            avg_position = sum(stats['positions']) / len(stats['positions']) if stats['positions'] else 999
            avg_sentiment = sum(stats['sentiments']) / len(stats['sentiments']) if stats['sentiments'] else 0.0

            rankings.append(RankingAnalysis(
                brand=brand,
                average_position=round(avg_position, 2),
                mention_count=stats['mentions'],
                top_position_count=stats['top_positions'],
                sentiment_average=round(avg_sentiment, 2),
                llm_rankings=stats['llm_rankings']
            ))

        # Ordena por melhor performance (menor posição média, mais menções no topo)
        rankings.sort(key=lambda x: (x.average_position, -x.top_position_count))

        return rankings

    def determine_winner(self, rankings: List[RankingAnalysis]) -> str:
        """Determina a marca vencedora baseada nos rankings"""
        if not rankings:
            return "Nenhuma marca analisada"

        # A marca com menor posição média e mais aparições no topo
        return rankings[0].brand

    def generate_summary(self, rankings: List[RankingAnalysis], llm_responses: List[LLMResponse]) -> Dict:
        """Gera resumo da análise"""
        return {
            'total_llms_analyzed': len(llm_responses),
            'total_brands': len(rankings),
            'winner': self.determine_winner(rankings),
            'most_mentioned': max(rankings, key=lambda x: x.mention_count).brand if rankings else None,
            'best_sentiment': max(rankings, key=lambda x: x.sentiment_average).brand if rankings else None,
            'avg_response_time': round(sum(r.response_time for r in llm_responses) / len(llm_responses), 2) if llm_responses else 0
        }
