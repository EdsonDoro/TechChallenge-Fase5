# Dicionário de dados e decisões de preparação

## 1. Escopo

Fonte de desenvolvimento: `BASE DE DADOS PEDE - DATATHON.xlsx`, abas PEDE2022, PEDE2023 e PEDE2024. O escopo deste dicionário acompanha exclusivamente os períodos de desenvolvimento; a aba PEDE2025 e a transição 2024→2025 não fazem parte das evidências, contagens ou análises aqui documentadas.

| Ano | Aba | Registros |
|---|---|---:|
| 2022 | PEDE2022 | 860 |
| 2023 | PEDE2023 | 1.014 |
| 2024 | PEDE2024 | 1.156 |

Os totais são registros por aba, não estudantes únicos no período. A unidade proposta para modelagem é a transição estudante-ano: dados de t estimam o INDE do mesmo estudante em t+1. RA serve exclusivamente para pareamento. O holdout 2024→2025 permanece reservado e não é usado para completar este dicionário.

## 2. Dicionário conceitual

As definições seguem a documentação PEDE disponível no projeto. Ausência de coluna não autoriza inferir equivalência com outro indicador.

| Campo | Significado | Uso/decisão inicial |
|---|---|---|
| RA | Identificador do estudante | Chave técnica de pareamento; nunca feature nem saída pública |
| Nome | Nome do estudante | Excluir da modelagem e de artefatos compartilhados |
| INDE | Indicador de desenvolvimento educacional | Alvo futuro; INDE atual pode compor baseline e ser feature candidata |
| IAN | Indicador de adequação do nível de aprendizagem | Feature candidata, respeitando fase e disponibilidade |
| IDA | Indicador de desempenho acadêmico; fases Alfa–10: média de Matemática, Português e Inglês; Fase 11: média das disciplinas registradas | Feature candidata; avaliar redundância com notas componentes |
| IEG | Indicador de engajamento global; pontuação de tarefas dividida pela quantidade de tarefas | Feature candidata |
| IAA | Indicador de autoavaliação; pontuação de respostas dividida pela quantidade de questões | Feature candidata; investigar valores acima de 10 |
| IPS | Indicador psicossocial; média das avaliações comportamental, emocional e social | Feature candidata |
| IPP | Indicador psicopedagógico; média das avaliações pedagógicas | Feature somente onde aplicável |
| IPV | Indicador de ponto de virada; evolução longitudinal acadêmica, de engajamento e emocional | Feature candidata; investigar IPV=10,010 em 2023 |
| ITP | Indicador específico da metodologia da Fase 11 | Não localizado nos cabeçalhos das três abas de desenvolvimento; não substituir por IPP |
| OE | Indicador específico da metodologia da Fase 11 | Não localizado nos cabeçalhos das três abas de desenvolvimento; não substituir por IPV |
| Idade | Idade registrada na fonte | Feature candidata após validar conversão e coerência temporal |
| Fase | Fase/modalidade educacional | Preservar rótulo original; número isolado não representa equivalência entre anos |
| Ano ingresso | Ano de ingresso no programa | Feature candidata após validar consistência |
| Matemática, Português, Inglês | Notas escolares | Features candidatas; ausência não é zero |

### 2.1 Fórmulas documentadas do INDE

- **Fases 0 a 10:** IAN 10%, IDA 20%, IEG 20%, IAA 10%, IPS 10%, IPP 10%, IPV 20%.
- **Fase 11 — Casa Mágica:** IDA 50%, IEG 10%, IAA 10%, IPS 10%, ITP 10%, OE 10%. IAN não compõe essa fórmula.
- **Fase 12 — Universitários:** IAN 10%, IDA 40%, IEG 20%, IAA 10%, IPS 20%.
- **Fase 13 — Formados:** a documentação consultada não permite afirmar uma fórmula; não extrapolar.

Não prever o INDE de um ano usando indicadores daquele mesmo ano: isso reconstruiria a fórmula e causaria vazamento. O desenho usa apenas dados de t para prever o INDE de t+1.

