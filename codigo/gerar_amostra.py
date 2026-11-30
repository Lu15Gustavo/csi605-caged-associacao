"""
Gera a amostra aleatória simples (5 %) da base completa, no MESMO formato do
arquivo original do MTE (todas as colunas, ';' e vírgula decimal), para que
main.py rode igual na amostra e na base inteira.

Uso: python gerar_amostra.py   (precisa de dados/CAGEDMOV202607.txt)
"""
import pandas as pd

import config as C

FRACAO = 0.05
SEMENTE = 42

df = pd.read_csv(C.ARQ_COMPLETO, sep=";", dtype=str, encoding="utf-8")
amostra = df.sample(frac=FRACAO, random_state=SEMENTE).sort_index()
amostra.to_csv(C.ARQ_AMOSTRA, sep=";", index=False, encoding="utf-8")
print(f"{len(df):,} registros -> amostra de {len(amostra):,} ({FRACAO:.0%}) salva em {C.ARQ_AMOSTRA}")
