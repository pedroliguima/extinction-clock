# Extinction Clock

Quando cada país chega a **1 pessoa**, supondo fecundidade constante no nível mais recente disponível, mortalidade constante (2023) e migração zero. É uma brincadeira, não uma previsão.

Site: https://pedroliguima.github.io/extinction-clock/

## Primeiros da fila

| # | País | TFR | Chega a 1 pessoa |
|---|---|---|---|
| 1 | Taiwan | 0.69 | 2552 |
| 2 | Andorra | 1.08 | 2616 |
| 3 | San Marino | 1.14 | 2621 |
| 4 | Singapura | 0.87 | 2645 |
| 5 | Tailândia | 0.87 | 2649 |
| 6 | Malta | 1.11 | 2695 |
| 7 | Ucrânia | 0.97 | 2699 |
| 8 | Coreia do Sul | 0.90 | 2767 |
| 9 | Colômbia | 1.10 | 2819 |
| 10 | Maurício | 1.25 | 2855 |
| 11 | China | 1.00 | 2866 |
| 12 | Lituânia | 1.21 | 2885 |
| 13 | Belarus | 1.20 | 2893 |
| 14 | Santa Lúcia | 1.39 | 2912 |
| 15 | Polônia | 1.14 | 2924 |

## Alguns grandes

| País | TFR | Chega a 1 pessoa |
|---|---|---|
| Brasil | 1.62 | 4175 |
| Estados Unidos | 1.60 | 4309 |
| China | 1.00 | 2866 |
| Japão | 1.14 | 3050 |
| Coreia do Sul | 0.90 | 2767 |
| Tailândia | 0.87 | 2649 |
| Turquia | 1.42 | 3430 |
| Irã | 1.35 | 3279 |

94 dos 196 países independentes nunca somem no modelo, porque a fecundidade congelada está acima da reposição.

## Simulador
Ao clicar num país dá para mudar a fecundidade (TFR), a expectativa de vida ao nascer e a migração líquida (pessoas por ano, com perfil etário típico de migrantes: concentrado em 15–39 anos). O modelo roda no navegador (`scripts/model.js`, o mesmo do `02_model.py`). A expectativa de vida muda a tábua de mortalidade inteira, não só um fator: `scripts/04_mortality.py` estima, para cada sexo e cada passagem de idade, uma curva em função de e0 usando todos os países-anos do WPP (1950-2023 e, para e0 muito altos, as projeções 2024-2100), e soma o desvio do próprio país ao longo da sua trajetória histórica (âncoras 1950, 1970, 1990, 2010 e 2023). Assim, com e0 baixo a mortalidade infantil sobe como nos países que já estiveram lá (no Brasil, a fecundidade de reposição vai de 2,07 com e0 de 80 para 2,7 com e0 de 50 e 4,1 com e0 de 30). Fora do alcance histórico do país vale a curva global. Quando e0 é o atual, usa-se a tábua exata de 2023. O perfil de idade e sexo de quem entra e de quem sai é estimado por país (`scripts/05_migration_profile.py`): resíduo entre a população observada em 2003–2023 (WPP) e a esperada só com nascimentos e mortes, separando a parte positiva (entrada) da negativa (saída). Onde o fluxo bruto é pequeno perto da população, o resíduo é ruído e o perfil é misturado com um perfil padrão (concentrado em 15–39 anos). Isso captura, por exemplo, a imigração masculina de adultos jovens no Catar. Com migração positiva a população pode estabilizar em vez de sumir.

## O mundo desde 1950
O gráfico "quem cresce e quem encolhe" soma o crescimento natural (nascimentos menos mortes, WPP 2024) dos países com saldo positivo e dos com saldo negativo em cada ano, de 1950 a 2100 (a partir de 2024, projeção da ONU, variante média), só com os 196 países independentes de fato (os 193 da ONU mais Palestina, Taiwan e Kosovo). Dados: `scripts/06_natural_change.py`. Imagem estática: `img/crescimento_natural_mundo.png` (gerada por `scripts/07_plot_natural_change.py`).

![Crescimento natural do mundo desde 1950](img/crescimento_natural_mundo.png)

## Método
- Escopo: 196 países independentes (193 da ONU + Palestina, Taiwan e Kosovo). Territórios, dependências e a Santa Sé ficaram de fora.
- Dados: [UN WPP 2024](https://population.un.org/wpp/) (população 1/jul/2025, ASFR 2023, tábua de vida 2023, razão de sexo ao nascer).
- Modelo: matriz de Leslie, 2 sexos, passos de 5 anos, idades 0–4 a 100+. Fecundidade por idade com o perfil de 2023, reescalado para o TFR mais recente (`data/overrides.json`: 24 países com dado nacional de 2023–2026; onde a fonte é secundária ou estimativa, está marcado "a conferir" no campo `source`. Regra: usa-se o dado nacional quando é crível; senão, o da ONU (WPP 2024)).
- "1 pessoa": a população total (determinística, contínua) cruza 1. Depois que a estrutura etária estabiliza, extrapola-se pelo autovalor dominante.
- Ressalvas: sem estocasticidade demográfica (na vida real o fim viria bem antes), sem mudança de fecundidade em séculos, microestados com dados ruins.

## Reproduzir
```
python3 scripts/01_extract.py data_raw data/inputs.json   # precisa dos CSVs do WPP 2024 em data_raw/
python3 scripts/02_model.py data/inputs.json data/overrides.json data/clock.json
python3 scripts/04_mortality.py data_raw data/mortality.json   # precisa das tábuas de vida 1950-2023 e 2024-2100 do WPP
python3 scripts/05_migration_profile.py data_raw data/migprof.json
python3 scripts/06_natural_change.py data_raw data/natchange.json
python3 scripts/03_build_site.py
```
