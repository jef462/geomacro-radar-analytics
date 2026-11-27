import yfinance as yf
import pandas as pd
import os

os.makedirs('data', exist_ok=True)

# Dicionário de ativos estratégicos para medir rotação de valor na economia global
ativos = {
    'GC=F': 'Ouro_Protecao',
    'BZ=F': 'Petroleo_Brent',
    'DX-Y.NYB': 'Dolar_Index_Global',
    '^TNX': 'Juros_EUA_10Anos',
    '^GSPC': 'SP500_EUA',
    '^BVSP': 'Ibovespa_Brasil',
    'BRL=X': 'Dolar_Real'
}

print("Conectando aos mercados globais (Yahoo Finance) e baixando séries de 2020 a 2026...")

dados_brutos = yf.download(list(ativos.keys()), start='2020-01-01', progress=False)['Close']
dados_brutos = dados_brutos.rename(columns=ativos)

# Preencher eventuais feriados locais usando o último fechamento válido (Forward Fill)
dados_limpos = dados_brutos.ffill().dropna()
dados_limpos.index.name = 'Data'

dados_limpos.to_csv('data/economia_global_diario.csv')

print(f"\nColeta concluída com sucesso! {len(dados_limpos)} pregões capturados.")
print("\nÚltimas cotações registradas:")
print(dados_limpos.tail(5).round(2).to_string())