# Estratégia de dados e definição do alvo

## Pergunta de negócio

É possível estimar o INDE de um estudante no ano seguinte usando somente informações disponíveis no ano de referência, para apoiar o planejamento de acompanhamento educacional?

## Unidade analítica

Uma linha representa um estudante identificado pelo RA em uma transição de ano (por exemplo, 2022 → 2023). O RA é usado somente para pareamento e não é uma variável preditora.

## Alvo

`INDE_futuro`: INDE registrado na aba do ano seguinte. As features são extraídas exclusivamente da aba do ano de referência.

A seleção atual prioriza a coluna INDE cujo nome contém o ano da aba e que possui valores preenchidos. A auditoria encontrou colunas históricas com valores diferentes das colunas do ano correspondente. A regra é provisória: confirmar a semântica com a documentação oficial antes de congelar o alvo.

## Preditores candidatos

- Indicadores disponíveis no ano de referência: IAN, IDA, IEG, IAA, IPS, IPP e IPV.
- ITP e OE fazem parte da metodologia específica da Fase 11, mas não foram encontrados como colunas nas quatro abas. Não substituir por IPP ou IPV.
- INDE atual, idade, ano de ingresso e notas de Matemática, Português e Inglês podem ser avaliados como candidatos numéricos. A fase é preservada como variável categórica textual; não convertê-la em uma escala numérica ordinal.
- Campos ausentes permanecem nulos nesta etapa; não preencher com zero.
- Preservar o rótulo original da fase. A codificação numérica simples não resolve as mudanças de estrutura entre anos.

Nome, RA, recomendações, avaliadores, destaques e pedra/conceito são excluídos dos preditores. Variáveis do ano futuro não entram no conjunto de entrada.

## Cuidados metodológicos

- A estrutura das fases mudou em 2025; comparações precisam considerar a tabela de equivalência PEDE 2024 × 2025.
- A Fase 11 (Casa Mágica) tem metodologia própria: ITP e OE substituem IPP e IPV, e IAN não compõe o INDE. A planilha analisada não contém colunas ITP/OE; registrar como limitação da fonte.
- As fórmulas de composição do INDE tornam inadequado prever o INDE de um ano usando indicadores daquele mesmo ano: isso seria reconstrução da fórmula e vazamento.
- A auditoria encontrou IPV=10,010 em 26 registros de 2023 e IAA=10,002 em 122 registros de 2024. Preservar e investigar, sem correção automática.
- A comparação das colunas INDE encontrou diferenças em todos os pares com sobreposição. A escolha do alvo por ano é provisória até confirmação documental.
- Comparar baseline de persistência (INDE atual como previsão do próximo ano) com modelos supervisionados. O script `scripts/evaluate_baseline.py` gera métricas MAE/RMSE por transição e no total, sem ajuste de parâmetros.
- A primeira validação supervisionada usa 2022→2023 para treino e 2023→2024 para validação. Ridge e Random Forest são comparados ao baseline sobre os mesmos registros avaliáveis. Imputação numérica, imputação categórica, escala e one-hot encoding são ajustados dentro do pipeline somente no treino.
- 2024→2025 é separado e permanece intocado durante a seleção de modelos e hiperparâmetros. O script `scripts/train_models.py` não calcula métricas nesse período.
- O diagnóstico exploratório em `scripts/diagnose_models.py` calcula importância por permutação (aumento do MAE ao embaralhar cada variável) e compara MAE/RMSE do Random Forest com o baseline por fase, somente na validação 2023→2024. Importância não implica causalidade; resultados por fase com poucos registros devem ser interpretados com cautela.
- Reservar 2024 → 2025 como teste temporal final, sem ajuste de hiperparâmetros nesse período.
- A análise de estabilidade em `scripts/analyze_stability.py` compara distribuições, ausências, proporções de fase e diferenças padronizadas de médias (SMD) entre treino 2022→2023 e validação 2023→2024. É um diagnóstico descritivo de mudança temporal; não usa o teste 2024→2025 nem deve ser interpretado como evidência causal.
- Explicitar a dependência entre observações do mesmo estudante e, quando viável, fazer análise complementar agrupada por RA. RA nunca entra no modelo.
- Imputação, codificação e seleção devem ser ajustadas dentro do pipeline, somente nos dados de treino.
- A previsão é apoio à análise, não diagnóstico nem decisão automática; requer revisão humana.

