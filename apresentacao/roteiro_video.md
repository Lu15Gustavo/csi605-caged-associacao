# Roteiro do vídeo — Grupo 14 (CSI605 · Projeto Prático II)

**Tema:** regras de associação (Apriori) no Novo CAGED, julho/2026
**Duração-alvo:** ~16 min no total (≈ 8 min por pessoa)
**Formato:** duas gravações independentes que depois são unidas. Cada pessoa grava a tela (slides + VS Code/terminal) com a própria voz e, se possível, a webcam no canto.

O enunciado exige que o grupo mostre **o código, o seu funcionamento, as características da base e os resultados**, e que **todos os membros apresentem**. A divisão abaixo garante que cada pessoa apareça falando e que as quatro coisas estejam no vídeo.

| Parte | Quem | Slides | Demonstração ao vivo | Tempo |
|---|---|---|---|---|
| 1 — Problema, base e pré-processamento | Luís Gustavo | 1 a 6 e 8 | `config.py`, `preprocessamento.py`, `apriori.py` + rodar `main.py --amostra` | ~8 min |
| 2 — Resultados, validação e decisão | Eduardo | 7 e 9 a 17 | rodar `main.py` na base completa, abrir `regras.xlsx`, rodar `validacao.py` | ~8 min |

> Os nomes podem ser trocados; o importante é que a Parte 1 termine no slide 8 (pulando o 7) e a Parte 2 comece no slide 7. Na edição isso fica natural: a Parte 2 abre com o perfil da base e vai direto aos resultados.

---

## Preparação (os dois)

- [ ] `git pull` do repositório e `pip install -r requirements.txt`.
- [ ] Extrair a base: `7z x dados/CAGEDMOV202607.7z -odados` (gera `dados/CAGEDMOV202607.txt`).
- [ ] No PowerShell: `$env:PYTHONIOENCODING='utf-8'` antes de rodar os scripts.
- [ ] Abrir `apresentacao/Grupo14_CAGED_Associacao.pptx` em tela cheia e o VS Code com a pasta do projeto.
- [ ] Fonte do terminal/VS Code grande (zoom 150 %) para ficar legível no vídeo.
- [ ] Gravar em 1080p (OBS, Xbox Game Bar `Win+Alt+R` ou PowerPoint › Gravar).
- [ ] Fechar notificações (Discord, WhatsApp etc.).

---

## PARTE 1 — Luís Gustavo (slides 1–6, 8 + código)

### 1. Abertura — slide 1 (≈ 30 s)
> "Olá, professor Fernando. Somos o Grupo 14 de Sistemas de Apoio à Decisão: eu sou o Luís Gustavo e meu colega é o Eduardo Gandra. Nossa tarefa é **associação**, na base do **Novo CAGED**. Em resumo: transformamos 2.076.816 admissões de julho de 2026 em transações e encontramos 178 regras de associação. Eu vou apresentar o problema, a base, o pré-processamento e o código; o Eduardo apresenta os resultados e a validação."

### 2. O problema — slide 2 (≈ 45 s)
> "A pergunta do grupo 14 é: quais combinações de **ocupação, escolaridade, setor econômico e faixa salarial** aparecem juntas nas contratações com carteira assinada, e com que confiança?
> Cada admissão vira uma **transação com 4 itens**, um de cada atributo. Isso serve para políticas de qualificação, para empresas terem referência de salário de entrada e para orientação de carreira."

### 3. A base — slide 3 (≈ 1 min)
> "Usamos os microdados de movimentação do Novo CAGED de julho de 2026: **4.467.208 linhas e 28 atributos**, 2.262.888 admissões e 2.204.320 desligamentos. O arquivo original do MTE tem 55 MB compactado e 466 MB em texto, e está no repositório, junto com o layout oficial que usamos como dicionário.
> Para garantir que lemos a base certa, conferimos com o boletim oficial do MTE: admissões e desligamentos batem exatamente, e o salário médio de admissão deu R$ 2.419,22 contra R$ 2.419,23 do boletim."

### 4. Seleção de atributos — slide 4 (≈ 45 s)
> "Dos 28 atributos, **4 viram itens** — ocupação, escolaridade, seção da CNAE e salário — e **4 são de controle**, usados só na limpeza: tipo de movimentação, categoria, indicador de aprendiz e horas contratuais. Os outros 20 foram descartados: geografia e perfil pessoal estão fora do problema, e o resto é redundante ou constante."