## 3. Evidências do notebook de investigação executado

### 3.1 Seleção e comparação do INDE

A auditoria executada em 2026-12-01 leu somente as abas PEDE2022, PEDE2023 e PEDE2024. A regra operacional atual selecionou INDE 22 (2022), INDE 2023 (2023) e INDE 2024 (2024), respectivamente.

| Aba | Coluna | Preenchidos / registros | Cobertura | Selecionada |
|---|---|---:|---:|---|
| 2022 | INDE 22 | 860 / 860 | 100,00% | Sim |
| 2023 | INDE 2023 | 931 / 1.014 | 91,81% | Sim |
| 2023 | INDE 22 | 600 / 1.014 | 59,17% | Não |
| 2023 | INDE 23 | 0 / 1.014 | 0,00% | Não |
| 2024 | INDE 2024 | 1.054 / 1.156 | 91,18% | Sim |
| 2024 | INDE 22 | 472 / 1.156 | 40,83% | Não |
| 2024 | INDE 23 | 690 / 1.156 | 59,69% | Não |

Comparações pareadas entre colunas da mesma aba:

| Aba | Par | Pares | Iguais | Diferentes | Diferença absoluta média | Correlação |
|---|---|---:|---:|---:|---:|---:|
| 2023 | INDE 2023 × INDE 22 | 570 | 0 | 570 | 0,5670 | 0,6550 |
| 2024 | INDE 2024 × INDE 22 | 445 | 0 | 445 | 0,6919 | 0,5659 |
| 2024 | INDE 2024 × INDE 23 | 678 | 0 | 678 | 0,6360 | 0,6448 |
| 2024 | INDE 22 × INDE 23 | 443 | 0 | 443 | 0,5642 | 0,6189 |

Na aba 2023, INDE 23 está totalmente vazio e não participa de comparações. A coluna selecionada pela regra atual é INDE 2023. Na aba 2024, INDE 2024 é selecionada, embora existam colunas históricas com cobertura parcial.

As colunas selecionadas não são idênticas às colunas históricas nas linhas comparáveis. As correlações são moderadas e não estabelecem equivalência conceitual. A seleção por nome/ano e disponibilidade continua sendo uma regra operacional, não uma confirmação documental de qual campo representa o INDE oficial para cada finalidade. Não reinterpretar os campos históricos como INDE atual ou futuro sem documentação da fonte.

Esta auditoria limita-se às abas PEDE2022, PEDE2023 e PEDE2024. A aba PEDE2025 não integra o escopo deste documento. O relatório não exporta RA ou nomes.
 
### 3.2 Valores fora do intervalo esperado

- 2023: 26 registros de IPV com valor 10,010.
- 2024: 122 registros de IAA com valor 10,002.

Preservar os valores originais até esclarecimento com a fonte. Não aplicar clipping, arredondamento ou substituição silenciosa.

### 3.3 Ausências e Fase 11

A disponibilidade varia por ano, fase e indicador. Não foram encontrados cabeçalhos ITP/OE nas três abas de desenvolvimento. Isso é uma limitação do arquivo analisado; não prova que ITP/OE sejam equivalentes a IPP/IPV. A documentação conceitual da Fase 11 não substitui a evidência de disponibilidade dessas variáveis nos dados de desenvolvimento.

A cobertura de Inglês também é menor e variável. Não preencher ausência com zero.

### 3.4 Auditoria agregada de ausências por fase

Foi adicionada a rotina `scripts/audit_missingness.py`, implementada em `src/missingness_audit.py`. Ela gera `data/processed/missingness_by_phase.csv`, com uma linha por período, rótulo original de fase e variável auditada. O relatório apresenta total de registros, quantidade preenchida, quantidade ausente, percentual ausente e, para cada variável, quantos registros sem INDE atual ainda possuem aquela variável preenchida.

