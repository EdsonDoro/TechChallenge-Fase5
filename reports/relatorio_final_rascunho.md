# Relatório final — Datathon Passos Mágicos

<small>Rascunho técnico para revisão e conversão posterior em PDF. Não substitui a apresentação final nem as evidências de execução exigidas.</small>

## 1. Problema e objetivo

O projeto investiga a possibilidade de estimar o INDE do próximo período a partir de informações disponíveis no período atual. A proposta é exploratória e deve ser entendida como apoio à análise, nunca como mecanismo de decisão automática sobre estudantes.

## 2. Dados e preparação

A etapa de desenvolvimento utilizou exclusivamente as abas PEDE2022, PEDE2023 e PEDE2024. O pareamento longitudinal utiliza RA apenas como chave técnica, sem incluí-lo nas variáveis preditoras ou nas saídas públicas. Nomes e identificadores não devem ser publicados.

As transições de desenvolvimento são 2022→2023 (treino) e 2023→2024 (validação). A transição 2024→2025 permanece reservada como holdout final e não foi utilizada na investigação, seleção ou avaliação reportada.

A investigação identificou questões que limitam a interpretação: diferenças entre colunas históricas de INDE, ausências variáveis por fase e indicador, valores acima de 10 em indicadores e falta de confirmação documental de comparabilidade entre algumas fases. Valores ausentes não foram convertidos automaticamente em zero e valores acima de 10 não foram corrigidos silenciosamente.

## 3. Estratégia de avaliação

A avaliação compara um baseline de persistência, Ridge e Random Forest na mesma coorte de validação. O baseline estima o INDE futuro replicando o INDE atual. A métrica principal para a decisão foi MAE; RMSE foi reportado como métrica complementar.

## 4. Resultados

| Método | MAE | RMSE | Registros avaliados |
|---|---:|---:|---:|
| Persistência | 0,636002 | 0,821002 | 678 |
| Ridge | 0,796140 | 1,010394 | 678 |
| Random Forest | 0,647991 | 0,819579 | 678 |

A partição de validação continha 692 registros; 678 compuseram a comparação comum porque a avaliação do baseline exige INDE atual disponível. Os 14 registros restantes não foram incluídos na coorte comparável.

A persistência obteve o menor MAE. O Random Forest apresentou RMSE marginalmente menor, mas não superou a persistência em MAE. Ridge foi inferior ao baseline nas duas métricas. Assim, a decisão para uso preditivo/produção é não promover modelos supervisionados. Para demonstrar o fluxo de MLOps, o notebook 07 registrou a versão 1 do Random Forest no Unity Catalog Model Registry. O status foi confirmado como `READY`; o registro é exclusivamente didático e não altera a decisão de não promover modelos supervisionados.

## 5. MLflow e Quality Gate

Os experimentos de baseline, Ridge e Random Forest foram registrados no MLflow com métricas e parâmetros agregados. O Quality Gate estrutural foi executado e aprovou a consistência dos períodos e artefatos verificados. A etapa de promoção, entretanto, reprovou os candidatos porque nenhum superou o MAE da persistência.

A aprovação estrutural não significa promoção de modelo. O notebook 07 foi acrescentado para registrar o artefato Random Forest no Unity Catalog com a tag `didactic_only_not_production`. A versão 1 foi criada e conferida no Catalog Explorer com status `READY`. Modelo: `workspace.default.pede_random_forest_didatico`. Run ID: `81d36206ab964350bd1b4b775c261a9c`. Link: https://dbc-d3eebb7a-01a1.cloud.databricks.com/explore/data/models/workspace/default/pede_random_forest_didatico/version/1?o=7474643934397091. O registro é exclusivamente didático; o modelo não está aprovado para produção, não recebeu alias `Champion` e não possui endpoint.

## 6. Inferência e monitoramento

Foi preparada uma demonstração local do baseline de persistência, identificada explicitamente como referência, não como modelo supervisionado promovido ou endpoint implantado. O notebook de monitoramento não encontrou previsões versionadas e não inferiu desempenho operacional. O plano de monitoramento e governança está documentado como proposta futura, ainda não implantada.

## 7. Limitações e uso responsável

- Apenas dois períodos de desenvolvimento e uma transição de validação estão disponíveis para a conclusão reportada.
- A semântica de algumas colunas INDE requer confirmação da fonte.
- A ausência de indicadores e a comparabilidade entre fases precisam de validação institucional.
- O resultado não demonstra causalidade nem deve orientar decisões individuais.
- O holdout 2024→2025 permanece reservado.
- Não foi comprovada implantação de endpoint ou integração com aplicação cliente.

## 8. Próximos passos

1. Confirmar a semântica dos campos INDE e indicadores com a fonte.
2. Resolver pendências de ausência e comparabilidade das fases.
3. Congelar formalmente metodologia e critérios.
4. Somente após autorização, avaliar o holdout 2024→2025.
5. Caso exista justificativa institucional, planejar implantação, segurança, consumo e monitoramento operacional.
6. Manter revisão humana e governança durante todo o ciclo.

## 9. Evidências

Consultar `docs/evidence_index.txt` para completar os links de repositório, execuções, MLflow, Model Registry, Quality Gate, testes e materiais finais. A versão do modelo didático, o link do Catalog Explorer e o Run ID estão documentados: versão 1 (`READY`), Run ID `81d36206ab964350bd1b4b775c261a9c`.
