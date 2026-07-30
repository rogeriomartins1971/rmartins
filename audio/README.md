# Consolidação de locução — Grupo Stefanini

Monta uma locução institucional única a partir de vários takes de voz,
removendo a frase de calibração e escolhendo trechos com entonações variadas.

Resultado: [`saida/stefanini_locucao_final.mp3`](saida/stefanini_locucao_final.mp3)
— 59,98 s, mono 44,1 kHz, MP3 192 kbps, -16,6 LUFS / -1,74 dBTP.

## O problema

Os 33 takes de origem (ElevenLabs, voz "Juliano Magalhães — Clear and Deep")
vivem na branch `claude/consolidate-audio-files-7359o1`, em `assets/audio/`.
Todos, menos um, começam com a frase de calibração *"sou brasileiro, torço pelo
Flamengo e moro em São Paulo"*, que precisa sair.

Este ambiente não tem transcrição disponível — os hosts de modelos ASR estão
bloqueados pela política de rede. Então a identificação de qual trecho contém
qual frase é feita **por conteúdo acústico**, sem texto.

## Como o conteúdo é identificado sem transcrever

1. `analyze.py` segmenta cada arquivo por detecção de silêncio e mede pitch e
   intensidade de cada segmento.
2. `cluster.py` extrai MFCC + deltas de cada segmento e compara todos contra
   todos com DTW (que absorve as diferenças de andamento entre takes). A matriz
   de distâncias vai para clusterização hierárquica.

   A mesma frase, lida pela mesma voz sintética, cai sempre no mesmo cluster.
   Distâncias entre frases diferentes ficam em ~4,0-4,2; entre repetições da
   mesma frase, abaixo de 3,0 — daí o threshold padrão.
3. `spans.py` traduz clusters em frases do roteiro. A ordem canônica vem do
   arquivo `12_52_23`, que é uma leitura completa e em ordem do roteiro inteiro.
4. `render.py` corta, casa níveis e monta.

## Roteiro

| Frase | Texto | Takes disponíveis |
| --- | --- | --- |
| S1 | Somos uma Consultoria Tech Global guiada por 3 pilares que vão além de promessas vazias. | **1** |
| S2 | Fazemos AI-First entregar o que promete. | 14 |
| S3 | Como o modelo de machine learning que construímos para antecipar incidentes para uma das 10 maiores petroleiras do mundo. | 14 |
| S4 | Fazemos a cocriação funcionar de verdade. | 8 |
| S5 | Foi assim na parceria com a maior montadora de veículos do mundo, em que cocriamos uma solução de análise preditiva para decisões de negócio mais rápidas e seguras. | 9 |
| S6 | Fazemos as promessas de one-stop-shop acontecerem. | 8 |
| S7 | Para uma empresa americana que processa mais da metade das transações eletrônicas de pagamento do mundo, unificamos digital workplace, cibersegurança e gestão de serviços AI. | 8 |
| S8 | Com nossas 7 unidades de negócio, implementamos soluções que entregam resultados reais para mais de 2.000 clientes. | 7 |
| S9 | Grupo Stefanini. Let's Make It Happen. | 7 |

**S1 só existe isolada no arquivo `12_52_23`.** Os 31 takes curtos começam todos
em S2, e em `21_30_41` a S1 está fundida com a S2 sem pausa que permita separar.
Trocar a abertura exige gravar um take novo.

O inventário completo, com tempos e métricas de cada take, está em
[`saida/takes_por_frase.json`](saida/takes_por_frase.json).

## Seleção usada

Escolhida para variar entonação entre frases vizinhas, especialmente entre as
três afirmações paralelas "Fazemos…" (S2, S4, S6), que soariam repetitivas se
viessem do mesmo take.

| Frase | Take | F0 | Variação |
| --- | --- | --- | --- |
| S1 | `12_52_23` | 123,6 Hz | 13,6 st |
| S2 | `13_34_47` | 133,0 Hz | 11,8 st |
| S3 | `13_36_15__s0_v3` | 112,9 Hz | 15,5 st |
| S4 | `13_38_12__s0_v3-2` | 125,7 Hz | 15,0 st |
| S5 | `13_38_12__s0_v3-3` | 118,4 Hz | 11,3 st |
| S6 | `13_41_22__s0_v3-2` | 132,0 Hz | 14,2 st |
| S7 | `12_52_23` | 114,0 Hz | 12,3 st |
| S8 | `13_43_45` | 132,2 Hz | 13,4 st |
| S9 | `13_43_45` | 104,4 Hz | 13,5 st |

Para trocar um trecho, edite `SELECTION` em `render.py` e rode de novo.

## Tratamento

- Cortes sempre a partir do MP3 original; a cópia mono 16 kHz serve só para
  análise.
- 80 ms de respiro antes e 120 ms depois de cada frase, para não comer o ataque
  da primeira sílaba nem a cauda da última.
- Fades de 15 ms nas emendas, contra cliques.
- Cada trecho é casado em nível pelo RMS da parte falada (ganhos aplicados
  ficaram entre -1,5 e +0,4 dB) antes da normalização final.
- Pausas por função retórica: 0,34 s entre uma afirmação e sua prova, 0,55 s
  entre pilares, 0,60 s antes da assinatura. Com o respiro, as pausas efetivas
  ficam entre 0,53 s e 0,80 s.
- Normalização EBU R128 em duas passagens para -16 LUFS / -1,5 dBTP.

## Limitação conhecida

O julgamento final de qual leitura soa melhor é de ouvido, e a seleção acima foi
feita por métricas acústicas — variação de pitch, dinâmica e andamento — não por
escuta. As métricas evitam repetição e monotonia, mas não substituem ouvir.

O LRA do resultado é 1,5: faixa de loudness estreita, herdada do TTS. Se for
preciso mais contraste dramático entre as seções, isso vem de gravar takes com
direções diferentes, não de edição.

## Uso

```bash
apt-get update && apt-get install -y ffmpeg
pip3 install praat-parselmouth numpy matplotlib soundfile librosa scipy

python3 analyze.py <pasta_dos_takes> out   # inventário, segmentação, gráficos
python3 cluster.py out 3.0                 # agrupa segmentos por conteúdo
python3 spans.py                           # candidatos por frase
python3 render.py                          # monta o arquivo final
```
