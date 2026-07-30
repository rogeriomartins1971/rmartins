# Consolidação de locução — Stefanini

Ferramenta de apoio para montar uma locução única a partir de vários takes de
voz, cortando a frase de teste e escolhendo os trechos com entonação mais
variada.

## Requisitos

```bash
apt-get update && apt-get install -y ffmpeg
pip3 install praat-parselmouth numpy matplotlib soundfile
```

## Uso

```bash
python3 audio/analyze.py <pasta_com_audios> <pasta_de_saida>
```

Para cada arquivo de entrada gera:

- `report.json` — inventário técnico (duração, sample rate, canais, LUFS, true
  peak) e a lista de segmentos de fala detectados por silêncio, com estatísticas
  acústicas de cada um;
- `png/<arquivo>.png` — forma de onda com os segmentos numerados e sombreados e
  o contorno de pitch (F0) sobreposto;
- `wav/<arquivo>.wav` — cópia mono 16 kHz usada só para análise. Os cortes
  finais saem sempre do arquivo original, para não perder qualidade.

## Como ler as métricas

A métrica que importa para escolher take é `f0_range_st`, a variação de pitch em
semitons dentro do segmento (percentil 5 ao 95):

| Faixa | Leitura |
| --- | --- |
| até ~4 st | entonação plana, tom corporativo/institucional |
| ~5 a 9 st | leitura animada, boa para trechos de exemplo e prova |
| acima de ~10 st | bastante teatral, use com parcimônia |

`int_dynamic_db` complementa: mede a dinâmica de intensidade dentro do segmento,
útil para separar um take "empurrado" de um take mais contido.

Alternar segmentos de faixas diferentes é o que evita que a locução final soe
monótona.

## Parâmetros de segmentação

`NOISE_DB` (-35 dB) e `MIN_SIL` (0,35 s) controlam o corte por silêncio. Em
gravações com sala mais ruidosa, subir `NOISE_DB` para -30 costuma resolver;
se frases estiverem sendo grudadas, baixar `MIN_SIL` para ~0,25.
