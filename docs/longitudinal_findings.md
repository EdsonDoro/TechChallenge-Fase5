# Achados da investigação longitudinal (2022→2024)

## 1. Escopo e proteção temporal

Esta etapa utiliza exclusivamente as transições 2022→2023 e 2023→2024. A aba PEDE2025 não foi carregada. A avaliação 2024→2025 permanece reservada e não pode orientar decisões de variáveis, modelos ou critérios.

Os relatórios exportados são agregados. RA é usado apenas para pareamento interno; nenhum identificador ou registro individual deve ser versionado.

## 2. Comparação preditiva atual

Na validação temporal 2023→2024, com 678 registros avaliáveis e treino em 2022→2023:

| Método | MAE | RMSE |
|---|---:|---:|
| Persistência (INDE atual) | **0,636002** | 0,821002 |
| Ridge | 0,796140 | 1,010394 |
| Random Forest completa | 0,647991 | **0,819579** |

A persistência mantém o menor MAE. A Random Forest reduz o RMSE em pequena magnitude, mas não supera o critério principal, MAE. O Ridge apresenta desempenho inferior nas duas métricas.

Na comparação restrita, a Random Forest obteve MAE 0,670862 e Ridge 0,656199, ambos acima do baseline. Portanto, nenhum modelo supervisionado é promovido nesta etapa.

A diferença pequena de RMSE entre persistência e Random Forest não deve ser apresentada isoladamente como ganho geral. O resultado é limitado aos períodos e à definição operacional de INDE usados nesta investigação.

## 3. Diagnóstico de erro por fase de origem

| Fase de origem | n | MAE baseline | MAE Random Forest |
|---|---:|---:|---:|
| ALFA | 174 | 0,6812 | **0,6334** |
| FASE 1 | 138 | **0,5688** | 0,5817 |
| FASE 2 | 153 | 0,6294 | **0,6195** |
| FASE 3 | 94 | **0,5630** | 0,5727 |
| FASE 4 | 64 | **0,7043** | 0,8861 |
| FASE 5 | 41 | **0,7240** | 0,7747 |
| FASE 6 | 14 | **0,7285** | 0,8407 |

A Random Forest apresenta MAE menor somente em ALFA e FASE 2. Nas FASES 4, 5 e 6, seu erro é maior que o baseline; a amostra da FASE 6 é especialmente pequena (14 registros). Não há evidência para afirmar que o modelo seja superior em uma fase de maneira generalizável.

O erro médio assinado também varia entre fases, indicando padrões de superestimação/subestimação. Esse diagnóstico deve ser tratado como exploratório, especialmente nas fases com poucos casos.

## 4. Distribuição dos erros

| Método | Erro médio | Erro mediano | P90 do erro absoluto | P95 do erro absoluto | Máximo absoluto |
|---|---:|---:|---:|---:|---:|
| Persistência | 0,0501 | -0,0098 | 1,3506 | 1,6531 | 3,5164 |
| Random Forest | -0,0200 | -0,1001 | 1,2954 | 1,5612 | 3,1644 |

A Random Forest apresenta caudas de erro absoluto ligeiramente menores nesta amostra, mas mantém MAE pior. Isso reforça a necessidade de reportar mais de uma métrica, sem escolher o modelo com base em uma única estatística.

## 5. Padronização dos códigos de fase: o que ela significa

A rotina preserva os rótulos brutos em `fase_original` e `fase_futura_original`, e cria categorias técnicas em `fase` e `fase_futura`. Códigos como `1A`, `1B` e `1C` são agrupados em `FASE 1`; códigos como `2A` e `2L`, em `FASE 2`; `7A` e `7E`, em `FASE 7`. A auditoria agregada `auditoria_codigos_fase.csv` mantém a rastreabilidade da conversão.

Essa regra é uma normalização sintática do código, não uma validação de equivalência curricular ou pedagógica. Ela não demonstra que uma fase numericamente igual em anos diferentes represente a mesma população, conteúdo ou critério de avaliação. A tabela de correspondência 2024×2025 documentada no dicionário é específica daquela transição e não deve ser generalizada automaticamente para 2022×2023 ou 2023×2024.

As transições observadas mostram progressão, permanência e alguns saltos entre categorias. Sem regra institucional documentada para movimentação, esses casos não devem ser classificados automaticamente como erro, retenção ou avanço irregular.

## 6. Limitações de cobertura que afetam a interpretação

- Na validação 2023→2024, a FASE 7 tem 11 registros no destino, mas nenhum registro de origem com INDE atual disponível na distribuição reportada. Não há pares completos para avaliar a persistência nessa fase.
- A disponibilidade de indicadores varia por fase e ano. Ausência não pode ser interpretada automaticamente como zero ou como falha de coleta.
- A normalização não resolve a ausência de ITP/OE na base nem confirma a aplicabilidade de IPP/IPV nas fases específicas.
- A seleção da coluna INDE por nome/ano e preenchimento continua operacional e provisória; a auditoria de colunas mostrou diferenças entre campos históricos e campos selecionados.
- Fases com amostras pequenas têm métricas instáveis e devem ser apresentadas com o tamanho da amostra.

## 7. Erros por faixa do INDE inicial

A validação 2023→2024 foi segmentada em cinco faixas do INDE inicial. As faixas são descritivas e não representam níveis oficiais de desempenho.

| Faixa do INDE inicial | n | MAE baseline | MAE Random Forest |
|---|---:|---:|---:|
| <6 | 42 | **0,7601** | 0,8320 |
| 6–<7 | 152 | 0,7001 | **0,6925** |
| 7–<8 | 300 | **0,6318** | 0,6484 |
| 8–<9 | 172 | **0,5629** | 0,5744 |
| 9–10 | 12 | 0,5411 | **0,4841** |

