# Matriz consolidada de experimentos e decisões

## 1. Objetivo

Consolidar as hipóteses avaliadas para estimar o INDE do estudante no ano seguinte, usando somente informações disponíveis no ano de referência. O objetivo é apoiar planejamento e acompanhamento educacional, não produzir diagnóstico ou decisão automática.

## 2. Governança dos dados

- Desenvolvimento restrito às transições 2022→2023 e 2023→2024.
- 2022→2023 é o período de treino nas avaliações temporais; 2023→2024 é a validação temporal.
- Avaliações agrupadas usam somente estudantes elegíveis compartilhados entre esses períodos.
- 2024→2025 permanece reservado como holdout final. Seus valores não foram usados para seleção de variáveis, treinamento, ajuste, diagnóstico exploratório ou escolha de método.
- RA é utilizado exclusivamente para pareamento e agrupamento. Não é preditor nem aparece nos relatórios.
- Dados brutos, RA, nomes e saídas individuais permanecem locais.

## 3. Critério principal

A referência é a persistência: estimar o INDE futuro pelo INDE atual. O MAE é o critério principal de comparação; RMSE é acompanhado como métrica complementar. Todos os métodos devem ser comparados na mesma coorte dentro de cada experimento.

## 4. Matriz de experimentos

### 4.1 Modelos supervisionados — validação temporal

Treino 2022→2023 (570 transições); validação 2023→2024 (678 registros avaliáveis).

| Experimento | MAE | RMSE | Decisão |
|---|---:|---:|---|
| Persistência | **0,6360** | 0,8210 | Manter como referência |
| Ridge completo | 0,7961 | 1,0104 | Não promover |
| Random Forest completo | 0,6480 | **0,8196** | Não promover: MAE pior |
| Random Forest restrito | 0,6709 | 0,8559 | Não promover |
| Ridge restrito | 0,6562 | 0,8440 | Não promover |

O Random Forest completo teve RMSE ligeiramente menor (0,8196 contra 0,8210), mas MAE maior (0,6480 contra 0,6360). Como o critério principal é MAE, não há evidência de superioridade geral sobre a persistência. Estes números refletem a execução mais recente do pipeline longitudinal; diferenças em relação a versões anteriores devem ser rastreadas pela versão do código e dos dados.

### 4.2 Ablação de atributos — validação temporal

| Experimento | MAE | RMSE | Decisão |
|---|---:|---:|---|
| Persistência | **0,636002** | 0,821002 | Referência |
| Random Forest — todos candidatos | 0,646031 | **0,815870** | Não supera MAE |
| Sem INDE atual | 0,655793 | 0,834593 | Não promover |
| Somente INDE atual (RF) | 0,663673 | 0,855907 | Não promover |
| Indicadores | 0,672914 | 0,843240 | Não promover |
| Notas | 0,774785 | 0,956394 | Não promover |
| Contexto | 0,868656 | 1,072431 | Não promover |

O INDE atual concentra a maior parte da importância preditiva observada. A ablação não estabelece causalidade e não aprova automaticamente variáveis.

### 4.3 Avaliação com divisão única por estudante

Divisão agrupada por RA, semente 42 e validação de 20%; 483 estudantes no treino e 87 na validação.

| Método | MAE | RMSE | Decisão |
|---|---:|---:|---|
| Persistência | **0,5835** | **0,7800** | Melhor resultado |
| Random Forest completo | 0,7123 | 0,8808 | Não promover |
| Random Forest restrito | 0,7162 | 0,8922 | Não promover |
| Ridge restrito | 0,7221 | 0,8930 | Não promover |

Essa avaliação mede desempenho em estudantes não vistos durante o ajuste dentro dos períodos de desenvolvimento. É complementar à validação temporal e possui amostra/estimando diferentes.

### 4.4 Validação cruzada agrupada por estudante (Group K-Fold)

434 estudantes compartilhados; cinco folds; cada estudante aparece em validação exatamente uma vez. Métricas agregadas out-of-fold (OOF).