## Limitações conhecidas

A disponibilidade varia por fase e ano. Ausência pode significar não aplicabilidade ou falha de coleta. A classificação de missingness deve preceder imputação.

A base longitudinal e os primeiros modelos servem para exploração e prototipagem controlada, não para uso em produção. Permanecem pendentes: confirmação documental das colunas INDE, esclarecimento dos valores acima de 10, ausência de ITP/OE e classificação das ausências por fase.

Consulte também o [Dicionário de dados e decisões de preparação](data_dictionary.md), com definições, evidências e regras operacionais.


## Investigação de ausências e valores extremos

O script `scripts/analyze_missingness_outliers.py` gera três relatórios: ausências por variável/período/fase, limites robustos pelo intervalo interquartil (IQR) e ocorrências que ultrapassam esses limites. Os limites são estimados exclusivamente em 2022→2023 e aplicados tanto ao treino quanto à validação 2023→2024. O teste 2024→2025 não participa dos cálculos.

Ausências são classificadas como `a_investigar`: a contagem isolada não permite distinguir não aplicabilidade estrutural de falha de coleta. Não preencher ausências com zero. Valores extremos e indicadores acima de 10 são reportados, sem remoção, winsorização ou correção automática. Os limites IQR são sinalizadores exploratórios, não regras de validade substantiva.


## Revisão dos candidatos preditores

O script `scripts/audit_features.py` gera cobertura dos candidatos no treino, correlações de Pearson entre variáveis numéricas calculadas exclusivamente em 2022→2023 e experimentos de ablação do Random Forest. A ablação compara o conjunto completo, a retirada do INDE atual, o uso isolado do INDE atual e grupos de indicadores/notas/contexto. O treino é 2022→2023 e a avaliação é 2023→2024; 2024→2025 permanece reservado.

Correlação elevada é sinal de redundância potencial, não justificativa automática para exclusão. A ablação mede contribuição preditiva no período avaliado, não causalidade. A decisão de manter ou retirar variáveis deve considerar desempenho contra o baseline, cobertura, semântica documentada e estabilidade temporal.


## Auditoria da nomenclatura das fases

O script `scripts/audit_phase_labels.py` contabiliza os rótulos originais de fase por transição nos períodos de desenvolvimento 2022→2023 e 2023→2024. Ele não converte rótulos numéricos em categorias textuais nem presume que categorias com nomes parecidos sejam equivalentes. O relatório `phase_labels_by_period.csv` apresenta contagem e percentual de cada rótulo por período.

O dicionário registra uma tabela de correspondência específica entre 2024 e 2025. Essa tabela não pode ser usada para interpretar automaticamente os rótulos observados em 2022→2023 ou 2023→2024. Além disso, 2024→2025 continua reservado como teste temporal final e não participa desta auditoria. Até existir documentação de equivalência para os períodos de desenvolvimento, análises por fase entre esses períodos devem ser tratadas como não comparáveis.


## Auditoria da seleção e semântica das colunas INDE

A rotina `scripts/audit_inde_columns.py` foi executada somente nas abas PEDE2022, PEDE2023 e PEDE2024. Ela identificou INDE 22 como coluna selecionada em 2022, INDE 2023 em 2023 e INDE 2024 em 2024, pela regra operacional baseada no ano presente no nome e em valores numéricos disponíveis.

Na aba 2023, INDE 23 está totalmente vazio; INDE 22 tem 600 valores e INDE 2023 tem 931. Na aba 2024, INDE 22 tem 472 valores, INDE 23 tem 690 e INDE 2024 tem 1.054. Nas comparações pareadas das colunas disponíveis, nenhum par apresentou igualdade exata em todas as linhas comparáveis. As correlações entre colunas históricas e selecionadas variaram aproximadamente de 0,57 a 0,66.