### 5. Limpeza — slide 5 (≈ 1 min)
> "Ficamos só com admissões, porque o salário de admissão mostra o que o mercado paga hoje. Depois aplicamos a mesma regra do MTE para ruído: salário entre 0,3 e 150 salários mínimos e sem intermitentes — havia salário zero e até R$ 3,9 milhões. Tiramos aprendizes e jornadas de até 30 horas, porque o salário proporcional não é comparável, e os códigos 'não identificado'. Sobram **2.076.816 admissões, 91,8 %**, sem nenhum valor faltante."

### 6. Transformação e normalização — slide 6 (≈ 1 min)
> "O enunciado pede normalização. O salário foi **dividido pelo salário mínimo de 2026, R$ 1.621**, e discretizado nas faixas do MTE: até 1, 1 a 1,5, 1,5 a 2, 2 a 3 e mais de 3 SM. Não usamos min-max porque o Apriori trabalha com presença e ausência de itens. A CBO foi agregada nos 10 grandes grupos, a escolaridade em 7 níveis e o setor nas 21 seções da CNAE: **43 itens** no total. Por exemplo, um pedreiro com ensino médio numa construtora ganhando R$ 2.900 vira esta transação de 4 itens."

### 7. Demonstração do código (≈ 2 min) — **trocar para o VS Code**
1. **`codigo/config.py`** — mostrar `SALARIO_MINIMO = 1621`, `SUPORTE_MINIMO = 0.003`, `CONFIANCA_MINIMA = 0.50`, `LIFT_MINIMO = 1.20` e os dicionários `ESCOLARIDADE`, `SETOR`, `OCUPACAO_GG`, `FAIXAS_SM`.
   > "Todos os parâmetros e os dicionários de códigos ficam aqui."
2. **`codigo/preprocessamento.py`** — mostrar `limpar()` (a lista de filtros) e `transformar()` (o `pd.cut` com as faixas e o `cbo.str[0]`), depois `para_transacoes()`.
   > "Aqui está cada filtro do funil, e aqui a matriz one-hot: cada linha tem exatamente 4 itens verdadeiros."
3. **`codigo/apriori.py`** — mostrar, em `apriori()`, os comentários **junção**, **poda** e a função `_contar`; depois `gerar_regras()` com suporte, confiança, lift e melhoria.
   > "O Apriori foi implementado do zero, sem biblioteca pronta. A junção une conjuntos com o mesmo prefixo; a poda descarta candidatos com subconjunto infrequente, usando a propriedade anti-monótona; e a contagem é um AND das colunas."
4. **Rodar no terminal:**
   ```
   cd codigo
   python main.py --amostra
   ```
   > "Rodando na amostra de 5 % para ser rápido: aparece o funil, o número de candidatos e frequentes por tamanho, e as regras."

### 8. Apriori — slide 8 (≈ 45 s) — **voltar aos slides, pulando o slide 7**
> "Com suporte mínimo de 0,3 %, cerca de 6.200 admissões, confiança mínima de 50 % e lift mínimo de 1,2: 37 itens frequentes, e em k = 2, 3 e 4 o gráfico mostra quantos candidatos a poda deixou e quantos eram realmente frequentes. Na base completa o algoritmo roda em menos de um segundo. Agora o Eduardo apresenta os resultados."

---

## PARTE 2 — Eduardo (slides 7, 9–17 + execução)

### 1. Abertura e características da base — slide 7 (≈ 1 min)
> "Olá, eu sou o Eduardo e vou apresentar os resultados. Antes das regras, o perfil das 2 milhões de admissões: **67 %** têm ensino médio completo, **66 %** entram ganhando de 1 a 1,5 salário mínimo e só 3,9 % acima de 3 SM. Três grandes grupos — serviços e vendas, produção e obras, e administrativo — somam 77 % das vagas. É um mercado de entrada bem concentrado, e isso explica algumas regras."

### 2. Execução na base completa (≈ 1,5 min) — **VS Code / terminal**
```
python main.py
```
> "Agora com a base completa, 4,4 milhões de linhas. O pré-processamento leva alguns segundos e o Apriori menos de 1 segundo: 558 conjuntos frequentes, 178 regras, 94 não redundantes e 12 sobre salário."

Abrir `resultados/base_completa/regras.xlsx` e mostrar rapidamente as abas **Regras principais** (colunas suporte, confiança, lift) e **Funil**.
> "Todas as regras ficam nesta planilha, com suporte, confiança e lift."