A auditoria cobre somente 2022→2023 e 2023→2024. O holdout 2024→2025 permanece fora do processamento. O arquivo é agregado e não exporta RA ou nomes. A presença de outro indicador em registros sem INDE atual demonstra apenas disponibilidade observada; não determina por si só se a ausência é estrutural, não aplicável ou falha de coleta.

## 4. Regras de preparação propostas

1. Preservar a planilha original sem sobrescrita.
2. Padronizar aliases, mantendo rastreabilidade para a coluna original.
3. Converter números com tratamento explícito de vírgula decimal e datas-seriais Excel conhecidas; não interpretar texto arbitrário como número.
4. Manter ausências como nulas até classificar ausência estrutural, não aplicabilidade e falha de coleta.
5. Não corrigir automaticamente valores acima de 10; investigar antes de qualquer tratamento.
6. Usar RA somente no pareamento e excluir RA/Nome das features.
7. Excluir recomendações, avaliadores, destaques, pedra/conceito e variáveis do ano futuro.
8. Não usar notas ou indicadores do próprio ano-alvo.
9. Preservar a fase original e aplicar a equivalência PEDE de forma explícita; não mapear apenas pelo número.
10. Fazer imputação, codificação e seleção dentro do pipeline, ajustadas somente nos dados de treino.

## 5. Comparabilidade das fases

As análises deste projeto preservam os rótulos originais de fase em cada ano de desenvolvimento. Não há, neste documento, uma tabela de equivalência curricular validada entre 2022, 2023 e 2024. Portanto, não agrupar fases de anos diferentes apenas por semelhança textual ou numérica. Qualquer correspondência futura exige documentação independente e validação antes de ser usada em features, métricas ou interpretação dos resultados.

A correspondência entre 2024 e 2025 não é incluída aqui: o período 2024→2025 está reservado como holdout e não participa da investigação de desenvolvimento.

## 6. Validação e modelagem

- Construir, durante o desenvolvimento, somente as transições 2022→2023 e 2023→2024.
- Manter 2024→2025 fora da preparação, exploração, seleção, ajuste, treino e monitoramento até o congelamento metodológico e autorização explícita para a avaliação final.
- Comparar baseline de persistência (`INDE_futuro_estimado = INDE_atual`) com modelos supervisionados.
- Reportar MAE e RMSE, erro por fase/ano e tamanho da amostra.
- Explicitar a dependência entre observações do mesmo estudante; avaliar agrupamento por RA quando viável, sem usar RA como feature.
- Não alegar generalização ampla com apenas dois períodos de desenvolvimento e um teste.
- Avaliar separadamente fases/modalidades com regras e disponibilidade incompatíveis.

## 7. Pendências antes de congelar a base

- Confirmar a semântica das colunas INDE históricas e atuais.
- Esclarecer IPV=10,010 e IAA=10,002 com a fonte.
- Esclarecer documentalmente a disponibilidade e a aplicabilidade de ITP/OE nas fases de desenvolvimento.
- Classificar ausências por indicador/fase.
- Validar equivalência das fases e comparabilidade dos indicadores.

Até resolver essas pendências, a base serve para exploração e prototipagem controlada, não como conjunto final validado para produção.


## 3.5 Assinaturas conjuntas e matriz descritiva por fase

A rotina `scripts/audit_missingness_patterns.py` agrupa registros por assinatura conjunta de variáveis ausentes. A rotina considera somente colunas efetivamente presentes na base de entrada: uma coluna inexistente não é convertida artificialmente em ausência para todos os registros. A auditoria cobre 2022→2023 e 2023→2024; 2024→2025 permanece reservado.

Resultados observados na execução local:

