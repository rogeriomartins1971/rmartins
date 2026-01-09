"""
Exemplo de teste da API Brand Ranking SaaS

Execute: python test_example.py
"""

import requests
import json
from datetime import datetime


def test_health():
    """Testa o endpoint de health check"""
    print("\n🏥 Testando Health Check...")
    response = requests.get("http://localhost:8000/health")

    if response.status_code == 200:
        print("✅ Backend está saudável!")
        print(f"   Response: {response.json()}")
    else:
        print("❌ Backend não está respondendo corretamente")

    return response.status_code == 200


def test_providers():
    """Lista os providers disponíveis"""
    print("\n📡 Listando Providers disponíveis...")
    response = requests.get("http://localhost:8000/api/providers")

    if response.status_code == 200:
        data = response.json()
        print("✅ Providers disponíveis:")
        for provider in data['providers']:
            print(f"   - {provider['name']} ({provider['id']})")
    else:
        print("❌ Erro ao listar providers")

    return response.status_code == 200


def test_analysis_example():
    """Executa uma análise de exemplo"""
    print("\n🔍 Executando análise de exemplo...")
    print("   Marca: Tesla")
    print("   Concorrentes: BMW, Mercedes, Nissan")
    print("   Query: Quais são as melhores marcas de carros elétricos?")
    print("\n⏳ Aguarde... (isso pode levar alguns segundos)")

    payload = {
        "brand": "Tesla",
        "competitors": ["BMW", "Mercedes", "Nissan"],
        "query": "Quais são as melhores marcas de carros elétricos em 2024? Liste as principais marcas e explique por que são boas.",
        "llm_providers": ["google_gemini"]  # Usando apenas Gemini para teste rápido
    }

    try:
        response = requests.post(
            "http://localhost:8000/api/analyze",
            json=payload,
            timeout=60
        )

        if response.status_code == 200:
            results = response.json()

            print("\n✅ Análise concluída!")
            print(f"\n🏆 Vencedor: {results['winner']}")
            print(f"📊 Total de LLMs analisadas: {results['summary']['total_llms_analyzed']}")
            print(f"🏢 Total de marcas: {results['summary']['total_brands']}")

            print("\n📈 Ranking:")
            for idx, ranking in enumerate(results['rankings'], 1):
                print(f"   {idx}. {ranking['brand']}")
                print(f"      Posição Média: {ranking['average_position']}")
                print(f"      Menções: {ranking['mention_count']}")
                print(f"      Sentimento: {ranking['sentiment_average']}")

            print("\n💬 Resumo das respostas:")
            for llm_response in results['llm_responses']:
                print(f"\n   {llm_response['provider']}:")
                print(f"   Tempo: {llm_response['response_time']:.2f}s")
                print(f"   Menções encontradas: {len(llm_response['mentions'])}")

                # Mostrar primeiras 200 caracteres da resposta
                preview = llm_response['response_text'][:200]
                print(f"   Preview: {preview}...")

            # Salvar resultado completo
            filename = f"test_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"\n💾 Resultado completo salvo em: {filename}")

            return True

        else:
            print(f"❌ Erro na análise: {response.status_code}")
            print(f"   Detalhes: {response.text}")
            return False

    except requests.exceptions.Timeout:
        print("❌ Timeout: A requisição demorou muito. Verifique se as API keys estão configuradas.")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado: {str(e)}")
        return False


def main():
    print("🏆 Brand Ranking SaaS - Teste de Exemplo")
    print("=" * 50)

    # Teste 1: Health Check
    if not test_health():
        print("\n❌ Backend não está rodando. Execute: python main.py")
        return

    # Teste 2: Listar Providers
    test_providers()

    # Teste 3: Análise de exemplo
    input("\n⏸️  Pressione ENTER para executar uma análise de exemplo...")
    test_analysis_example()

    print("\n" + "=" * 50)
    print("✅ Testes concluídos!")
    print("\n💡 Dica: Acesse http://localhost:3000 para usar a interface web")


if __name__ == "__main__":
    main()
