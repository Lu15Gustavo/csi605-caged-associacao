# CSI605 — Projeto Prático II — Grupo 14

**Tarefa:** Associação · **Base:** Novo CAGED (MTE) · **Problema:** identificar relações entre ocupações, escolaridade, setores econômicos e faixas salariais.

Usamos os microdados de movimentações de **julho/2026** (`CAGEDMOV202607`): 4.467.208 registros e 28 atributos. As **admissões** viram transações com 4 itens: {Ocupação, Escolaridade, Setor, Faixa salarial}. As regras são mineradas com o algoritmo **Apriori, implementado do zero** (`codigo/apriori.py`).

## Estrutura

```
csi605-caged-associacao/
├─ codigo/
│   ├─ config.py            parâmetros (suporte, confiança, lift...) e dicionários de códigos
│   ├─ preprocessamento.py  seleção, limpeza (ruído), transformação/normalização, transações
│   ├─ apriori.py           Apriori (junção, poda, contagem) + geração de regras
│   ├─ graficos.py          figuras (.png)
│   ├─ main.py              executa o pipeline completo
│   ├─ validacao.py         conferências independentes (força bruta, recálculo, amostra x base)
│   └─ gerar_amostra.py     gera a amostra aleatória de 5 %
├─ dados/
│   ├─ CAGEDMOV202607.7z                  base COMPLETA original do MTE (55 MB; 466 MB extraída)
│   ├─ amostra_CAGEDMOV202607_5pct.csv    amostra aleatória simples de 5 % (mesmo formato)
│   └─ dicionario/                        layout oficial do MTE (.xlsx) + tabelas de códigos usadas
├─ resultados/
│   ├─ base_completa/   regras.xlsx, CSVs e gráficos com as 2.076.816 admissões
│   ├─ amostra/         os mesmos resultados com a amostra de 5 %
│   └─ validacao.csv    resultado das 4 conferências (validacao.py)
└─ apresentacao/        slides (.pptx e .pdf) e roteiro do vídeo
```

## Como executar

1. Instale o Python 3.9+ e as dependências:
   ```
   pip install -r requirements.txt
   ```
2. Rodar com a **amostra** (já incluída, leva alguns segundos):
   ```
   cd codigo
   python main.py --amostra
   ```
3. Rodar com a **base completa** (incluída no repositório como `dados/CAGEDMOV202607.7z`): extraia o arquivo dentro de `dados/` (7-Zip ou o Explorador do Windows 11) para obter `dados/CAGEDMOV202607.txt` (466 MB). Ex.: `7z x dados/CAGEDMOV202607.7z -odados`. Depois:
   ```
   python main.py
   ```
   O `.txt` extraído não é versionado (passa do limite de 100 MB do GitHub); o `.7z` é o arquivo original do MTE, sem alterações.
4. Conferência (depois de rodar as duas versões, precisa do `.txt` extraído): `python validacao.py`

> No Windows, se aparecer erro de codificação ao imprimir, rode antes `set PYTHONIOENCODING=utf-8` (cmd) ou `$env:PYTHONIOENCODING='utf-8'` (PowerShell).

## Metodologia

| Etapa | O que foi feito |
|---|---|
| Seleção | 4 atributos de análise (`cbo2002ocupação`, `graudeinstrução`, `seção`, `salário`) e 4 de controle (`saldomovimentação`, `categoria`, `indicadoraprendiz`, `horascontratuais`); os outros 20 foram descartados. Apenas admissões. |
| Limpeza (ruído) | Salário entre 0,3 e 150 SM e sem intermitentes (mesma regra do MTE); sem aprendizes; jornada > 30 h; sem códigos "não identificado". Restam 2.076.816 admissões (91,8 %). |
| Transformação | Salário ÷ salário mínimo de 2026 (R$ 1.621, Decreto 12.797/2025), discretizado em faixas: até 1, >1–1,5, >1,5–2, >2–3 e mais de 3 SM. CBO agregada em 10 grandes grupos, escolaridade em 7 níveis e setor nas 21 seções da CNAE. Total: 43 itens. |
| Apriori | Suporte mínimo de 0,3 % (≈ 6.230 admissões), confiança mínima de 50 % e lift mínimo de 1,2. Regras redundantes são podadas por melhoria < 2 p.p. A análise dirigida ao salário usa consequente = faixa salarial, confiança ≥ 30 % e lift ≥ 1,5. |

## Principais resultados (base completa)

- 558 conjuntos frequentes, **178 regras**, 94 não redundantes e 12 sobre salário.
- {Pós-graduação} → {Mais de 3 SM}: confiança 58,5 %, lift 15,1.
- {Profissionais das ciências e artes + Pós-graduação} → {Mais de 3 SM}: confiança 68,9 %, lift 17,8.
- {Setor Construção} → {Produção, obras e transporte}: confiança 77,0 %, lift 2,9.
- {Setor Alojamento e alimentação} → {Serviços e vendedores do comércio}: confiança 83,0 %, lift 2,7.
- {Setor Agropecuária} → {Agropecuários e pesca}: confiança 75,9 %, lift 17,1.

## Validação

- Totais da base iguais ao boletim oficial do MTE: 2.262.888 admissões, 2.204.320 desligamentos e salário médio de admissão de R$ 2.419,22 (boletim: R$ 2.419,23) — recalculados pelo próprio `validacao.py`.
- O Apriori encontra exatamente os mesmos 558 conjuntos frequentes que uma enumeração por força bruta.
- As métricas das 178 regras, recalculadas diretamente na base, diferem no máximo 3,6 × 10⁻¹⁵.
- Na amostra de 5 %, 170 das 178 regras se repetem; a confiança difere em média 0,86 p.p.

## Fontes

- Microdados e layout: PDET/MTE, `ftp://ftp.mtps.gov.br/pdet/microdados/NOVO CAGED/`. O arquivo foi obtido pelo espelho em HTTPS `huggingface.co/datasets/alexsandroprado/caged`, com SHA-256 `ab0d3146…ad97`.
- Salário mínimo de 2026: Decreto nº 12.797, de 23/12/2025.
- Regra de salário do MTE (0,3 a 150 SM, sem intermitentes): notas dos sumários executivos do Novo CAGED.
