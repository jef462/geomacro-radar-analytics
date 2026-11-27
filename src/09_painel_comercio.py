import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect('sql/geomacro_radar.db')

df_base100 = pd.read_sql_query("SELECT * FROM fato_comercio_base100", conn)
df_base100['Data'] = pd.to_datetime(df_base100['Data'])
df_score = pd.read_sql_query("SELECT * FROM dim_scorecard_comercio ORDER BY retorno_12m_pct ASC", conn)

plt.style.use('seaborn-v0_8-whitegrid')
fig = plt.figure(figsize=(18, 11))
gs = fig.add_gridspec(2, 2, height_ratios=[1.1, 1])
fig.suptitle('GeoMacro Radar — Módulo 4: Comércio, Varejo, Consumo e Logística Marítima (2021–2026)', fontsize=15, fontweight='bold', y=0.98)

ax1 = fig.add_subplot(gs[0, :])
cores = {
    'Frete_Maritimo_Global': '#d35400',
    'Consumo_Basico_Defensivo': '#27ae60',
    'Ecommerce_Global_AMZN': '#2980b9',
    'Varejo_EUA_XRT': '#8e44ad',
    'Varejo_Moda_Brasil': '#e67e22',
    'Varejo_Ecomm_Brasil': '#c0392b'
}

for col in cores:
    if col in df_base100.columns:
        ax1.plot(df_base100['Data'], df_base100[col], label=col, color=cores[col], linewidth=2.2)

ax1.axhline(100, color='black', linestyle='--', linewidth=1, alpha=0.6)
ax1.set_title('1. Impacto dos Juros e Logística no Consumo (Base 100 em Fev/2021)', fontweight='bold', fontsize=12)
ax1.set_ylabel('Índice (Fev/2021 = 100)')
ax1.legend(loc='upper left', ncol=3, frameon=True)

ax2 = fig.add_subplot(gs[1, 0])
cores_bar = ['#27ae60' if x > 5 else '#2980b9' if x > 0 else '#c0392b' for x in df_score['retorno_12m_pct']]
bars = ax2.barh(df_score['segmento_ativo'], df_score['retorno_12m_pct'], color=cores_bar)
ax2.axvline(0, color='black', linewidth=0.9)
ax2.set_title('2. Momentum Recente: Variação nos Últimos 12 Meses (%)', fontweight='bold', fontsize=12)
ax2.set_xlabel('Retorno 12 Meses (%)')
for bar in bars:
    w = bar.get_width()
    ax2.text(w + (1.2 if w >= 0 else -7.5), bar.get_y() + bar.get_height()/2, f'{w:.1f}%', va='center', fontweight='bold', fontsize=9)

ax3 = fig.add_subplot(gs[1, 1])
bars_dd = ax3.barh(df_score['segmento_ativo'], df_score['drawdown_max_pct'], color='#8e44ad', alpha=0.85)
ax3.set_title('3. Destruição de Valor em Ciclos de Juros Altos (Drawdown Máximo %)', fontweight='bold', fontsize=12)
ax3.set_xlabel('Drawdown Máximo (%)')
for bar in bars_dd:
    w = bar.get_width()
    ax3.text(w - 8.5, bar.get_y() + bar.get_height()/2, f'{w:.1f}%', va='center', fontweight='bold', color='white', fontsize=9)

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig('reports/modulo4_comercio_consumo.png', dpi=300)
print("Painel do Módulo 4 salvo com sucesso!")
conn.close()