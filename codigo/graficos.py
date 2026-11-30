"""Gráficos do trabalho (PNG, fundo branco) — chamados por main.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

import config as C

AZUL = "#257de0"
CINZA = "#c2c2c2"
TEXTO = "#191919"
TEXTO2 = "#666666"
GRADE = "#e7e7e7"
RAMPA = LinearSegmentedColormap.from_list(
    "azul", ["#f4f9ff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": TEXTO,
    "axes.edgecolor": CINZA, "axes.labelcolor": TEXTO2, "xtick.color": TEXTO2,
    "ytick.color": TEXTO2, "axes.titlesize": 13, "axes.titleweight": "bold",
    "axes.titlecolor": TEXTO, "figure.facecolor": "white", "savefig.facecolor": "white",
})


def _limpar_eixos(ax, eixo_grade="x"):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.grid(axis=eixo_grade, color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)


def _salvar(fig, caminho):
    fig.tight_layout()
    fig.savefig(caminho, dpi=200)
    plt.close(fig)


def funil(funil_df, caminho):
    df = funil_df.iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.barh(df["etapa"], df["registros"] / 1e6, color=AZUL, height=0.6)
    for y, v in enumerate(df["registros"]):
        ax.text(v / 1e6 + 0.04, y, f"{v:,.0f}".replace(",", "."), va="center", fontsize=10, color=TEXTO)
    ax.set_xlabel("milhões de registros")
    ax.set_xlim(0, df["registros"].max() / 1e6 * 1.2)
    ax.set_title("Seleção e limpeza: do arquivo do MTE às transações", loc="left")
    _limpar_eixos(ax)
    _salvar(fig, caminho)


def _barras_pct(ax, serie, titulo, ordem=None, top=None):
    pct = 100 * serie.value_counts(normalize=True)
    pct = pct[pct >= 0.05]          # oculta categorias residuais (ex.: forças armadas, 65 admissões)
    if ordem is not None:
        pct = pct.reindex(ordem).dropna()
    elif top is not None and len(pct) > top:
        outros = pct.iloc[top:].sum()
        pct = pd.concat([pct.iloc[:top], pd.Series({"Demais setores": outros})])
    pct = pct.iloc[::-1]
    ax.barh(pct.index, pct.values, color=AZUL, height=0.62)
    for y, v in enumerate(pct.values):
        ax.text(v + 0.8, y, f"{v:.1f}%".replace(".", ","), va="center", fontsize=9, color=TEXTO)
    ax.set_xlim(0, pct.max() * 1.22)
    ax.set_title(titulo, loc="left", fontsize=12)
    ax.tick_params(axis="y", labelsize=9)
    ax.set_xticks([])
    for lado in ("top", "right", "bottom"):
        ax.spines[lado].set_visible(False)


def perfil(base, caminho):
    fig, axs = plt.subplots(2, 2, figsize=(14, 8.6))
    _barras_pct(axs[0, 0], base["Ocupação"], "Ocupação (grande grupo CBO)")
    _barras_pct(axs[0, 1], base["Escolaridade"], "Escolaridade", ordem=C.ORDEM_ESCOLARIDADE[::-1][::-1])
    _barras_pct(axs[1, 0], base["Setor"], "Setor econômico (seção CNAE) — 10 maiores", top=10)
    _barras_pct(axs[1, 1], base["Faixa salarial"], "Faixa salarial (salário mínimo = R$ 1.621)",
                ordem=C.ROTULOS_FAIXA)
    fig.suptitle(f"Perfil das {len(base):,} admissões analisadas — julho/2026".replace(",", "."),
                 x=0.01, ha="left", fontsize=14, fontweight="bold")
    _salvar(fig, caminho)


def _heatmap(tab, titulo, subtitulo, caminho, largura=10, altura=5.5, fmt="{:.0f}%"):
    fig, ax = plt.subplots(figsize=(largura, altura))
    vals = tab.values
    im = ax.imshow(vals, cmap=RAMPA, aspect="auto", vmin=0, vmax=100)
    ax.set_xticks(range(tab.shape[1]), tab.columns, fontsize=10)
    ax.set_yticks(range(tab.shape[0]), tab.index, fontsize=10)
    ax.tick_params(length=0)
    for (i, j), v in np.ndenumerate(vals):
        cor = "white" if v >= 50 else TEXTO
        ax.text(j, i, fmt.format(v).replace(".", ","), ha="center", va="center", fontsize=9.5, color=cor)
    for lado in ax.spines.values():
        lado.set_visible(False)
    ax.set_xticks(np.arange(-.5, tab.shape[1]), minor=True)
    ax.set_yticks(np.arange(-.5, tab.shape[0]), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    ax.xaxis.tick_top()
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=9, colors=TEXTO2)
    cb.set_label("% da linha", color=TEXTO2)
    ax.set_title(titulo + "\n", loc="left")
    fig.text(0.01, 0.005, subtitulo, fontsize=9, color=TEXTO2)
    _salvar(fig, caminho)


def heatmaps(base, saida):
    t = pd.crosstab(base["Escolaridade"], base["Faixa salarial"], normalize="index") * 100
    t = t.reindex(index=C.ORDEM_ESCOLARIDADE, columns=C.ROTULOS_FAIXA)
    _heatmap(t, "Escolaridade × faixa salarial",
             "Cada célula = confiança da regra {Escolaridade} → {Faixa salarial} (% da linha). "
             "Fonte: Novo CAGED, admissões de jul/2026.",
             saida / "g3_escolaridade_x_salario.png", 10, 5.2)

    ordem_oc = (base.groupby("Ocupação")["salario"].median().sort_values().index)
    ordem_oc = [o for o in ordem_oc if (base["Ocupação"] == o).mean() >= 0.003]
    t = pd.crosstab(base["Ocupação"], base["Faixa salarial"], normalize="index") * 100
    t = t.reindex(index=ordem_oc, columns=C.ROTULOS_FAIXA)
    _heatmap(t, "Ocupação (grande grupo CBO) × faixa salarial",
             "Cada célula = confiança da regra {Ocupação} → {Faixa salarial}. "
             "Grupos ordenados pela mediana salarial. Forças armadas omitidas (65 admissões).",
             saida / "g4_ocupacao_x_salario.png", 11, 5.6)

    top_set = base["Setor"].value_counts().index[:10]
    sub = base[base["Setor"].isin(top_set)]
    oc = sub["Ocupação"].value_counts().index[:7]
    t = pd.crosstab(sub["Setor"], sub["Ocupação"], normalize="index") * 100
    t = t.reindex(index=top_set, columns=oc)
    curtos = {"Serviços e vendedores do comércio": "Serviços e\nvendedores",
              "Produção, obras e transporte": "Produção, obras\ne transporte",
              "Serviços administrativos": "Serviços\nadministrativos",
              "Técnicos de nível médio": "Técnicos de\nnível médio",
              "Agropecuários e pesca": "Agropecuários\ne pesca",
              "Produção em processos contínuos": "Processos\ncontínuos",
              "Profissionais das ciências e artes": "Profissionais\n(ciências e artes)",
              "Reparação e manutenção": "Reparação e\nmanutenção",
              "Dirigentes e gerentes": "Dirigentes e\ngerentes"}
    t.columns = [curtos.get(c, c) for c in t.columns]
    _heatmap(t, "Setor econômico × ocupação (10 maiores setores)",
             "Cada célula = confiança da regra {Setor} → {Ocupação} (% das admissões do setor). "
             "Colunas: 7 grandes grupos CBO mais frequentes.",
             saida / "g5_setor_x_ocupacao.png", 13, 6.2)


def dispersao(regras, caminho):
    fig, ax = plt.subplots(figsize=(10, 5.6))
    r = regras.sort_values("lift")
    rampa_pontos = LinearSegmentedColormap.from_list(
        "azul_pontos", ["#b6d5f8", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"])
    sc = ax.scatter(100 * r["suporte"], 100 * r["confianca"], c=r["lift"], cmap=rampa_pontos,
                    norm=matplotlib.colors.LogNorm(vmin=1.2, vmax=r["lift"].max()),
                    s=46, edgecolor="white", linewidth=1.0)
    ax.set_xscale("log")
    ax.set_xlabel("suporte (% das admissões, escala log)")
    ax.set_ylabel("confiança (%)")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    cb = fig.colorbar(sc, ax=ax, pad=0.02)
    cb.outline.set_visible(False)
    cb.set_label("lift (escala log)", color=TEXTO2)
    ticks = [t for t in (1.2, 2, 3, 5, 10, 20) if t <= r["lift"].max()]
    cb.set_ticks(ticks)
    cb.set_ticklabels([f"{t:g}".replace(".", ",") for t in ticks])
    cb.ax.minorticks_off()
    cb.ax.tick_params(colors=TEXTO2)
    ax.set_title(f"As {len(regras)} regras encontradas: suporte × confiança × lift", loc="left")
    _limpar_eixos(ax, "both")
    _salvar(fig, caminho)


def chance_salario_alto(base, regras_sal, caminho):
    alvo = "Faixa salarial=Mais de 3 SM"
    r = regras_sal[regras_sal["consequente"] == alvo].sort_values("confianca")
    taxa_base = 100 * (base["Faixa salarial"] == "Mais de 3 SM").mean()
    rot = (r["antecedente"].str.replace("Ocupação=", "", regex=False)
           .str.replace("Escolaridade=", "", regex=False).str.replace(" E ", " + ", regex=False))
    fig, ax = plt.subplots(figsize=(10, 3.9))
    ax.barh(rot, 100 * r["confianca"], color=AZUL, height=0.58)
    for y, (v, l) in enumerate(zip(r["confianca"], r["lift"])):
        ax.text(100 * v + 1, y, f"{100*v:.0f}%  (lift {l:.1f})".replace(".", ","), va="center", fontsize=9.5)
    ax.axvline(taxa_base, color=TEXTO2, linewidth=1.2)
    ax.set_ylim(-0.6, len(r) - 0.1)
    ax.text(taxa_base + 0.8, len(r) - 0.35, f"média geral: {taxa_base:.1f}%".replace(".", ","),
            color=TEXTO2, fontsize=9, va="center")
    ax.set_xlim(0, 100)
    ax.set_xlabel("confiança da regra = % das admissões com salário acima de 3 SM")
    _limpar_eixos(ax)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.text(0.01, 0.95, "Quem é contratado com mais de 3 salários mínimos (> R$ 4.863)?",
             fontsize=13, fontweight="bold", va="center")
    fig.savefig(caminho, dpi=200)
    plt.close(fig)


def gerar(base, funil_df, principais, gerais, salario, saida):
    funil(funil_df, saida / "g1_funil.png")
    perfil(base, saida / "g2_perfil_base.png")
    heatmaps(base, saida)
    dispersao(gerais, saida / "g6_regras_dispersao.png")
    chance_salario_alto(base, salario, saida / "g7_salario_acima_3sm.png")
    print(f"Gráficos salvos em {saida}")
