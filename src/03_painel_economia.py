import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

os.makedirs('reports', exist_ok=True)
conn = sqlite3.connect('sql/geomacro_radar.db')

df_base100 = pd.read_sql_query("SELECT * FROM fato_economia_base100", conn)
df_base100['Data'] = pd.to_datetime(df_base100['Data'])

df_diario = pd.read_sql_query("SELECT * FROM fato_economia_diaria", conn)
df_score = pd.read_sql_query("SELECT * FROM dim_scorecard_economia ORDER BY retorno_12m_pct ASC", conn)

plt.style.use('seaborn-v0_8-whitegrid')
fig = plt.figure(figsize=(18, 11))
gs = fig.add_gridspec(2, 2, height_ratios=[1.1, 1])
fig.suptitle('GeoMacro Radar — Módulo 1: Rotação de Valor e Risco Geopolítico Global (2020–2026)', fontsize=16, fontweight='bold', y=0.98)

# --- GRÁFICO 1 (Topo inteiro): Evolução Base 100 ---
ax1 = fig.add_subplot(gs[0, :])
cores_linhas = {
    'Ouro_Protecao': '#f1c40f',
    'Juros_EUA_10Anos': '#e74c3c',
    'SP500_EUA': '#2980b9',
    'Ibovespa_Brasil': '#27ae60',
    'Dolar_Real': '#8e44ad',
    'Petroleo_Brent': '#d35400',
    'Dolar_Index_Global': '#7f8c8d'
}

for col in cores_linhas:
    if col in df_base100.columns:
        ax1.plot(df_base100['Data'], df_base100[col], label=col, color=cores_linhas[col], linewidth=2.2)

ax1.axhline(100, color='black', linestyle='--', linewidth=1, alpha=0.6)
ax1.set_title('1. Corrida de Valor Acumulado (Base 100 em Jan/2020 — Proteção vs. Risco)', fontweight='bold', fontsize=12)
ax1.set_ylabel('Índice (Jan/2020 = 100)')
ax1.legend(loc='upper left', ncol=4, frameon=True)

# --- GRÁFICO 2 (Inferior Esquerdo): Ranking Retorno 12 Meses ---
ax2 = fig.add_subplot(gs[1, 0])
cores_barras = ['#27ae60' if x > 15 else '#2980b9' if x > 0 else '#c0392b' for x in df_score['retorno_12m_pct']]
bars = ax2.barh(df_score['ativo'], df_score['retorno_12m_pct'], color=cores_barras)
ax2.axvline(0, color='black', linewidth=0.9)
ax2.set_title('2. Momentum Recente: Retorno nos Últimos 12 Meses (%)', fontweight='bold', fontsize=12)
ax2.set_xlabel('Variação 12 Meses (%)')
for bar in bars:
    w = bar.get_width()
    ax2.text(w + (1.5 if w >= 0 else -6), bar.get_y() + bar.get_height()/2, f'{w:.1f}%', va='center', fontweight='bold', fontsize=9)

# --- GRÁFICO 3 (Inferior Direito): Matriz de Correlação ---
ax3 = fig.add_subplot(gs[1, 1])
retornos = df_diario.drop(columns=['Data']).pct_change().dropna()
corr = retornos.corr()
sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdBu_r', center=0, vmin=-0.6, vmax=0.6, ax=ax3, cbar_kws={'shrink': 0.8})
ax3.set_title('3. Matriz de Correlação Diária (Hedge vs. Ativos de Risco)', fontweight='bold', fontsize=12)
ax3.tick_params(axis='x', rotation=35)

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig('reports/modulo1_economia_global.png', dpi=300)
print("Painel do Módulo 1 salvo com sucesso em 'reports/modulo1_economia_global.png'!")
conn.close()