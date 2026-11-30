"""
Algoritmo Apriori (Agrawal & Srikant, 1994) implementado do zero + geração de regras.

Definições (N = nº de transações):
  suporte(X)        = nº de transações que contêm X / N
  confiança(A -> C) = suporte(A ∪ C) / suporte(A)
  lift(A -> C)      = confiança(A -> C) / suporte(C)
                      (> 1: A aumenta a chance de C; = 1: independentes; < 1: inibe)

Ideia central (propriedade anti-monótona / "princípio Apriori"):
  se um conjunto de itens é infrequente, nenhum superconjunto dele é frequente.
  Logo os candidatos de tamanho k são gerados só a partir dos frequentes de
  tamanho k-1 (junção) e descartados se algum subconjunto (k-1) for infrequente (poda).
"""
from itertools import combinations

import numpy as np
import pandas as pd


def _contar(X, candidato):
    """Nº de transações que contêm TODOS os itens do candidato (AND das colunas)."""
    mascara = X[:, candidato[0]].copy()
    for j in candidato[1:]:
        mascara &= X[:, j]
    return int(np.count_nonzero(mascara))


def apriori(X, suporte_minimo, atributo_de=None, verbose=True):
    """
    X              matriz booleana (transações x itens)
    suporte_minimo fração mínima de transações (ex.: 0.005 = 0,5 %)
    atributo_de    lista com o atributo de origem de cada item. Como cada transação
                   tem 1 só valor por atributo, candidatos com 2 itens do mesmo
                   atributo têm suporte 0 e são descartados sem contagem.
    Retorna dict {tupla_de_itens_ordenada: contagem} com todos os conjuntos frequentes.
    """
    n = X.shape[0]
    limite = suporte_minimo * n

    # ---- L1: itens frequentes
    contagens = X.sum(axis=0)
    L = {(j,): int(c) for j, c in enumerate(contagens) if c >= limite}
    frequentes = dict(L)
    if verbose:
        print(f"  k=1: {X.shape[1]} itens, {len(L)} frequentes")

    k = 2
    while L:
        anteriores = sorted(L)
        candidatos = []
        # ---- junção: une pares que compartilham os k-2 primeiros itens
        for i in range(len(anteriores)):
            for j in range(i + 1, len(anteriores)):
                a, b = anteriores[i], anteriores[j]
                if a[:-1] != b[:-1]:
                    break                      # lista ordenada: não há mais pares com esse prefixo
                cand = a + (b[-1],)
                if atributo_de is not None and \
                        len({atributo_de[x] for x in cand}) < len(cand):
                    continue                   # dois valores do mesmo atributo: impossível
                # ---- poda: todos os subconjuntos de tamanho k-1 precisam ser frequentes
                if all(sub in L for sub in combinations(cand, k - 1)):
                    candidatos.append(cand)
        # ---- contagem de suporte e filtragem
        L = {}
        for cand in candidatos:
            c = _contar(X, cand)
            if c >= limite:
                L[cand] = c
        if verbose:
            print(f"  k={k}: {len(candidatos)} candidatos, {len(L)} frequentes")
        frequentes.update(L)
        k += 1
    return frequentes


def gerar_regras(frequentes, n, itens, confianca_minima, lift_minimo=0.0):
    """Gera todas as regras A -> C a partir dos conjuntos frequentes."""
    linhas = []
    for conjunto, cont in frequentes.items():
        if len(conjunto) < 2:
            continue
        for r in range(1, len(conjunto)):
            for A in combinations(conjunto, r):           # A já sai ordenado
                Cq = tuple(x for x in conjunto if x not in A)
                sup_A = frequentes[A] / n                  # existe: anti-monotonicidade
                sup_C = frequentes[Cq] / n
                sup = cont / n
                conf = sup / sup_A
                if conf < confianca_minima:
                    continue
                lift = conf / sup_C
                if lift < lift_minimo:
                    continue
                # melhoria = conf(A->C) - maior conf(A'->C) com A' subconjunto próprio de A
                # (A' vazio => conf = suporte(C)). Todos os A'∪C são frequentes.
                conf_sub = sup_C
                for r2 in range(1, len(A)):
                    for A2 in combinations(A, r2):
                        uniao = tuple(sorted(A2 + Cq))
                        conf_sub = max(conf_sub, frequentes[uniao] / frequentes[A2])
                linhas.append({
                    "antecedente": " E ".join(itens[i] for i in A),
                    "consequente": " E ".join(itens[i] for i in Cq),
                    "n_itens": len(conjunto),
                    "transacoes": cont,
                    "suporte": sup,
                    "confianca": conf,
                    "lift": lift,
                    "suporte_consequente": sup_C,
                    "alavancagem": sup - sup_A * sup_C,
                    "conviccao": (1 - sup_C) / (1 - conf) if conf < 1 else np.inf,
                    "melhoria": conf - conf_sub,
                })
    regras = pd.DataFrame(linhas)
    if len(regras):
        regras = regras.sort_values(["lift", "confianca"], ascending=False).reset_index(drop=True)
    return regras