Esses resultados reforçam que não se deve tratar automaticamente as colunas como intercambiáveis. Também não permitem concluir, apenas pela estatística, o significado institucional de cada campo. A escolha continua provisória até confirmação na documentação da fonte PEDE. A auditoria não abriu a aba 2025 e não alterou a definição do alvo.

O processamento da auditoria de ablação de features foi configurado para execução sequencial do Random Forest (`n_jobs=1`) para evitar os avisos de propagação de configuração do scikit-learn/joblib observados nos testes. Essa mudança não altera os dados nem a divisão temporal; as métricas devem ser novamente executadas para confirmar o resultado no ambiente local.


## Critérios de leitura da cobertura dos preditores

A coluna `elegivel` do relatório de cobertura não deve ser interpretada como aprovação metodológica definitiva. A auditoria agora a utiliza de forma estrita: `True` indica ausência de valores faltantes no conjunto de treino; `False` indica que a variável exige análise de missingness antes de ser considerada para um conjunto final de preditores. Variáveis com ausências continuam listadas como candidatas e podem aparecer nos experimentos exploratórios de ablação, mas isso não significa que estejam aprovadas para uso.

Na execução com 570 transições de treino, Inglês tinha 154 valores preenchidos (27,02%) e 416 ausentes (72,98%). Portanto, não deve ser tratado como elegível sem ressalvas. Além da alta ausência, a auditoria anterior identificou ausência estrutural por fase em parte da base. Não imputar automaticamente nem excluir registros sem primeiro classificar a causa da ausência.

## Cobertura do pareamento

A auditoria longitudinal passou a informar também quantos estudantes únicos de cada ano não encontraram correspondência no outro ano e a taxa de pareamento em relação a cada coorte. Essas taxas descrevem a interseção de RAs únicos válidos, não a cobertura de INDE. A cobertura do par INDE é reportada separadamente. Um estudante pode estar pareado entre anos e ainda assim não ter INDE preenchido em uma das duas abas.


## Cobertura e estabilidade descritiva dos preditores por fase

O script `scripts/audit_predictors_by_phase.py` gera `predictor_coverage_by_phase.csv`, com contagem de registros, preenchimento, percentual de ausência e estatísticas descritivas (média, desvio-padrão, mediana e percentis 10 e 90) de cada preditor numérico por rótulo original de fase. Os resultados são calculados separadamente para 2022→2023 e 2023→2024. Não há comparação direta entre fases de períodos diferentes nem inferência de equivalência entre rótulos.

A auditoria inclui variáveis sem valores observados em determinada fase, para tornar explícita a cobertura nula. Os resultados descrevem disponibilidade e distribuição; não demonstram estabilidade metodológica, qualidade de medição ou relação causal. Fases com poucos registros exigem cautela na leitura das estatísticas. O período 2024→2025 é excluído integralmente e não participa da geração do relatório.


## Matriz de elegibilidade dos preditores

O script `scripts/build_predictor_eligibility.py` gera dois relatórios agregados a partir da auditoria de cobertura por fase:

- `predictor_eligibility_summary.csv`: resumo por variável e período, com quantidade de registros, preenchimentos, ausências, cobertura total, fases com cobertura nula ou parcial e menor cobertura observada em uma fase.
- `predictor_eligibility_by_phase.csv`: detalhe por variável, período e rótulo original da fase, incluindo cobertura, classificação do grupo e sinalização de amostras pequenas.

A classificação é deliberadamente conservadora e descritiva:

- `DISPONIVEL_GERAL`: cobertura completa em todos os grupos dos dois períodos de desenvolvimento.
- `DISPONIVEL_COM_RESTRICOES`: existe cobertura, mas há ausência parcial ou total em algum grupo.
- `INDISPONIVEL_NO_PERIODO`: pelo menos um período tem cobertura nula para a variável.
- `INVESTIGAR`: não há registros para a variável em um dos períodos, impedindo a classificação comparável.

Grupos com menos de 15 registros são sinalizados como `PEQUENA`; não são removidos automaticamente. O número 15 é apenas um alerta operacional de tamanho amostral, não um limite estatístico de validade. Os rótulos de fase permanecem separados por período, sem equivalência presumida.

