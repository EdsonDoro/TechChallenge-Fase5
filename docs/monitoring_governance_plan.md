# Plano de monitoramento e governança

## 1. Status atual

O notebook 06 executa uma verificação descritiva de disponibilidade de previsões versionadas. Na execução reportada, não encontrou `predictions.csv` e informou: “Sem previsões versionadas para monitorar. Nenhum desempenho operacional foi inferido.”

Consequentemente, o projeto **não possui monitoramento operacional ativo**. Este documento define controles propostos para uma eventual etapa futura; não afirma que estejam implantados.

## 2. Princípios

1. Não utilizar o sistema para decisões automáticas sobre estudantes.
2. Manter revisão humana e possibilidade de contestação.
3. Não publicar RA, nomes, dados individuais ou previsões identificáveis.
4. Não utilizar identificadores pessoais como variáveis preditoras.
5. Não avaliar o holdout 2024→2025 antes do congelamento metodológico e da autorização explícita.
6. Distinguir métricas de validação histórica de desempenho operacional.
7. Registrar versão de código, dados, critérios e responsável por cada execução.

## 3. Monitoramento proposto

| Dimensão | Indicador/controle | Frequência proposta | Ação diante de alerta |
|---|---|---|---|
| Disponibilidade | Percentual de entradas com INDE_atual válido | A cada lote | Interromper lote com ausências não tratadas e investigar origem |
| Integridade | Tipos, faixa observada, duplicidades e campos obrigatórios | A cada lote | Bloquear processamento e registrar incidente |
| Volume | Quantidade de registros agregada por período/fase | A cada lote | Investigar variações relevantes antes de interpretar resultados |
| Desempenho | MAE e RMSE após disponibilidade do alvo observado | Quando houver rótulo futuro validado | Comparar com baseline e documentar coorte |
| Equidade | Erros agregados por fase, somente quando comparabilidade estiver validada | Em cada avaliação válida | Suspender interpretação de grupos sem cobertura suficiente |
| Rastreabilidade | Hash/versão do código, data, período e configuração | A cada execução | Não aceitar resultado sem metadados |
| Privacidade | Verificação de RA, nomes e campos identificáveis nos artefatos | Antes de compartilhar | Bloquear publicação e remover artefato sensível |

Os limiares de alerta devem ser definidos após validação com a instituição e análise de impacto. Não foram inventados limites numéricos nesta etapa.

## 4. Governança de dados e modelos

- **Dados:** manter a planilha original em ambiente controlado; trabalhar com cópias autorizadas; limitar acesso por função; não versionar arquivos individuais.
- **Identificadores:** RA apenas para pareamento em memória; nunca como feature, log ou saída pública. Nome deve ser excluído.
- **Ausências:** não converter nulos em zero sem justificativa documentada.
- **Valores atípicos:** não corrigir automaticamente valores acima de 10; consultar a fonte.
- **Fases:** não presumir equivalência curricular por semelhança textual ou numérica.
- **Mudanças:** qualquer alteração de alvo, features, pipeline, hiperparâmetros, partições ou critério de promoção exige justificativa, revisão e nova versão.
- **Aprovação:** Quality Gate estrutural não equivale a promoção. A promoção exige superar o baseline no critério definido e revisão explícita.
- **Uso:** resultados são apoio analítico; nenhuma recomendação individual ou decisão educacional deve ser automatizada.

## 5. Incidentes e suspensão

Suspender a execução e preservar logs técnicos não identificáveis quando houver:
- arquivo ou coluna inesperada;
- ausências ou duplicidades que invalidem a inferência;
- vazamento de identificadores;
- mudança não autorizada na origem dos dados;
- degradação relevante frente ao baseline;
- evidência de uso para decisão automatizada não aprovada.

A retomada exige análise da causa, correção documentada e autorização do responsável.

## 6. Pendências para operação real

- Definir responsável institucional e perfis de acesso.
- Aprovar finalidade, base legal, retenção e descarte dos dados.
- Definir limiares de alerta com a instituição.
- Validar comparabilidade temporal e semântica dos indicadores.
- Estabelecer processo de revisão humana e contestação.
- Implementar armazenamento versionado de previsões e resultados observados.
- Validar segurança, disponibilidade e auditoria antes de qualquer implantação.

**Status:** plano documental proposto; não implantado nem conectado a endpoint ou aplicação cliente.
