# Notebooks do projeto

Os notebooks documentam o fluxo analítico e importam as funções reutilizáveis de `src/`. A lógica de produção e as regras de validação permanecem nos módulos Python; os notebooks apresentam análises, experimentos e evidências reproduzíveis.

## Ordem de execução

1. `01_analise_exploratoria.ipynb` — perfil das abas, indicadores e dados ausentes.
2. `02_investigacao_qualidade.ipynb` — auditoria de colunas INDE, valores fora da faixa e cobertura por fase; gera somente relatórios agregados.
3. `02_preparacao_dados.ipynb` — construção e validação da base longitudinal.
4. `03_modelagem.ipynb` — baseline e modelos com separação temporal.
5. `04_mlflow_experimentos.ipynb` — rastreamento de parâmetros, métricas e artefatos.
6. `05_quality_gate.ipynb` — critérios explícitos para aceitar ou rejeitar um candidato.
7. `06_monitoramento.ipynb` — acompanhamento de erros e estabilidade entre períodos.

Execute a partir da raiz do repositório, com o ambiente virtual ativo e a planilha PEDE em `data/raw/`. Não exporte nem publique tabelas com RA, nomes ou registros identificáveis.

O notebook de investigação não corrige nem imputa dados. As decisões sobre aplicabilidade e tratamento de ausências devem ser documentadas antes do treino. Os notebooks 03 a 06 serão refinados após a definição do alvo, das features e dos critérios de avaliação; não se deve interpretar células ainda não executadas como evidência de resultado.