A matriz não aprova conceitualmente uma variável, não identifica a causa das ausências e não determina imputação ou exclusão. A decisão final deve considerar documentação da fonte, aplicabilidade do indicador, estabilidade temporal e desempenho contra o baseline. Os períodos analisados são exclusivamente 2022→2023 e 2023→2024; 2024→2025 permanece reservado como holdout e não é lido pela rotina.


## Experimento com conjunto restrito de preditores

O script `scripts/evaluate_restricted_features.py` compara quatro alternativas na validação temporal 2023→2024: baseline de persistência (INDE atual), Random Forest com todos os candidatos disponíveis no treino, Random Forest com conjunto restrito e Ridge com o mesmo conjunto restrito.

O conjunto restrito inicial é `INDE_atual`, `IAA`, `IAN`, `idade` e `ano_ingresso`. A seleção é uma hipótese experimental baseada na cobertura observada nos dois períodos de desenvolvimento. O INDE atual é mantido por sua relevância preditiva e por permitir comparação direta com a persistência. IPP e Inglês ficam fora por indisponibilidade no treino ou baixa cobertura; outros indicadores e notas com ausências concentradas em grupos de validação não entram nesta primeira versão restrita. A fase também fica fora porque não há equivalência validada entre os rótulos dos períodos.

Todos os métodos são avaliados na mesma coorte de validação com alvo futuro e INDE atual numéricos. O pré-processamento é ajustado dentro do pipeline usando apenas o treino 2022→2023. O relatório registra variáveis, quantidade de preditores, tamanhos das amostras e MAE/RMSE. O resultado é comparativo e exploratório: não transforma a lista restrita em seleção definitiva nem substitui a análise de cobertura, semântica e estabilidade.

O período 2024→2025 permanece exclusivamente reservado como holdout. A rotina o separa para verificar a presença das partições, mas não utiliza seus valores em métricas, seleção, treinamento ou ajuste.


### Resultado observado do experimento restrito

Na execução local reportada, o treino teve 570 transições em 2022→2023. A validação continha 692 linhas, das quais 678 tinham alvo futuro e INDE atual numéricos e foram usadas igualmente por todos os métodos. O holdout 2024→2025 continha 621 linhas e permaneceu reservado.

| Experimento | Preditores | MAE | RMSE |
|---|---:|---:|---:|
| Baseline de persistência | INDE_atual | **0,6360** | 0,8210 |
| Random Forest completo | 13 | 0,6480 | **0,8196** |
| Random Forest restrito | 5 | 0,6709 | 0,8559 |
| Ridge restrito | 5 | 0,6562 | 0,8440 |

O conjunto restrito não superou o baseline em nenhuma das duas métricas. O Random Forest completo apresentou RMSE ligeiramente menor, mas MAE maior que a persistência. Portanto, com o critério principal de MAE e os resultados desta validação, a persistência permanece como referência preferível; não há evidência suficiente para promover os modelos supervisionados como substitutos. A pequena vantagem de RMSE do Random Forest completo deve ser tratada como resultado secundário, não como ganho geral.

Este resultado não autoriza ajuste com base em 2024→2025. Qualquer nova hipótese deve continuar sendo avaliada apenas em 2023→2024, com justificativa metodológica prévia e comparação no mesmo conjunto de estudantes.


## Dependência longitudinal entre observações do mesmo estudante

A validação temporal 2022→2023 (treino) e 2023→2024 (validação) pode conter estudantes presentes nos dois períodos. Isso não caracteriza automaticamente vazamento: para o cenário de uso em que se prevê o próximo INDE de estudantes já acompanhados, o histórico anterior do mesmo estudante é informação legitimamente disponível. Entretanto, essa avaliação não mede diretamente a generalização para estudantes totalmente novos.

O script `scripts/audit_student_overlap.py` mede a interseção de estudantes nas coortes efetivamente elegíveis à avaliação: treino com INDE futuro numérico e validação com INDE atual e futuro numéricos. O relatório apresenta apenas contagens, percentuais de sobreposição e a união de estudantes; nenhum RA ou nome é exportado. A rotina carrega somente as abas 2022, 2023 e 2024. A aba 2025 não é aberta.

