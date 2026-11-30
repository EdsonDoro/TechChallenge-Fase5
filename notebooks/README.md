# Notebooks do projeto

Os notebooks documentam o fluxo analítico e importam as funções reutilizáveis de `src/`. A lógica de produção e as regras de validação permanecem nos módulos Python; os notebooks apresentam análises, experimentos e evidências reproduzíveis.

## Ordem de execução

1. `01_analise_exploratoria.ipynb` — perfil das abas, indicadores e dados ausentes.
2. `02_preparacao_dados.ipynb` — construção e validação da base longitudinal.
3. `03_modelagem.ipynb` — baseline e modelos com separação temporal.
4. `04_mlflow_experimentos.ipynb` — rastreamento de parâmetros, métricas e artefatos.
5. `05_quality_gate.ipynb` — critérios explícitos para aceitar ou rejeitar um candidato.
6. `06_monitoramento.ipynb` — acompanhamento de erros e estabilidade entre períodos.

Execute a partir da raiz do repositório, com o ambiente virtual ativo e a planilha PEDE em `data/raw/`. Não exporte nem publique tabelas com RA, nomes ou registros identificáveis.

Os notebooks 03 a 06 serão refinados após a inspeção analítica e a definição dos critérios de avaliação; não se deve interpretar células ainda não executadas como evidência de resultado.
