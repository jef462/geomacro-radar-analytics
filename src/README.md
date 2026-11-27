# 🌐 GeoMacro Radar — Inteligência Quantitativa & Rotação de Valor Setorial (2020–2026)

Pipeline completo de **Engenharia de Dados, Modelagem SQL e Análise Quantitativa** desenvolvido para mensurar o impacto de choques geopolíticos (conflito no Leste Europeu, disputa tecnológica EUA × China, juros globais e gargalos logísticos) sobre **25 ativos e cadeias produtivas** divididos em 4 pilares econômicos: **Economia Global, Indústria & Tecnologia, Agronegócio e Comércio/Consumo**.

---

## 🎯 Objetivo de Negócio
Substituir análises subjetivas de noticiário por métricas quantitativas reproduzíveis, respondendo a duas perguntas centrais para alocação de capital e gestão de risco corporativo:
1. **Quais setores e ativos estão ganhando valor estrutural e momentum recente?**
2. **Onde está ocorrendo destruição de valor, compressão de margem ou aumento de risco extremo (Drawdown)?**

---

## 🏗️ Arquitetura e Stack Tecnológica
* **Extração & ETL (`Python 3.15`, `yfinance`, `Pandas`, `NumPy`):** Coleta automatizada de séries históricas diárias (2020–2026), tratamento de feriados internacionais via *Forward Fill* (`ffill`) e normalização em Base 100.
* **Data Warehouse & Analytics (`SQLite`, `SQL`):** Persistência relacional (`sql/geomacro_radar.db`) com tabelas de fatos diários, séries normalizadas e consolidação multi-setorial via `UNION ALL` e *Window Functions* (`RANK() OVER()`).
* **Modelagem Quantitativa:**
  * Retorno Acumulado no Ciclo (2020–2026) e Momentum de 12 Meses (252 pregões);
  * Volatilidade Anualizada ($\sigma \times \sqrt{252}$) e Drawdown Máximo Histórico;
  * Classificador automático de regime de tendência via cruzamento de Médias Móveis (**MM50 × MM200**).
* **Visualização Executiva (`Matplotlib`, `Seaborn`):** 5 painéis analíticos salvos em `reports/`.

---

## 📊 Principais Descobertas por Módulo

### 1. Economia Global & Proteção Geopolítica (`reports/modulo1_economia_global.png`)
* **Ouro (`GC=F`) e Petróleo Brent (`BZ=F`):** Lideram a proteção contra tensões geopolíticas e choques de oferta, com o Brent registrando **+47,4%** nos últimos 12 meses.
* **Juros dos EUA 10 Anos (`^TNX`) e Dólar (`BRL=X`):** Mantêm pressão estrutural sobre mercados emergentes, mantendo o câmbio local em tendência de alta.

### 2. Indústria & Guerra Tecnológica (`reports/modulo2_industria_tech.png`)
* **Semicondutores (`SMH`):** Maior vencedor estrutural do ciclo (**+506,1%** desde 2020 e **+21,9%** em 12 meses), impulsionado pela corrida de IA e chips, embora entrando em zona de transição no curto prazo.
* **Lítio (`LIT`) e Urânio (`URA`):** Forte realização após picos anteriores (**-15,3%** e **-35,2%** em 12 meses).

### 3. Agronegócio & Fertilizantes (`reports/modulo3_agronegocio.png`)
* **Fertilizantes (`MOS`):** Após o choque de oferta no início do conflito na Ucrânia, recuam **-12,7%** em 12 meses (drawdown máximo de **-75,1%**), aliviando custos de insumos no campo.
* **Café Arábica (`KC=F`):** Acumula **+116,9%** no ciclo completo, passando por ajuste técnico recente (**-33,5%** em 12 meses).

### 4. Comércio, Varejo & Logística Marítima (`reports/modulo4_comercio_consumo.png`)
* **Frete Marítimo Global (`ZIM`):** Dispara **+828,6%** desde 2021 e **+60,7%** nos últimos 12 meses devido a desvios de rotas comerciais.
* **Consumo Básico (`XLP`) vs. Varejo Brasil (`LREN3.SA` / `MGLU3.SA`):** Enquanto bens essenciais seguem em alta forte (**+20,3%** em 12m, drawdown de apenas **-16,3%**), o varejo discricionário brasileiro reflete o peso prolongado dos juros altos.

---

## 📈 Painel Consolidado dos 4 Setores
![Radar Consolidado](reports/radar_consolidado_4_setores.png)

---

## 📁 Estrutura do Repositório
```text
geomacro-radar-analytics/
├── data/               # Séries históricas tratadas, Base 100 e scorecards CSV
├── reports/            # Painéis visuais executivos (PNG 300 DPI)
├── sql/                # Banco relacional SQLite (geomacro_radar.db)
├── src/                # Scripts modulares de extração, modelagem e visualização
└── README.md           # Documentação executiva do projeto