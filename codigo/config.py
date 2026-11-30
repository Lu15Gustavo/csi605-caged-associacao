"""
Configurações do trabalho — CSI605 / Projeto Prático II — Grupo 14
Tarefa: ASSOCIAÇÃO | Base: Novo CAGED (MTE) — competência julho/2026
Problema: relações entre ocupações, escolaridade, setores econômicos e faixas salariais.
"""
from pathlib import Path

# ---------------------------------------------------------------- caminhos
RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
RESULTADOS = RAIZ / "resultados"
ARQ_COMPLETO = DADOS / "CAGEDMOV202607.txt"          # extraia o .7z aqui (7-Zip)
ARQ_AMOSTRA = DADOS / "amostra_CAGEDMOV202607_5pct.csv"

# ---------------------------------------------------------------- referências
SALARIO_MINIMO = 1621.00          # Decreto nº 12.797/2025 (vigente em 2026)
SAL_MIN_VALIDO = 0.3              # regra do MTE: desconsidera < 0,3 SM ...
SAL_MAX_VALIDO = 150.0            # ... e > 150 SM (e vínculos intermitentes)
JORNADA_MINIMA = 30               # > 30 h/semana: salário mensal comparável

# ---------------------------------------------------------------- Apriori
SUPORTE_MINIMO = 0.003            # 0,3 % das transações (~6,2 mil admissões)
CONFIANCA_MINIMA = 0.50           # 50 %
LIFT_MINIMO = 1.20                # só regras com dependência positiva relevante

# ---------------------------------------------------------------- colunas usadas
# Atributos-alvo do problema (ocupação, escolaridade, setor, salário) +
# atributos de controle usados apenas na limpeza.
COLUNAS = [
    "saldomovimentação",   # 1 = admissão, -1 = desligamento
    "seção",               # setor econômico (CNAE 2.0)
    "cbo2002ocupação",     # ocupação (CBO 2002)
    "graudeinstrução",     # escolaridade
    "salário",             # salário mensal declarado (R$)
    "horascontratuais",    # jornada semanal
    "categoria",           # 111 = intermitente
    "indicadoraprendiz",   # 1 = aprendiz
]

# ---------------------------------------------------------------- dicionários
# (fonte: "Layout Não-identificado Novo Caged Movimentação.xlsx", MTE/PDET)
ESCOLARIDADE = {
    "1": "Até Fund. incompleto", "2": "Até Fund. incompleto",
    "3": "Até Fund. incompleto", "4": "Até Fund. incompleto",
    "5": "Fund. completo",
    "6": "Médio incompleto",
    "7": "Médio completo",
    "8": "Superior incompleto",
    "9": "Superior completo",
    "10": "Pós-graduação", "11": "Pós-graduação", "80": "Pós-graduação",
}
ORDEM_ESCOLARIDADE = ["Até Fund. incompleto", "Fund. completo", "Médio incompleto",
                      "Médio completo", "Superior incompleto", "Superior completo",
                      "Pós-graduação"]

SETOR = {  # seções da CNAE 2.0
    "A": "Agropecuária", "B": "Ind. extrativas", "C": "Ind. de transformação",
    "D": "Eletricidade e gás", "E": "Água, esgoto e resíduos", "F": "Construção",
    "G": "Comércio", "H": "Transporte e armazenagem", "I": "Alojamento e alimentação",
    "J": "Informação e comunicação", "K": "Financeiro e seguros", "L": "Imobiliárias",
    "M": "Ativ. profissionais e científicas", "N": "Ativ. administrativas",
    "O": "Administração pública", "P": "Educação", "Q": "Saúde e serviços sociais",
    "R": "Artes, cultura e esporte", "S": "Outros serviços", "T": "Serviços domésticos",
    "U": "Organismos internacionais",
}

OCUPACAO_GG = {  # grandes grupos da CBO 2002 (1º dígito do código)
    "0": "Forças armadas e policiais",
    "1": "Dirigentes e gerentes",
    "2": "Profissionais das ciências e artes",
    "3": "Técnicos de nível médio",
    "4": "Serviços administrativos",
    "5": "Serviços e vendedores do comércio",
    "6": "Agropecuários e pesca",
    "7": "Produção, obras e transporte",       # ex.: alimentador de linha, servente, motorista
    "8": "Produção em processos contínuos",    # ex.: açougueiro, operador de máquinas fixas
    "9": "Reparação e manutenção",
}

# Faixas salariais em múltiplos do salário mínimo — mesmos cortes do MTE
# (1; 1,5; 2; 3 SM). As faixas oficiais acima de 3 SM (3-5, 5-10, >10) foram
# agregadas em "Mais de 3 SM": separadas teriam 2,5 %, 1,0 % e 0,3 % das
# admissões e quase nunca atingiriam o suporte mínimo.
FAIXAS_SM = [0, 1.0, 1.5, 2.0, 3.0, float("inf")]
ROTULOS_FAIXA = ["Até 1 SM", ">1 a 1,5 SM", ">1,5 a 2 SM", ">2 a 3 SM", "Mais de 3 SM"]

# Análise dirigida ao salário (regras cujo consequente é a faixa salarial):
# como 66 % das admissões estão em ">1 a 1,5 SM", as outras faixas raramente
# chegam a 50 % de confiança; usamos limiares próprios, sempre exigindo lift alto.
CONFIANCA_MINIMA_SALARIO = 0.30
LIFT_MINIMO_SALARIO = 1.50

# Poda de redundância (Bayardo et al., 2000): a regra A -> C só é mantida se a
# sua confiança superar em pelo menos MELHORIA_MINIMA a de toda regra A' -> C
# com A' ⊂ A (acrescentar itens ao antecedente tem de acrescentar informação).
MELHORIA_MINIMA = 0.02