A sobreposição deve ser interpretada em relação ao cenário de implantação. Se o objetivo também incluir prever para estudantes nunca vistos no treino, será necessária uma avaliação complementar com separação por grupos de RA, mantendo todos os registros de cada estudante em apenas uma partição. Essa avaliação responde a uma pergunta diferente da validação temporal de continuidade e não deve substituir silenciosamente a avaliação principal. A auditoria de sobreposição, por si só, não altera métricas, modelos ou partições.

## Avaliação complementar com separação por estudante

A validação temporal 2022→2023 para treino e 2023→2024 para validação mede a continuidade da previsão no tempo, mas parte dos estudantes aparece nos dois períodos. Como análise complementar, o script `scripts/evaluate_group_split.py` executa uma divisão agrupada por RA, sem permitir que um mesmo estudante esteja simultaneamente no treino e na validação.

A rotina considera somente as coortes de desenvolvimento 2022→2023 e 2023→2024. Entre os estudantes elegíveis presentes nos dois períodos, uma divisão reprodutível (semente padrão 42) reserva 20% dos grupos para validação. Os estudantes restantes do período 2022→2023 formam o treino; estudantes exclusivos do treino podem ser mantidos no ajuste. A validação é formada apenas pelos estudantes compartilhados sorteados para o grupo de validação. Assim, estudantes exclusivos de 2023→2024 não são usados nessa avaliação complementar.

O RA é utilizado somente para definir os grupos e verificar a disjunção; não é incluído nas variáveis preditoras nem exportado nos resultados. O relatório `group_split_model_metrics.csv` compara baseline de persistência, Random Forest completo, Random Forest restrito e Ridge restrito, informando tamanhos das amostras, quantidade de grupos, semente e proporção de validação. Imputação, codificação e escala são ajustadas exclusivamente no treino.

Esta avaliação responde a uma pergunta diferente da validação temporal principal: como os modelos se comportam em estudantes não vistos durante o ajuste, dentro dos períodos de desenvolvimento disponíveis? Ela não substitui a validação temporal, não representa por si só generalização para qualquer nova turma ou ano e depende da composição da amostra compartilhada. A proporção de validação e a semente devem ser registradas ao interpretar ou reproduzir as métricas.

O período 2024→2025 não participa da seleção dos grupos, do treino, da validação, de métricas ou de decisões. Continua reservado integralmente como holdout temporal final.


## Validação cruzada agrupada por estudante (Group K-Fold)

Além da divisão agrupada única, o script `scripts/evaluate_group_kfold.py` executa validação cruzada com cinco folds por estudante, usando `GroupKFold`. A lista de estudantes compartilhados entre 2022→2023 e 2023→2024 é particionada em cinco grupos. Em cada rodada, os estudantes do fold ficam exclusivamente na validação; suas observações de 2022→2023 não participam do ajuste. Estudantes exclusivos de 2022→2023 podem permanecer no treino.

Cada estudante compartilhado aparece em validação exatamente uma vez ao longo dos folds. A rotina compara baseline de persistência, Random Forest completo, Random Forest restrito e Ridge restrito. Imputação, codificação, escala e ajuste dos modelos são refeitos dentro de cada fold, usando somente o respectivo treino.

O relatório `group_kfold_model_metrics.csv` contém métricas por fold e uma linha `oof_agregado` por método. As métricas agregadas são calculadas reunindo todas as previsões out-of-fold, não pela média simples dos resultados dos folds. O arquivo contém somente contagens e métricas agregadas, sem RA ou nomes.

A avaliação usa exclusivamente 2022→2023 e 2023→2024. Não substitui a validação temporal principal e não representa uma avaliação em ano futuro. O período 2024→2025 permanece reservado e não participa da formação dos grupos, do ajuste ou das métricas.


### Resultado observado da validação Group K-Fold

Execução exploratória com cinco folds e 434 estudantes compartilhados, cada um presente em validação exatamente uma vez:

