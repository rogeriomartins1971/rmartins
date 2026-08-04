# Separação: trilha sonora × efeitos dos tijolos de LEGO

Arquivo de entrada: `stefanini_bricks_HERO_trilhasonora.wav`
(48 kHz, estéreo, 16 bit, 66,9 s)

## O problema

O material é uma mixagem densa: uma base musical harmônica concentrada abaixo de
~5 kHz somada a centenas de transientes de banda larga (os cliques dos tijolos se
encaixando) que sobem até 20 kHz. Medições no arquivo:

| Banda | Energia nos quadros de clique ÷ demais quadros |
|---|---|
| 0–120 Hz | 0,95× (os cliques não têm grave) |
| 1–3 kHz | 2,3× |
| **8–16 kHz** | **8,9×** |

Ou seja: os cliques praticamente não existem abaixo de 120 Hz e dominam a região
de 8–16 kHz — foi disso que as máscaras se aproveitam.

## Abordagens testadas

### 1. Modelos de denoise (UVR / Mel-Band Roformer, aufr33)
Descartado. O stem de "ruído" saiu em −77 dBFS (silêncio): esses modelos foram
treinados para chiado, hum e crackle, não para foley.

### 2. BandIt Plus — usado no resultado final
Rede *band-split RNN* treinada no dataset **Divide and Remaster** para separação
de áudio cinematográfico em **fala / música / efeitos** — exatamente a tarefa aqui.
SDR no teste do DnR: música 9,18 / efeitos 9,69.

- checkpoint: `model_bandit_plus_dnr_sdr_11.47.chpt` (149 MB)
- config: `config_dnr_bandit_bsrnn_multi_mus64.yaml`
- inferência por blocos de 6 s com 4× de sobreposição e janela triangular

### 3. DSP próprio (REPET-SIM adaptado) — descartado como resultado final
A música é um fundo repetitivo; os cliques são eventos irregulares. Para cada
quadro busca-se as 24 molduras mais parecidas (casadas só pela banda musical,
120 Hz–5 kHz) e toma-se um **quantil baixo** — não a mediana, porque os cliques
são densos demais para a hipótese de esparsidade do REPET clássico. O que
sobra acima desse piso é candidato a efeito, com proteção harmônica e de graves.

Remove bastante clique (88%), mas ao custo de metade dos agudos da música —
a trilha fica abafada. Por isso não entrou no resultado final.

### 4. Limpeza residual sobre o BandIt — usada no resultado final
O BandIt preserva o timbre da música quase perfeitamente, mas deixa passar
parte dos cliques. Em vez de unir as duas máscaras (o que traz junto o excesso
do DSP), procura-se o transiente de banda larga que **sobrou no stem de música
do próprio BandIt** e ataca-se só aquele instante:

```
M = Mb + (1 - Mb) · Mresidual · 0,8
```

## Resultados medidos

Contraste de clique = energia acima de 9 kHz nos quadros de ataque ÷ nos demais,
medido no stem de música. No original é **9,25×**; quanto mais perto de 1×,
menos clique sobrou na trilha. Brilho = agudos preservados nos quadros a mais
de 213 ms de qualquer clique (100% = timbre intacto).

| Método | Redução de clique | Brilho da trilha |
|---|---|---|
| DSP REPET sozinho | 88% | 51% |
| BandIt puro | 72% | **99%** |
| BandIt + união com REPET (w=0,5) | 85% | 69% |
| **BandIt + limpeza residual (w=0,8)** | **88%** | **75%** |
| BandIt + limpeza residual (w=1,0) | 91% | 70% |

A limpeza residual domina a união em todos os pontos de operação: mesma remoção
de clique que o DSP sozinho (88%), com metade da perda de agudos.

## Refinamento final: transferência de máscara

O BandIt roda a 44,1 kHz. Em vez de entregar a saída dele diretamente, a decisão
dele é convertida em máscara tempo-frequência e reaplicada ao STFT do **original
a 48 kHz**. Isso:

- elimina a perda da reamostragem 48 → 44,1 → 48 kHz;
- preserva a banda acima de 22 kHz, que o modelo não enxerga;
- garante que **trilha + efeitos somam exatamente o original** (erro < −160 dB),
  o que permite remixar os dois stems sem alterar o material.

## Como reproduzir

```bash
pip install numpy scipy soundfile torch torchaudio ml_collections omegaconf \
            einops spafe pyloudnorm pytorch-lightning torchmetrics \
            pedalboard torch_audiomentations

git clone --depth 1 https://github.com/ZFTurbo/Music-Source-Separation-Training.git msst
curl -L -O https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.3/config_dnr_bandit_bsrnn_multi_mus64.yaml
curl -L -O https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.3/model_bandit_plus_dnr_sdr_11.47.chpt

python3 run_bandit.py entrada.wav --outdir bandit_out      # fala/música/efeitos
python3 combine.py entrada.wav --stems_dir bandit_out --outdir ensR \
        --mode residual --weights 0.8
python3 compare.py "final" ensR/trilha_musica_w0.8.wav ensR/efeitos_lego_w0.8.wav
```

A inferência leva ~20 min em 4 núcleos de CPU (53 blocos de 6 s).

## Arquivos

| Arquivo | Descrição |
|---|---|
| `run_bandit.py` | inferência do BandIt Plus (stubs para as dependências só de treino) |
| `combine.py` | máscara final: BandIt + limpeza residual de transientes |
| `refine_masks.py` | transferência de máscara pura do BandIt para 48 kHz |
| `separate2.py` | separação DSP alternativa (REPET-SIM adaptado) |
| `evaluate.py` | espectrogramas comparativos + métricas por banda |
| `compare.py` | métricas de diagnóstico (contraste de clique, brilho, tonalidade) |

Os WAVs gerados e o checkpoint de 149 MB ficam fora do versionamento
(veja `.gitignore`).
