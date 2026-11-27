import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect('sql/geomacro_radar.db')

query_master = """
WITH base_unificada AS (
    SELECT '1. Economia Global' AS modulo, ativo AS nome_ativo, cotacao_atual, retorno_2020_2026_pct AS retorno_ciclo_pct, retorno_12m_pct, volatilidade_anual_pct, drawdown_max_pct, regime_tendencia FROM dim_scorecard_economia
    UNION ALL
    SELECT '2. Indústria & Tech' AS modulo, setor_ativo AS nome_ativo, cotacao_atual, retorno_2020_2026_pct AS retorno_ciclo_pct, retorno_12m_pct, volatilidade_anual_pct, drawdown_max_pct, regime_tendencia FROM dim_scorecard_industria
    UNION ALL
    SELECT '3. Agronegócio' AS modulo, commodity_ativo AS nome_ativo, cotacao_atual, retorno_2020_2026_pct AS retorno_ciclo_pct, retorno_12m_pct, volatilidade_anual_pct, drawdown_max_pct, regime_tendencia FROM dim_scorecard_agro
    UNION ALL
    SELECT '4. Comércio & Consumo' AS modulo, segmento_ativo AS nome_ativo, cotacao_atual, retorno_2021_2026_pct AS retorno_ciclo_pct, retorno_12m_pct, volatilidade_anual_pct, drawdown_max_pct, regime_tendencia FROM dim_scorecard_comercio
)
SELECT 
    RANK() OVER (ORDER BY retorno_12m_pct DESC) AS rank_12m,
    modulo,
    nome_ativo,
    retorno_ciclo_pct,
    retorno_12m_pct,
    volatilidade_anual_pct,
    regime_tendencia
FROM base_unificada
ORDER BY rank_12m;
"""

df_master = pd.read_sql_query(query_master, conn)
df_master.to_sql('visao_executiva_consolidada', conn, if_exists='replace', index=False)
df_master.to_csv('data/radar_consolidado_25_ativos.csv', index=False)

print("=== RANKING CONSOLIDADO DOS 4 SETORES (25 ATIVOS GLOBAIS & BRASIL) ===")
print(df_master.to_string(index=False))

plt.style.use('seaborn-v0_8-whitegrid')
fig, axes = plt.subplots(1, 2, figsize=(18, 8))
fig.suptitle('GeoMacro Radar — Síntese Executiva: Onde o Valor Está Ganhando ou Perdendo Força (4 Setores)', fontsize=15, fontweight='bold', y=0.98)

extremos = pd.concat([df_master.head(6), df_master.tail(6)]).sort_values('retorno_12m_pct', ascending=True)
cores_ext = ['#27ae60' if x > 0 else '#c0392b' for x in extremos['retorno_12m_pct']]
bars1 = axes[0].barh(extremos['nome_ativo'], extremos['retorno_12m_pct'], color=cores_ext)
axes[0].axvline(0, color='black', linewidth=1)
axes[0].set_title('1. Extremos de Rotação de Valor (Top 6 Alta vs. Top 6 Queda — 12m)', fontweight='bold', fontsize=11)
axes[0].set_xlabel('Retorno 12 Meses (%)')
for bar in bars1:
    w = bar.get_width()
    axes[0].text(w + (1.2 if w >= 0 else -7.5), bar.get_y() + bar.get_height()/2, f'{w:.1f}%', va='center', fontweight='bold', fontsize=9)

resumo_setor = df_master.groupby('modulo')[['retorno_12m_pct', 'volatilidade_anual_pct']].mean().reset_index().sort_values('retorno_12m_pct', ascending=True)
cores_set = ['#2980b9' if x >= 0 else '#e67e22' for x in resumo_setor['retorno_12m_pct']]
bars2 = axes[1].barh(resumo_setor['modulo'], resumo_setor['retorno_12m_pct'], color=cores_set, height=0.5)
axes[1].axvline(0, color='black', linewidth=1)
axes[1].set_title('2. Retorno Médio dos Últimos 12 Meses por Setor (%)', fontweight='bold', fontsize=11)
axes[1].set_xlabel('Retorno Médio Setorial (%)')
for bar in bars2:
    w = bar.get_width()
    axes[1].text(w + (0.6 if w >= 0 else -4.5), bar.get_y() + bar.get_height()/2, f'{w:.1f}%', va='center', fontweight='bold', fontsize=10)

plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.savefig('reports/radar_consolidado_4_setores.png', dpi=300)
print("\nPainel Executivo Consolidado salvo com sucesso!")
conn.close()