import yfinance as yf
import pandas as pd
import numpy as np
import sqlite3

ativos_comercio = {
    'LREN3.SA': 'Varejo_Moda_Brasil',
    'MGLU3.SA': 'Varejo_Ecomm_Brasil',
    'AMZN': 'Ecommerce_Global_AMZN',
    'XRT': 'Varejo_EUA_XRT',
    'XLP': 'Consumo_Basico_Defensivo',
    'ZIM': 'Frete_Maritimo_Global'
}

print("Conectando aos mercados globais e coletando dados do Módulo 4 (Comércio & Consumo)...")

# ZIM estreou na bolsa em jan/2021, então usamos 2021-02-01 para alinhar todas as 6 séries sem buracos
dados_brutos = yf.download(list(ativos_comercio.keys()), start='2021-02-01', progress=False)['Close']
dados_brutos = dados_brutos.rename(columns=ativos_comercio)

df = dados_brutos.ffill().dropna().reset_index()
df = df.rename(columns={'Date': 'Data'})
df = df.sort_values('Data').reset_index(drop=True)

df.to_csv('data/comercio_consumo_diario.csv', index=False)

# Base 100 em Fev/2021
ativos = [col for col in df.columns if col != 'Data']
df_base100 = pd.DataFrame({'Data': df['Data']})
for ativo in ativos:
    df_base100[ativo] = (df[ativo] / df[ativo].iloc[0]) * 100

df_base100.to_csv('data/comercio_base100.csv', index=False)

# Scorecard Quantitativo do Comércio & Consumo
scorecard = []
for ativo in ativos:
    serie = df[ativo]
    ret_diario = serie.pct_change().dropna()
    
    ret_total = ((serie.iloc[-1] / serie.iloc[0]) - 1) * 100
    ret_12m = ((serie.iloc[-1] / serie.iloc[-252]) - 1) * 100
    vol_anual = ret_diario.std() * np.sqrt(252) * 100
    
    pico = serie.cummax()
    dd_max = (((serie - pico) / pico).min()) * 100
    
    mm50 = serie.rolling(50).mean().iloc[-1]
    mm200 = serie.rolling(200).mean().iloc[-1]
    atual = serie.iloc[-1]
    
    if atual > mm50 and mm50 > mm200:
        regime = 'GANHANDO VALOR (Alta Forte)'
    elif atual > mm200:
        regime = 'GANHANDO VALOR (Alta Moderada)'
    elif atual < mm50 and mm50 < mm200:
        regime = 'PERDENDO VALOR (Baixa Forte)'
    else:
        regime = 'EM TRANSICAO / PRESSAO'
        
    scorecard.append({
        'segmento_ativo': ativo,
        'cotacao_atual': round(atual, 2),
        'retorno_2021_2026_pct': round(ret_total, 2),
        'retorno_12m_pct': round(ret_12m, 2),
        'volatilidade_anual_pct': round(vol_anual, 2),
        'drawdown_max_pct': round(dd_max, 2),
        'regime_tendencia': regime
    })

df_score = pd.DataFrame(scorecard).sort_values(by='retorno_12m_pct', ascending=False)
df_score.to_csv('data/scorecard_comercio_consumo.csv', index=False)

# Salvar no Data Warehouse SQLite
conn = sqlite3.connect('sql/geomacro_radar.db')
df.to_sql('fato_comercio_diaria', conn, if_exists='replace', index=False)
df_base100.to_sql('fato_comercio_base100', conn, if_exists='replace', index=False)
df_score.to_sql('dim_scorecard_comercio', conn, if_exists='replace', index=False)
conn.close()

print("\n=== RADAR QUANTITATIVO — MÓDULO 4: COMÉRCIO, VAREJO & LOGÍSTICA (2021–2026) ===")
print(df_score.to_string(index=False))