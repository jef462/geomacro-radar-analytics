import pandas as pd
import numpy as np
import sqlite3
import os

os.makedirs('sql', exist_ok=True)

# 1. Carregar série diária consolidada
df = pd.read_csv('data/economia_global_diario.csv', parse_dates=['Data'])
df = df.sort_values('Data').reset_index(drop=True)

ativos = [col for col in df.columns if col != 'Data']

# 2. Calcular Retorno Normalizado (Base 100 em 2020) para comparação justa
df_base100 = pd.DataFrame({'Data': df['Data']})
for ativo in ativos:
    df_base100[ativo] = (df[ativo] / df[ativo].iloc[0]) * 100

df_base100.to_csv('data/economia_base100.csv', index=False)

# 3. Gerar Scorecard Quantitativo (O que ganha vs. O que perde valor)
scorecard = []

for ativo in ativos:
    serie = df[ativo]
    retornos_diarios = serie.pct_change().dropna()
    
    # Retorno total desde 2020 (%)
    ret_total = ((serie.iloc[-1] / serie.iloc[0]) - 1) * 100
    
    # Retorno últimos 12 meses (~252 pregões)
    ret_12m = ((serie.iloc[-1] / serie.iloc[-252]) - 1) * 100
    
    # Volatilidade anualizada (%)
    vol_anual = retornos_diarios.std() * np.sqrt(252) * 100
    
    # Drawdown máximo (%)
    pico_acumulado = serie.cummax()
    drawdown_max = (((serie - pico_acumulado) / pico_acumulado).min()) * 100
    
    # Médias Móveis (50 dias = curto/médio prazo | 200 dias = tendência estrutural)
    mm50 = serie.rolling(50).mean().iloc[-1]
    mm200 = serie.rolling(200).mean().iloc[-1]
    preco_atual = serie.iloc[-1]
    
    if preco_atual > mm50 and mm50 > mm200:
        regime = 'GANHANDO VALOR (Alta Forte)'
    elif preco_atual > mm200:
        regime = 'GANHANDO VALOR (Alta Moderada)'
    elif preco_atual < mm50 and mm50 < mm200:
        regime = 'PERDENDO VALOR (Baixa Forte)'
    else:
        regime = 'EM TRANSICAO / PRESSAO'
        
    scorecard.append({
        'ativo': ativo,
        'cotacao_atual': round(preco_atual, 2),
        'retorno_2020_2026_pct': round(ret_total, 2),
        'retorno_12m_pct': round(ret_12m, 2),
        'volatilidade_anual_pct': round(vol_anual, 2),
        'drawdown_max_pct': round(drawdown_max, 2),
        'regime_tendencia': regime
    })

df_scorecard = pd.DataFrame(scorecard).sort_values(by='retorno_12m_pct', ascending=False)
df_scorecard.to_csv('data/scorecard_economia_global.csv', index=False)

# 4. Gravar no Data Warehouse SQLite para cruzar com Indústria, Agro e Comércio
conn = sqlite3.connect('sql/geomacro_radar.db')
df.to_sql('fato_economia_diaria', conn, if_exists='replace', index=False)
df_base100.to_sql('fato_economia_base100', conn, if_exists='replace', index=False)
df_scorecard.to_sql('dim_scorecard_economia', conn, if_exists='replace', index=False)
conn.close()

print("=== RADAR QUANTITATIVO — MÓDULO 1: ECONOMIA GLOBAL (2020–2026) ===")
print(df_scorecard.to_string(index=False))