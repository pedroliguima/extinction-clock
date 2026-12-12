# Extinction Clock

Quando cada país chega a **1 pessoa**, supondo fecundidade constante no nível mais recente disponível, mortalidade constante (2023) e migração zero. É uma brincadeira, não uma previsão.

Site: https://pedroliguima.github.io/extinction-clock/

## Primeiros da fila

| # | País | TFR | Chega a 1 pessoa |
|---|---|---|---|
| 1 | Holy See | 1.00 | 2301 |
| 2 | Saint Barthélemy | 0.80 | 2374 |
| 3 | China, Macao SAR | 0.67 | 2446 |
| 4 | British Virgin Islands | 1.04 | 2497 |
| 5 | Saint Pierre and Miquelon | 1.20 | 2509 |
| 6 | China, Hong Kong SAR | 0.72 | 2549 |
| 7 | China, Taiwan Province of China | 0.69 | 2552 |
| 8 | Puerto Rico | 0.94 | 2592 |
| 9 | Curaçao | 1.08 | 2612 |
| 10 | Andorra | 1.08 | 2616 |
| 11 | San Marino | 1.14 | 2620 |
| 12 | Republic of Korea | 0.80 | 2681 |
| 13 | Malta | 1.11 | 2695 |
| 14 | Ukraine | 0.97 | 2699 |
| 15 | Singapore | 0.95 | 2708 |

## Alguns grandes

| País | TFR | Chega a 1 pessoa |
|---|---|---|
| Brazil | 1.62 | 4176 |
| United States of America | 1.63 | 4480 |
| China | 1.00 | 2866 |
| Japan | 1.14 | 3050 |
| Republic of Korea | 0.80 | 2681 |

107 dos 237 países/áreas nunca somem no modelo, porque a fecundidade congelada está acima da reposição.

## Método
- Dados: [UN WPP 2024](https://population.un.org/wpp/) (população 1/jul/2025, ASFR 2023, tábua de vida 2023, razão de sexo ao nascer).
- Modelo: matriz de Leslie, 2 sexos, passos de 5 anos, idades 0–4 a 100+. Fecundidade por idade com o perfil de 2023, reescalado para o TFR mais recente (`data/overrides.json`: 10 países com dado de 2024/2025, vários de fonte secundária, marcados para conferência).
- "1 pessoa": a população total (determinística, contínua) cruza 1. Depois que a estrutura etária estabiliza, extrapola-se pelo autovalor dominante.
- Ressalvas: sem estocasticidade demográfica (na vida real o fim viria bem antes), sem mudança de fecundidade em séculos, microestados com dados ruins.

## Reproduzir
```
python3 scripts/01_extract.py data_raw data/inputs.json   # precisa dos CSVs do WPP 2024 em data_raw/
python3 scripts/02_model.py data/inputs.json data/overrides.json data/clock.json
python3 scripts/03_build_site.py
```