| Método | MAE OOF | RMSE OOF |
|---|---:|---:|
| Baseline de persistência | **0,6255** | **0,8100** |
| Random Forest completo | 0,6851 | 0,8532 |
| Random Forest restrito | 0,6882 | 0,8741 |
| Ridge restrito | 0,6783 | 0,8595 |

O baseline apresentou menor MAE e RMSE em todos os cinco folds e no agregado out-of-fold. Os três modelos supervisionados não superaram a persistência nesta avaliação complementar. Esse resultado reforça a decisão de manter a persistência como referência, sem promover um modelo supervisionado.

O MAE/RMSE agregados não devem ser comparados como se fossem a mesma amostra da validação temporal ou da divisão agrupada única: o Group K-Fold avalia 434 estudantes compartilhados, enquanto a avaliação temporal e a divisão única têm coortes e estimandos diferentes. A validação agrupada mede desempenho em estudantes não vistos no ajuste, dentro dos dois períodos de desenvolvimento; não demonstra generalização para anos futuros. O holdout 2024→2025 permanece reservado.


## Experimento de correção histórica da variação do INDE

O script `scripts/evaluate_delta_adjustments.py` compara a persistência com duas correções globais simples: média e mediana da variação histórica do INDE (`INDE_futuro - INDE_atual`). As correções não usam fase, RA ou outros atributos individuais.

Na avaliação temporal, média e mediana são estimadas exclusivamente nas transições 2022→2023 e aplicadas ao INDE atual da validação 2023→2024. A comparação usa somente registros com INDE atual e futuro numéricos. O relatório `delta_adjustment_temporal_metrics.csv` registra correção estimada, tamanhos das coortes, MAE e RMSE.

Na avaliação complementar Group K-Fold, os estudantes compartilhados entre os dois períodos são separados em cinco folds. Em cada fold, a média e a mediana são recalculadas somente com a coorte de treino daquele fold (estudantes exclusivos de 2022→2023 e estudantes compartilhados alocados ao treino). A observação do período 2022→2023 de cada estudante validado é excluída do ajuste. O relatório `delta_adjustment_group_kfold_metrics.csv` contém métricas por fold e métricas agregadas out-of-fold.

As correções são hipóteses exploratórias, não modelos aprovados. O critério de comparação principal continua sendo MAE, acompanhado de RMSE. Não se deve escolher uma correção com base em resultados do holdout. Ambas as rotinas descartam explicitamente períodos diferentes dos dois períodos de desenvolvimento; 2024→2025 permanece reservado e não é lido para estimar parâmetros, selecionar métodos ou calcular métricas. Os resultados numéricos consolidados estão documentados na matriz de experimentos. As correções permanecem hipóteses exploratórias e não foram selecionadas como substitutas da persistência.


## Resultados consolidados da investigação preditiva

A matriz completa de experimentos, com métricas e decisões, está em [docs/experiment_matrix.md](experiment_matrix.md). Em síntese, a persistência do INDE atual permaneceu como a melhor referência pelo MAE nas avaliações temporais e agrupadas. Os modelos Ridge, Random Forest completo/restrito, modelos de resíduos e correções globais pela média/mediana não apresentaram ganho consistente que justifique sua promoção.

Na validação temporal 2023→2024, a persistência obteve MAE 0,6360 e RMSE 0,8210. A correção pela média histórica obteve MAE 0,6365 e RMSE 0,8199; a correção pela mediana, MAE 0,6361 e RMSE 0,8205. No Group K-Fold por estudante (434 estudantes, cinco folds), a persistência obteve MAE OOF 0,6255 e RMSE OOF 0,8100, contra MAE 0,6263 da correção pela média e 0,6257 da mediana. Portanto, as correções históricas não foram selecionadas.

A decisão metodológica atual é manter a persistência como baseline principal e não promover um modelo supervisionado. Essa decisão é restrita aos dois períodos de desenvolvimento disponíveis; não demonstra impossibilidade de modelos futuros com dados adicionais ou melhor documentação da fonte. O holdout 2024→2025 continua reservado e não pode ser usado para alterar esta decisão antes da avaliação final autorizada.