### 3. As 178 regras — slide 9 (≈ 1 min)
> "Cada ponto é uma regra. **Suporte** é a fração das admissões com A e C juntos; **confiança** é a probabilidade de C dado A; **lift** mostra quantas vezes A aumenta a chance de C — acima de 1 é associação positiva. A **melhoria** elimina regras redundantes: acrescentar um item ao antecedente precisa aumentar a confiança em pelo menos 2 pontos. Sobram 94 regras principais, com confiança média de 73 %."

### 4. Escolaridade × salário — slide 10 (≈ 1 min)
> "Do fundamental incompleto até o médio completo, de 69 % a 75 % entram na mesma faixa, 1 a 1,5 SM: a escolaridade quase não muda o salário de entrada. Ela só separa a partir do superior. A regra **Pós-graduação → mais de 3 SM** tem confiança de 58,5 % e lift 15,1."

### 5. Salário alto — slide 11 (≈ 1 min)
> "A combinação vale mais que cada fator: profissionais das ciências e artes sozinhos entram acima de 3 SM em 39 % dos casos; com pós-graduação, **69 %, lift 17,8**. Dirigentes sem diploma, 37 %; com superior completo, 59 %. Para faixas intermediárias, construção e transporte pagam acima do piso com mais frequência."

### 6. Setor × ocupação — slide 12 (≈ 45 s)
> "O setor define quem é contratado: agropecuária → trabalhadores agropecuários com 75,9 %, alojamento e alimentação → serviços e vendedores com 83 %, construção → produção e obras com 77 % — e 89,6 % quando o contratado tem até fundamental incompleto."

### 7. Regras de destaque — slide 13 (≈ 30 s)
> "Esta tabela resume as principais regras com o **grau de confiança** de cada uma, como o enunciado pede. A lista completa está na planilha."

### 8. Validação — slide 14 + `validacao.py` (≈ 1 min)
```
python validacao.py
```
> "Conferimos os resultados por quatro caminhos, e o script faz tudo: a base bate com o boletim do MTE; o Apriori encontra exatamente os mesmos 558 conjuntos que uma força bruta; as métricas das 178 regras, recalculadas direto na base, diferem só por arredondamento; e na amostra de 5 %, 170 das 178 regras se repetem, com diferença média de confiança de 0,86 ponto."

### 9. Apoio à decisão — slide 15 (≈ 1 min)
> "Para o **poder público**: o ensino médio é o piso de contratação mas não muda o salário; construção e agropecuária concentram baixa escolaridade e são alvos para qualificação e EJA. Para **empresas e RH**: referência de salário de entrada por setor. Para **trabalhadores e estudantes**: diploma combinado com ocupação qualificada é o que leva a salários altos."

### 10. Conclusões e encerramento — slides 16 e 17 (≈ 45 s)
> "Concluindo: o setor define a ocupação contratada; o salário de entrada é homogêneo até o ensino médio e o salário alto depende de diploma superior com ocupação qualificada; e nosso Apriori, validado contra força bruta, roda em menos de 1 segundo sobre 2 milhões de transações. Como limitações, usamos um único mês, só admissões, e associação não implica causalidade. Como próximos passos, repetir para 12 meses e incluir UF, idade e sexo.
> Resumindo em uma frase: **o setor define quem é contratado; o diploma superior, combinado com uma ocupação qualificada, define quem ganha mais.** Obrigado!"

---

## Edição final

1. Juntar **Parte 1 → Parte 2** (Clipchamp do Windows, CapCut ou `ffmpeg`).
   Com ffmpeg, se os dois vídeos tiverem o mesmo formato:
   ```
   (echo file 'parte1.mp4' & echo file 'parte2.mp4') > lista.txt
   ffmpeg -f concat -safe 0 -i lista.txt -c copy Grupo14_CAGED_Associacao.mp4
   ```
2. Conferir áudio (volume parecido nas duas partes) e cortar silêncios no início/fim.
3. Subir no Google Drive/YouTube (não listado) com permissão de visualização e colocar o link junto com o link do repositório no Moodle.

## Checklist do enunciado (o que o vídeo precisa mostrar)

- [x] Código — Parte 1 (config, pré-processamento, Apriori)
- [x] Funcionamento — Parte 1 (`main.py --amostra`) e Parte 2 (`main.py` completo e `validacao.py`)
- [x] Características da base — slides 3–7
- [x] Pré-processamento, atributos irrelevantes e normalização — slides 4–6
- [x] Resultados com grau de confiança das regras — slides 9–13
- [x] Utilidade para a tomada de decisão — slide 15
- [x] Os dois integrantes apresentam
