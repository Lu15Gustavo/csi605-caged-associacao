"""
Pré-processamento da base do Novo CAGED para mineração de regras de associação.

Etapas (KDD):
  1. Seleção     -> só as colunas relevantes ao problema e só as ADMISSÕES
  2. Limpeza     -> remoção de ruído / valores não identificados (regras do MTE)
  3. Transformação
       - salário: normalizado pelo salário mínimo (R$ -> múltiplos de SM) e
         discretizado em faixas
       - escolaridade, setor (CNAE) e ocupação (CBO) agregados em categorias
  4. Transações  -> cada admissão vira uma transação com 4 itens
                    {Ocupação, Escolaridade, Setor, Faixa salarial}
"""
import numpy as np
import pandas as pd

import config as C


def carregar(caminho):
    """Lê o arquivo do CAGED (TXT original ou amostra no mesmo formato)."""
    return pd.read_csv(caminho, sep=";", usecols=C.COLUNAS, dtype=str, encoding="utf-8")


def _numero(serie):
    """Converte texto com vírgula decimal ('1621,00') em float."""
    return pd.to_numeric(serie.str.replace(",", ".", regex=False), errors="coerce")


def limpar(df):
    """Seleciona admissões e remove ruído. Devolve (base_limpa, funil)."""
    funil = [("Movimentações na base (jul/2026)", len(df))]

    df = df[df["saldomovimentação"] == "1"].copy()
    funil.append(("Apenas admissões", len(df)))

    df["sal"] = _numero(df["salário"])
    df["horas"] = _numero(df["horascontratuais"])
    df["sal_sm"] = df["sal"] / C.SALARIO_MINIMO          # normalização pelo SM

    filtros = [
        ("Sem salário < 0,3 SM ou > 150 SM",
         df["sal_sm"].between(C.SAL_MIN_VALIDO, C.SAL_MAX_VALIDO)),
        ("Sem intermitentes (categoria 111)", df["categoria"] != "111"),
        ("Sem aprendizes", df["indicadoraprendiz"] != "1"),
        ("Jornada > 30 h semanais", df["horas"] > C.JORNADA_MINIMA),
        ("Sem códigos 'não identificado'",
         (df["seção"] != "Z") & (df["cbo2002ocupação"] != "999999")
         & df["graudeinstrução"].isin(list(C.ESCOLARIDADE))),
    ]
    for nome, mascara in filtros:
        df = df[mascara.loc[df.index]]
        funil.append((nome, len(df)))
    return df, pd.DataFrame(funil, columns=["etapa", "registros"])


def transformar(df):
    """Gera os 4 atributos categóricos que formam cada transação."""
    out = pd.DataFrame(index=df.index)
    cbo = df["cbo2002ocupação"].str.zfill(6)
    out["Ocupação"] = cbo.str[0].map(C.OCUPACAO_GG)
    out["Escolaridade"] = df["graudeinstrução"].map(C.ESCOLARIDADE)
    out["Setor"] = df["seção"].map(C.SETOR)
    out["Faixa salarial"] = pd.cut(df["sal_sm"], bins=C.FAIXAS_SM,
                                   labels=C.ROTULOS_FAIXA, right=True).astype(str)
    # colunas auxiliares (não entram nas transações; usadas em gráficos/validação)
    out["cbo"] = cbo
    out["salario"] = df["sal"]
    out["sal_sm"] = df["sal_sm"]
    if out[["Ocupação", "Escolaridade", "Setor", "Faixa salarial"]].isna().any().any():
        raise ValueError("Há códigos sem rótulo no dicionário — verifique config.py")
    return out.reset_index(drop=True)


ATRIBUTOS = ["Ocupação", "Escolaridade", "Setor", "Faixa salarial"]


def para_transacoes(base):
    """
    Codificação one-hot: matriz booleana (n_transações x n_itens).
    Cada item tem a forma 'Atributo=valor'. Cada linha tem exatamente 4 itens True.
    Retorna (X, nomes_dos_itens, atributo_de_cada_item).
    """
    itens, colunas = [], []
    for atributo in ATRIBUTOS:
        valores = base[atributo].values
        for v in sorted(pd.unique(valores)):
            itens.append(f"{atributo}={v}")
            colunas.append(valores == v)
    X = np.asfortranarray(np.column_stack(colunas))       # colunas contíguas = contagem rápida
    atributo_de = [i.split("=", 1)[0] for i in itens]
    return X, itens, atributo_de
