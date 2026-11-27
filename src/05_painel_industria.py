import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect('sql/geomacro_radar.db')

df_base100 = pd.read_sql_query("SELECT * FROM fato_industria_base100", conn)
df_base100['Data'] = pd.to_datetime(df_base100['Data'])
df_score = pd.read_sql_query("SELECT * FROM dim_scorecard_industria ORDER BY retorno_12m_pct ASC", conn)

plt.style.use('seaborn-v0_8-whitegrid')
fig = plt.figure(figsize=(18, 11))
gs = fig.add_gridspec(2, 2, height_ratios=[1.1, 1])
fig.suptitle('GeoMacro Radar — Módulo 2: Indústria, Guerra Tecnológica e Cadeias de Suprimentos (2020–2026)', fontsize=15, fontweight='bold', y=0.98)

# --- GRÁFICO 1 (Topo): Evolução Base 100 ---
ax1 = fig.add_subplot(gs[0, :])
cores = {
    'Semicondutores_Chips': '#2980b9',
    'Uranio_Energia_Nuclear': '#27ae60',
    'Aco_Siderurgia': '#7f8c8d',
    'Litio_Baterias': '#8e44ad',
    'Cobre_Industrial': '#d35400',
    'Defesa_Aeroespacial': '#c0392b'
}

for col in cores:
    if col in df_base100.columns:
        ax1.plot(df_base100['Data'], df_base100[col], label=col, color=cores[col], linewidth=2.2)

ax1.axhline(100, color='black', linestyle='--', linewidth=1, alpha=0.6)
ax1.set_title('1. Descolamento Industrial e Tecnológico (Base 100 em Jan/2020)', fontweight='bold', fontsize=12)
ax1.set_ylabel('Índice (Jan/2020 = 100)')
ax1.legend(loc='upper left', ncol=3, frameon=True)

# --- GRÁFICO 2 (Inferior Esquerdo): Retorno 12 Meses ---
ax2 = fig.add_subplot(gs[1, 0])
cores_bar = ['#27ae60' if x > 10 else '#2980b9' if x > 0 else '#c0392b' for x in df_score['retorno_12m_pct']]
bars = ax2.barh(df_score['setor_ativo'], df_score['retorno_12m_pct'], color=cores_bar)
ax2.axvline(0, color='black', linewidth=0.9)
ax2.set_title('2. Momentum Recente: Variação nos Últimos 12 Meses (%)', fontweight='bold', fontsize=12)
ax2.set_xlabel('Retorno 12 Meses (%)')
for bar in bars:
    w = bar.get_width()
    ax2.text(w + (1.2 if w >= 0 else -6.5), bar.get_y() + bar.get_height()/2, f'{w:.1f}%', va='center', fontweight='bold', fontsize=9)

# --- GRÁFICO 3 (Inferior Direito): Risco (Volatilidade) vs Retorno Total ---
ax3 = fig.add_subplot(gs[1, 1])
ax3.scatter(df_score['volatilidade_anual_pct'], df_score['retorno_2020_2026_pct'], s=180, color='#e67e22', edgecolors='black', zorder=3)
for _, row in df_score.iterrows():
    ax3.annotate(row['setor_ativo'], (row['volatilidade_anual_pct'] + 0.4, row['retorno_2020_2026_pct']), fontsize=9, fontweight='bold')

ax3.set_title('3. Matriz Risco x Retorno Acumulado (2020–2026)', fontweight='bold', fontsize=12)
ax3.set_xlabel('Volatilidade Anualizada (%) — Risco')
ax3.set_ylabel('Retorno Total 2020–2026 (%)')

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig('reports/modulo2_industria_tech.png', dpi=300)
print("Painel do Módulo 2 salvo com sucesso em 'reports/modulo2_industria_tech.png'!")
conn.close()