| Método | MAE OOF | RMSE OOF | Decisão |
|---|---:|---:|---|
| Persistência | **0,6255** | **0,8100** | Melhor em todos os folds e no agregado |
| Random Forest completo | 0,6851 | 0,8532 | Não promover |
| Random Forest restrito | 0,6882 | 0,8741 | Não promover |
| Ridge restrito | 0,6783 | 0,8595 | Não promover |

Os resultados OOF são calculados reunindo as previsões dos folds, não pela média simples das métricas por fold.

### 4.5 Correções globais da variação histórica

A correção é estimada como média ou mediana de INDE_futuro − INDE_atual. Não usa fase, RA ou atributos individuais.

**Validação temporal:** estimativa em 2022→2023 e aplicação em 2023→2024 (678 registros avaliados).

| Método | Correção estimada | MAE | RMSE | Decisão |
|---|---:|---:|---:|---|
| Persistência | 0,0000 | **0,6360** | 0,8210 | Manter |
| Correção pela média | -0,0248 | 0,6365 | **0,8199** | Não promove: MAE pior |
| Correção pela mediana | -0,0081 | 0,6361 | 0,8205 | Não promove |

**Group K-Fold:** correções reestimadas dentro do treino de cada fold; 434 previsões OOF.

| Método | MAE OOF | RMSE OOF | Decisão |
|---|---:|---:|---|
| Persistência | **0,6255** | **0,8100** | Manter |
| Correção pela média | 0,6263 | 0,8100 | Não promove |
| Correção pela mediana | 0,6257 | 0,8100 | Não promove |

As correções não trouxeram ganho consistente. Diferenças pequenas não justificam substituir a referência simples.

### 4.6 Modelagem de resíduos

O alvo residual é INDE_futuro − INDE_atual; a previsão final é INDE_atual + delta previsto.

| Método | MAE | RMSE | Decisão |
|---|---:|---:|---|
| Persistência (delta zero) | 0,6360 | 0,8210 | Referência |
| Ridge residual | 0,8796 | 1,0954 | Rejeitar |
| Random Forest residual | 0,6360 | 0,8106 | Não promover: MAE praticamente igual |

O Random Forest residual reduziu RMSE em aproximadamente 1,27%, mas MAE permaneceu praticamente igual à persistência. A melhora isolada de RMSE não sustenta promoção do modelo.

## 5. Conclusão consolidada

Em todas as avaliações, a persistência apresentou o melhor MAE ou desempenho praticamente empatado, enquanto os modelos supervisionados e as correções históricas não mostraram ganho consistente. Na avaliação Group K-Fold, a persistência venceu todos os folds e o agregado.

**Decisão atual:** manter a persistência do INDE como baseline principal e não selecionar um modelo supervisionado ou correção histórica como solução preditiva aprovada.

Essa conclusão é restrita aos dados e períodos de desenvolvimento disponíveis. Não prova que nenhum modelo possa funcionar com novos atributos, maior histórico ou melhor documentação da fonte. Também não autoriza uso operacional automatizado.

## 6. Limitações que permanecem abertas

1. Confirmar documentalmente a semântica das colunas INDE históricas e atuais. A seleção por nome/ano e preenchimento continua provisória.
2. Classificar ausências por indicador e fase como estruturais, não aplicáveis ou falhas de coleta.
3. Esclarecer IPV=10,010 em 2023 e IAA=10,002 em 2024 com a fonte; não corrigir automaticamente.
4. Confirmar a disponibilidade de ITP/OE para a Fase 11; não substituir por IPP/IPV.
5. Validar comparabilidade entre fases e indicadores ao longo do tempo.
6. Registrar a execução/revisão final dos notebooks de apresentação e rastreamento (03 a 06), sem tratar células não executadas como evidência.

## 7. Próxima etapa controlada

Antes de qualquer avaliação final, congelar alvo, preditores, pipeline, baseline, métricas e critérios de interpretação usando apenas os resultados de desenvolvimento. Somente após essa definição e autorização explícita deve ser executada a avaliação única do holdout 2024→2025. Não reutilizar o holdout para corrigir o método depois de observar seus resultados.
