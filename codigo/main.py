"""
CSI605 — Projeto Prático II — Grupo 14 — ASSOCIAÇÃO no Novo CAGED (jul/2026)

Execução:
    python main.py            -> usa a base completa (dados/CAGEDMOV202607.txt), se existir;
                                 caso contrário usa a amostra de 5 %
    python main.py --amostra  -> força o uso da amostra (dados/amostra_CAGEDMOV202607_5pct.csv)

Saídas em resultados/ (CSVs, planilha regras.xlsx e gráficos .png).
"""
import sys
import time

import pandas as pd

import apriori as A
import config as C
import preprocessamento as P


def descrever_base(base):
    """Tabelas de frequência dos 4 atributos (características da base)."""
    tabelas = {}
    for atributo in P.ATRIBUTOS:
        t = base[atributo].value_counts().rename("admissões").to_frame()
        t["%"] = (100 * t["admissões"] / len(base)).round(2)
        t["salário médio (R$)"] = base.groupby(atributo)["salario"].mean().round(2)
        tabelas[atributo] = t
    return tabelas


def main():
    usar_amostra = "--amostra" in sys.argv or not C.ARQ_COMPLETO.exists()
    arquivo = C.ARQ_AMOSTRA if usar_amostra else C.ARQ_COMPLETO
    saida = C.RESULTADOS / ("amostra" if usar_amostra else "base_completa")
    saida.mkdir(parents=True, exist_ok=True)
    print(f"Base: {arquivo.name}")

    # 1-3. seleção, limpeza e transformação -----------------------------------
    t0 = time.time()
    bruto = P.carregar(arquivo)
    limpo, funil = P.limpar(bruto)
    base = P.transformar(limpo)
    print(f"Pré-processamento: {time.time() - t0:.1f} s")
    print(funil.to_string(index=False))
    funil.to_csv(saida / "01_funil_preprocessamento.csv", index=False, encoding="utf-8-sig")

    tabelas = descrever_base(base)
    print(f"\nSalário médio de admissão (base limpa): R$ {base['salario'].mean():,.2f}")

    # 4. transações + Apriori -----------------------------------------------
    X, itens, atributo_de = P.para_transacoes(base)
    n = X.shape[0]
    print(f"\nApriori: {n:,} transações, {len(itens)} itens distintos, "
          f"suporte mínimo {C.SUPORTE_MINIMO:.1%}")
    t0 = time.time()
    frequentes = A.apriori(X, C.SUPORTE_MINIMO, atributo_de)
    print(f"Tempo do Apriori: {time.time() - t0:.2f} s  |  {len(frequentes)} conjuntos frequentes")

    conj = pd.DataFrame({
        "itens": [" E ".join(itens[i] for i in k) for k in frequentes],
        "tamanho": [len(k) for k in frequentes],
        "transacoes": list(frequentes.values()),
    })
    conj["suporte"] = conj["transacoes"] / n
    conj = conj.sort_values(["tamanho", "suporte"], ascending=[True, False])
    conj.to_csv(saida / "02_conjuntos_frequentes.csv", index=False, encoding="utf-8-sig")

    # 5. regras -------------------------------------------------------------
    todas = A.gerar_regras(frequentes, n, itens,
                           confianca_minima=min(C.CONFIANCA_MINIMA, C.CONFIANCA_MINIMA_SALARIO),
                           lift_minimo=min(C.LIFT_MINIMO, C.LIFT_MINIMO_SALARIO))

    # (a) análise geral: conf >= 50 %, lift >= 1,2
    gerais = todas[(todas.confianca >= C.CONFIANCA_MINIMA) & (todas.lift >= C.LIFT_MINIMO)]
    # (b) regras principais: 1 item no consequente e sem redundância
    principais = gerais[(~gerais.consequente.str.contains(" E "))
                        & (gerais.melhoria >= C.MELHORIA_MINIMA)]
    # (c) análise dirigida ao salário: consequente = faixa salarial
    salario = todas[todas.consequente.str.startswith("Faixa salarial=")
                    & ~todas.consequente.str.contains(" E ")
                    & (todas.confianca >= C.CONFIANCA_MINIMA_SALARIO)
                    & (todas.lift >= C.LIFT_MINIMO_SALARIO)
                    & (todas.melhoria >= C.MELHORIA_MINIMA)]
    salario = salario.sort_values(["consequente", "confianca"], ascending=[False, False])

    gerais.to_csv(saida / "03_regras_todas.csv", index=False, encoding="utf-8-sig")
    principais.to_csv(saida / "04_regras_principais.csv", index=False, encoding="utf-8-sig")
    salario.to_csv(saida / "05_regras_salario.csv", index=False, encoding="utf-8-sig")
    base[P.ATRIBUTOS + ["salario"]].to_pickle(saida / "base_transacoes.pkl")

    print(f"\nRegras (conf >= {C.CONFIANCA_MINIMA:.0%}, lift >= {C.LIFT_MINIMO}): {len(gerais)}")
    print(f"Regras principais (1 consequente, melhoria >= {C.MELHORIA_MINIMA:.0%}): {len(principais)}")
    print(f"Regras sobre salário (conf >= {C.CONFIANCA_MINIMA_SALARIO:.0%}, "
          f"lift >= {C.LIFT_MINIMO_SALARIO}): {len(salario)}")

    # planilha consolidada (precisa de openpyxl)
    try:
        with pd.ExcelWriter(saida / "regras.xlsx") as xl:
            for nome, df in [("Funil", funil), ("Regras principais", principais),
                             ("Regras salário", salario), ("Todas as regras", gerais),
                             ("Conjuntos frequentes", conj)]:
                df.to_excel(xl, sheet_name=nome, index=False)
            for atributo, t in tabelas.items():
                t.to_excel(xl, sheet_name=f"Base - {atributo}"[:31])
    except ImportError:
        print("(openpyxl não instalado: planilha .xlsx não gerada; os CSVs foram salvos)")

    # gráficos
    try:
        import graficos
        graficos.gerar(base, funil, principais, gerais, salario, saida)
    except ImportError as e:
        print(f"(gráficos não gerados: {e})")

    pd.set_option("display.width", 220)
    pd.set_option("display.max_colwidth", 80)
    cols = ["antecedente", "consequente", "suporte", "confianca", "lift"]
    print("\nTop 15 regras principais por lift:")
    print(principais[cols].head(15).to_string(index=False))
    print(f"\nResultados salvos em: {saida}")


if __name__ == "__main__":
    main()