- **2022→2023:** IPP está ausente em todos os registros de todas as fases observadas. Inglês também está ausente em 100% das fases 0, 1, 2, 6 e 7; nas fases 3, 4 e 5 aparecem dois padrões, com inglês presente na maioria e ausente em uma pequena parcela.
- **2023→2024:** Inglês está ausente em 100% dos registros de ALFA, FASE 1 e FASE 2. As FASES 3, 4, 5 e 6 não apresentam ausência nas variáveis auditadas, exceto ITP e OE, que não estão disponíveis na base de transições. Na FASE 4, três registros têm INDE_atual e IPS ausentes simultaneamente; os outros 64 não apresentam ausência nas variáveis auditadas.
- **2023→2024, FASE 7:** os 11 registros compartilham a mesma assinatura: INDE_atual, IDA, IEG, IPP, IPV, matemática, português e inglês ausentes. IAN, IAA, IPS, idade e ano_ingresso estão presentes.

Essas assinaturas são descritivas. Não demonstram se a ausência é estrutural, não aplicável ou falha de coleta, nem justificam imputação, exclusão de fase ou substituição de indicador.

A rotina `scripts/build_methodology_matrix.py`, implementada em `src/methodology_matrix.py`, gera `data/processed/methodology_matrix_by_phase.csv`. Para cada período e rótulo original de fase, a matriz reúne quantidade de registros, cobertura de INDE_atual, INDE_futuro e do par completo, além das variáveis 100% ausentes, parcialmente preenchidas ou 100% preenchidas. A situação de cobertura do alvo é classificada como `SEM_PARES_INDE`, `COBERTURA_PARCIAL` ou `COBERTURA_COMPLETA`.

A matriz não é uma aprovação automática para modelagem: não confirma a fórmula aplicável a cada fase, a semântica das colunas INDE ou a equivalência entre rótulos de anos diferentes. Em particular, a FASE 7 de 2023→2024 não possui INDE_atual nos 11 registros, portanto não oferece pares completos para avaliar a persistência nessa fase. A decisão sobre seu uso depende de esclarecimento metodológico com a fonte. Nenhuma dessas rotinas analisa o holdout 2024→2025.


## 3.6 Auditoria específica das colunas INDE

A rotina `scripts/audit_inde_columns.py` lê exclusivamente as abas PEDE2022, PEDE2023 e PEDE2024. Ela não abre a aba PEDE2025. São gerados dois relatórios:

- `inde_columns_audit.csv`: lista cada coluna cujo nome contém INDE, com preenchimento, cobertura, valores únicos, mínimo, máximo, média, mediana e desvio-padrão. Também identifica qual coluna seria selecionada pela regra operacional atual.
- `inde_semantics_comparison.csv`: compara, dentro de cada aba, todas as combinações de colunas INDE, usando somente linhas em que ambas possuem valores. Registra pares comparáveis, igualdade exata, diferenças, diferença média, diferença absoluta média e correlação.

A comparação numérica descreve concordância entre colunas, mas não prova equivalência ou diferença conceitual. Correlação alta não demonstra que duas colunas medem o mesmo construto; diferenças numéricas também não explicam por si só qual coluna é o INDE oficial. A confirmação depende da documentação da fonte PEDE.

A auditoria não altera a seleção atual do INDE nem recalcula transições. O resultado deve ser usado para documentar a pendência semântica antes de congelar o alvo. A aba PEDE2025 permanece fora da leitura e da análise.


## 3.7 Auditoria do pareamento longitudinal

A rotina `scripts/audit_transitions.py` verifica, em nível agregado, o pareamento por RA entre 2022→2023 e 2023→2024. Ela reporta registros por aba, RA ausentes e duplicados, identificadores únicos válidos, interseção de estudantes sem duplicidade, colunas INDE selecionadas pela regra operacional, pares com INDE atual/futuro e cobertura de pares completos. Também sinaliza valores de INDE fora do intervalo [0, 10] nos pares completos.

O RA é usado internamente para calcular a interseção, mas não aparece no relatório. Nenhum registro individual é exportado. A rotina lê somente PEDE2022, PEDE2023 e PEDE2024; não abre PEDE2025. Os resultados são um diagnóstico de integridade do pareamento, não uma confirmação da semântica das colunas INDE.
