"""
Validação independente dos resultados (rodar depois de main.py nas duas bases).

0. Base x boletim oficial: admissões, desligamentos e salário médio de admissão
   (regra do MTE) calculados no arquivo bruto e comparados com o divulgado pelo MTE.
1. Completude do Apriori: enumera por FORÇA BRUTA (groupby do pandas em todas as
   combinações de atributos) todos os conjuntos de itens com suporte >= mínimo e
   compara com o que o Apriori encontrou (mesmos conjuntos e mesmas contagens).
2. Métricas das regras: recalcula suporte, confiança e lift de cada regra
   filtrando a base diretamente (sem usar a matriz one-hot nem o Apriori).
3. Representatividade da amostra de 5 %: compara as métricas das regras na
   amostra com as da base completa.
"""
from itertools import combinations

import numpy as np
import pandas as pd

import apriori as A
import config as C
import preprocessamento as P

R = C.RESULTADOS


def forca_bruta(base, suporte_minimo):
    n, out = len(base), {}
    for k in range(1, len(P.ATRIBUTOS) + 1):
        for atrs in combinations(P.ATRIBUTOS, k):
            cont = base.groupby(list(atrs), observed=True).size()
            for chave, c in cont[cont >= suporte_minimo * n].items():
                chave = chave if isinstance(chave, tuple) else (chave,)
                out[frozenset(f"{a}={v}" for a, v in zip(atrs, chave))] = int(c)
    return out


def mascara(base, lado):
    m = np.ones(len(base), dtype=bool)
    for item in lado.split(" E "):
        a, v = item.split("=", 1)
        m &= (base[a] == v).values
    return m


def conferir_boletim():
    """Totais do arquivo bruto x boletim oficial do MTE (divulgado em 28/08/2026)."""
    bruto = pd.read_csv(C.ARQ_COMPLETO, sep=";", dtype=str, encoding="utf-8",
                        usecols=["saldomovimentação", "salário", "categoria"])
    adm = bruto["saldomovimentação"] == "1"
    desl = bruto["saldomovimentação"] == "-1"
    sal = P._numero(bruto["salário"])
    # regra do MTE para o salário médio: 0,3 a 150 SM e sem intermitentes
    regra = adm & (sal / C.SALARIO_MINIMO).between(C.SAL_MIN_VALIDO, C.SAL_MAX_VALIDO) \
        & (bruto["categoria"] != "111")
    media = sal[regra].mean()
    print(f"[0] Admissões: {adm.sum():,} (boletim {BOLETIM['admissoes']:,}) | "
          f"desligamentos: {desl.sum():,} (boletim {BOLETIM['desligamentos']:,}) | "
          f"salário médio de admissão: R$ {media:.2f} (boletim R$ {BOLETIM['salario_medio']:.2f})")
    return int(adm.sum()), int(desl.sum()), media


# números divulgados pelo MTE para julho/2026 (sumário executivo do Novo CAGED)
BOLETIM = {"admissoes": 2262888, "desligamentos": 2204320, "salario_medio": 2419.23}


def main():
    # 0 -------------------------------------------------------------------
    adm, desl, media = conferir_boletim()

    base = pd.read_pickle(R / "base_completa" / "base_transacoes.pkl")
    n = len(base)

    # 1 -------------------------------------------------------------------
    X, itens, attr = P.para_transacoes(base)
    freq = A.apriori(X, C.SUPORTE_MINIMO, attr, verbose=False)
    freq_ap = {frozenset(itens[i] for i in k): c for k, c in freq.items()}
    freq_fb = forca_bruta(base, C.SUPORTE_MINIMO)
    iguais = freq_ap == freq_fb
    print(f"[1] Apriori: {len(freq_ap)} conjuntos | força bruta: {len(freq_fb)} conjuntos "
          f"-> {'IDÊNTICOS (conjuntos e contagens)' if iguais else 'DIFERENTES!'}")

    # 2 -------------------------------------------------------------------
    regras = pd.read_csv(R / "base_completa" / "03_regras_todas.csv")
    erro = 0.0
    for r in regras.itertuples():
        mA, mC = mascara(base, r.antecedente), mascara(base, r.consequente)
        sup = (mA & mC).sum() / n
        conf = (mA & mC).sum() / mA.sum()
        lift = conf / (mC.sum() / n)
        erro = max(erro, abs(sup - r.suporte), abs(conf - r.confianca), abs(lift - r.lift))
    print(f"[2] {len(regras)} regras recalculadas direto na base: maior diferença = {erro:.2e}")

    # 3 -------------------------------------------------------------------
    am = pd.read_csv(R / "amostra" / "03_regras_todas.csv")
    m = regras.merge(am, on=["antecedente", "consequente"], suffixes=("_base", "_amostra"))
    so_base = len(regras) - len(m)
    so_amostra = len(am) - len(m)
    d_conf = (m.confianca_base - m.confianca_amostra).abs()
    d_sup = (m.suporte_base - m.suporte_amostra).abs()
    print(f"[3] Regras em comum base x amostra: {len(m)} (só na base: {so_base}, só na amostra: {so_amostra})")
    print(f"    diferença de confiança: média {100*d_conf.mean():.2f} p.p., máxima {100*d_conf.max():.2f} p.p.")
    print(f"    diferença de suporte:   média {100*d_sup.mean():.3f} p.p., máxima {100*d_sup.max():.3f} p.p.")
    pd.DataFrame({
        "verificação": ["admissões (base x boletim MTE)", "desligamentos (base x boletim MTE)",
                        "salário médio de admissão R$ (base x boletim MTE)",
                        "Apriori = força bruta", "maior erro nas métricas das regras",
                        "regras em comum base x amostra", "dif. média de confiança (p.p.)",
                        "dif. máxima de confiança (p.p.)"],
        "resultado": [f"{adm} x {BOLETIM['admissoes']}", f"{desl} x {BOLETIM['desligamentos']}",
                      f"{media:.2f} x {BOLETIM['salario_medio']:.2f}",
                      str(iguais), f"{erro:.2e}", f"{len(m)} de {len(regras)}",
                      f"{100*d_conf.mean():.2f}", f"{100*d_conf.max():.2f}"],
    }).to_csv(R / "validacao.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