O baseline apresenta menor MAE em três das cinco faixas. A Random Forest tem vantagens pequenas em 6–<7 e 9–10; esta última contém somente 12 registros. Na faixa <6, o RF apresenta erro maior. Portanto, a segmentação não sustenta a adoção de um modelo diferente por faixa: seria necessária validação adicional, com amostras adequadas e protocolo definido previamente.

A direção do erro também muda entre faixas e modelos. Isso recomenda monitorar viés por segmento, mas não autoriza correções automáticas ou decisões individuais.

## 8. Diagnóstico de cobertura e pareamento do INDE

A análise pareada considera apenas registros com INDE inicial e final disponíveis simultaneamente. Na transição 2023→2024, os números de pares completos por fase foram: ALFA 174, FASE 1 138, FASE 2 153, FASE 3 94, FASE 4 64, FASE 5 41 e FASE 6 14. A FASE 7 não possui INDE inicial disponível nos 11 registros de origem, portanto não há pares completos para essa fase.

Na transição 2022→2023, a cobertura de IPP foi 0% em todas as fases de origem (total de 570 registros). Esse padrão indica indisponibilidade sistemática do campo nesse recorte, mas, sem documentação da fonte, não permite concluir se o indicador não era aplicável ou se não foi coletado.

Na transição 2023→2024, a FASE 7 de origem (11 registros) não apresenta IDA, IEG, IPP, IPV nem INDE inicial. Na FASE 4, três dos 67 registros não têm IPS nem INDE inicial (cobertura de 95,52%). Esses números devem ser mantidos como diagnóstico de cobertura; não imputar zero nem classificar a causa da ausência sem evidência documental.

A diferença entre a coorte da fase e o número de pares completos é esperada quando algum dos dois valores de INDE está ausente. As médias pareadas e as distribuições não pareadas não devem ser comparadas como se tivessem necessariamente o mesmo denominador.

## 9. Decisões e próximos passos

1. Manter a persistência como referência e não promover Ridge ou Random Forest com os resultados atuais.
2. Solicitar confirmação documental à instituição sobre a semântica das colunas INDE usadas em cada aba.
3. Confirmar o significado dos códigos de fase por ano e a regra de progressão entre fases; manter os códigos originais nos relatórios.
4. Classificar ausências por indicador/fase como estruturais, não aplicáveis ou falhas de coleta, com apoio da documentação da fonte.
5. Aprofundar os erros por faixa do INDE atual e cobertura de atributos apenas nos períodos de desenvolvimento.
6. Congelar alvo, coorte, baseline, features, pipeline e critérios antes de qualquer avaliação final.

Nenhum resultado deste documento utiliza a aba PEDE2025. A avaliação final 2024→2025 depende de autorização explícita após o congelamento metodológico.

## 10. Estabilidade dos indicadores por fase original

A rotina `scripts/analyze_stability.py` também gera `temporal_indicators_by_original_phase.csv`. O relatório resume, por período e rótulo original da fase, o tamanho da coorte, cobertura, média, desvio-padrão, mediana, percentis 10 e 90, mínimo, máximo e quantidade de zeros para cada indicador disponível, além de INDE atual e futuro.

A análise preserva os rótulos brutos de `fase_original`; não agrupa ALFA com FASE 0 nem presume equivalência entre códigos de anos diferentes. Os resultados devem ser interpretados somente dentro de cada rótulo/período. A presença de diferenças entre rótulos não constitui comparação curricular válida.

**Proteção do holdout:** `scripts/prepare_data.py` foi restringido explicitamente às abas PEDE2022, PEDE2023 e PEDE2024. Assim, a preparação usada nesta investigação não carrega PEDE2025 nem constrói a transição 2024→2025. A análise de estabilidade também mantém a partição reservada fora dos cálculos. Arquivos processados antigos que contenham a transição 2024→2025 não devem ser usados nesta etapa; a execução restrita deve regenerar a base de desenvolvimento.

A decomposição por fase é descritiva. Cobertura incompleta altera o conjunto de observações usado em cada estatística; médias calculadas sobre registros preenchidos não representam necessariamente a coorte inteira. Não classificar ausência como estrutural, não aplicável ou falha de coleta sem documentação da fonte. Nenhum relatório exporta RA ou nomes.


## 11. Auditoria direcionada de qualidade dos indicadores

O módulo `src/indicator_quality.py`, executado por `scripts/audit_indicator_anomalies.py`, gera dois relatórios agregados: `indicator_quality_profile.csv` e `indicator_anomalies.csv`. O perfil apresenta cobertura, quantidade e proporção de zeros entre valores preenchidos, média, desvio-padrão, mediana, percentis 10 e 90, mínimo e máximo por período, rótulo original de fase e indicador. A auditoria de anomalias quantifica zeros, valores negativos e valores acima de 10.

A faixa [0, 10] é uma regra de triagem exploratória para indicadores e INDE, não uma afirmação de que todo valor fora dela seja erro. Os valores são preservados; não há clipping, imputação, conversão de zero em ausente ou exclusão automática. A auditoria não determina se zeros são resultados válidos, ausência de avaliação ou convenção de preenchimento. Essa classificação depende de documentação da fonte.

A comparação por fase usa o rótulo original disponível, sem equiparar fases entre anos. Os relatórios não incluem RA ou nomes. A partição 2024→2025 é excluída pela rotina de desenvolvimento e permanece reservada. As estatísticas são descritivas, não testes de hipótese nem evidência causal.
