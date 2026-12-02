# Revisão dos notebooks — FIAP Tech Challenge Fase 5

Este pacote contém revisões para manter o desenvolvimento estritamente limitado a:
- treino: 2022→2023
- validação: 2023→2024

A aba PEDE2025 não é carregada pelos notebooks de desenvolvimento. O holdout 2024→2025 permanece reservado.

## Arquivos

- `src/data.py`: `load_sheets(..., years=...)` aceita seleção explícita de abas.
- `src/modeling.py`: substitui a partição tripla por `development_partitions`, que retorna somente treino e validação.
- `notebooks/02_investigacao_qualidade.ipynb`: limita auditorias às abas 2022–2024 e remove a inspeção da Fase 11/Casa em 2025.
- `notebooks/02_preparacao_dados.ipynb`: constrói somente as duas transições de desenvolvimento.
- `notebooks/03_modelagem.ipynb`: usa a nova função de partição.
- `notebooks/04_mlflow_experimentos.ipynb`: registra métricas do pipeline comum, incluindo baseline e candidatos.
- `notebooks/05_quality_gate.ipynb`: decide promoção por comparação de MAE com persistência, sem limite arbitrário.
- `notebooks/06_monitoramento.ipynb`: rejeita períodos fora do escopo.

## Aplicação

Copie `src/data.py` e `src/modeling.py` para a pasta `src/` do repositório, substituindo os arquivos existentes. Copie os notebooks para `notebooks/`, substituindo as versões correspondentes.

Preserve os notebooks `*_testado.ipynb` existentes como evidência anterior; não os sobrescreva.

## Validações realizadas nesta revisão

- Compilação sintática dos dois módulos Python.
- Compilação sintática de todas as células de código dos seis notebooks.
- Teste sintético de `development_partitions` e `train_and_evaluate` sem disponibilizar qualquer partição 2024→2025.
- Verificação de que nenhum notebook contém acesso direto a `sheets[2025]` ou `PEDE2025`.

**Ainda pendente:** executar os notebooks no ambiente `.venv` do projeto com a planilha original local. Não foi possível validar a execução real com os dados PEDE, pois a planilha bruta não foi incluída neste pacote.
