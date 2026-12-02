# Notebooks do projeto

Os notebooks documentam o fluxo analítico e importam funções reutilizáveis de `src/`. A lógica de preparação, auditoria e avaliação permanece nos módulos Python e scripts; os notebooks apresentam o fluxo e as evidências sem duplicar regras de negócio.

## Ordem e situação de execução

| Notebook | Finalidade | Situação registrada |
|---|---|---|
| `01_analise_exploratoria.ipynb` | Perfil das abas, indicadores e dados ausentes | Execução reportada |
| `02_investigacao_qualidade.ipynb` | Auditoria de colunas INDE, valores fora da faixa e cobertura por fase | Execução reportada |
| `02_preparacao_dados.ipynb` | Construção e validação da base longitudinal | Confirmar execução final |
| `03_modelagem.ipynb` | Baseline e modelos com separação temporal | Revisar/alinhar com os experimentos consolidados |
| `04_mlflow_experimentos.ipynb` | Rastreamento de parâmetros, métricas e artefatos | Confirmar execução final |
| `05_quality_gate.ipynb` | Critérios explícitos para aceitar ou rejeitar um candidato | Confirmar execução final |
| `06_monitoramento.ipynb` | Acompanhamento de erros e estabilidade entre períodos | Confirmar execução final |

A situação “execução reportada” refere-se ao histórico de execução informado durante o desenvolvimento; não substitui a conferência dos outputs versionados e do ambiente final. Não declarar notebook como executado se suas células não tiverem sido efetivamente executadas sem erro.

## Regras para execução

Execute a partir da raiz do repositório, com o ambiente virtual ativo e a planilha PEDE em `data/raw/`. Não exporte nem publique tabelas com RA, nomes ou registros identificáveis.

O notebook de investigação não corrige nem imputa dados. As decisões sobre aplicabilidade e tratamento de ausências devem ser documentadas antes do treino.

Os experimentos quantitativos consolidados e reproduzíveis estão implementados nos scripts Python descritos em [docs/experiment_matrix.md](../docs/experiment_matrix.md). A persistência do INDE atual permanece como baseline principal; nenhum modelo supervisionado ou correção histórica foi promovido com base nos períodos de desenvolvimento.

## Holdout final

Os notebooks não devem utilizar 2024→2025 para exploração, seleção de atributos, ajuste, treinamento, diagnóstico ou escolha de método. Essa transição permanece reservada para uma avaliação final única, após congelamento da metodologia e autorização explícita.
