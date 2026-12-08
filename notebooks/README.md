# Notebooks do projeto

Os notebooks apresentam o fluxo analítico em etapas. A lógica reutilizável permanece em `src/` e nos scripts de `scripts/`; os notebooks consomem essas implementações e não devem criar uma metodologia paralela.

## Ordem oficial

O fluxo contém sete arquivos. A numeração 02 é compartilhada por duas etapas distintas: investigação da qualidade e preparação dos dados. A ordem da tabela abaixo é a ordem de execução recomendada.

| Ordem | Arquivo | Objetivo | Entrada/saída principal |
|---|---|---|---|
| 1 | `01_analise_exploratoria.ipynb` | Perfil, integridade, cobertura e distribuição | Planilha PEDE; tabelas e gráficos agregados |
| 2 | `02_investigacao_qualidade.ipynb` | Auditoria de INDE, valores fora da faixa e ausências por fase | Planilha PEDE; CSVs agregados em `data/processed/` |
| 3 | `02_preparacao_dados.ipynb` | Construção e validação das transições | Gera `data/processed/student_year_transitions.csv` |
| 4 | `03_modelagem.ipynb` | Treino temporal, baseline e candidatos | Gera `model_validation_metrics.csv` |
| 5 | `04_mlflow_experimentos.ipynb` | Registro de métricas agregadas | Usa a mesma avaliação do notebook 03 |
| 6 | `05_quality_gate.ipynb` | Verificação estrutural e decisão de promoção | Consome base e métricas dos notebooks 03/04 |
| 7 | `06_monitoramento.ipynb` | Cobertura e acompanhamento descritivo | Consome a base longitudinal e previsões agregadas opcionais |

## Preparação e execução

Execute tudo a partir da raiz do repositório, com o ambiente virtual ativo. A planilha deve estar em:

`data/raw/BASE DE DADOS PEDE - DATATHON.xlsx`

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Abra o Jupyter a partir da raiz do projeto e execute os notebooks na ordem acima, de cima para baixo, usando **Restart Kernel and Run All** em cada notebook. Não execute o notebook 04 antes do 03, nem o 05/06 antes da geração da base e das métricas.

Alternativa reproduzível por scripts para preparação e comparação principal:

```bash
python scripts/prepare_data.py --workbook "data/raw/BASE DE DADOS PEDE - DATATHON.xlsx"
python scripts/train_models.py
python -m pytest -v
```

Os experimentos complementares já consolidados estão descritos em [docs/experiment_matrix.md](../docs/experiment_matrix.md). Não é necessário repetir as investigações exploratórias de IPS para executar a entrega.

## Regras metodológicas obrigatórias

- Carregar somente PEDE2022, PEDE2023 e PEDE2024 durante desenvolvimento.
- Treino: 2022→2023. Validação: 2023→2024.
- 2024→2025 permanece reservado; não usar para exploração, seleção, ajuste, treino ou monitoramento nesta etapa.
- RA é somente chave técnica de pareamento. Não usar como preditor, não exibir e não exportar em relatórios.
- Não converter ausências em zero, não imputar na exploração e não corrigir valores acima de 10 automaticamente.
- Não tratar códigos de fase parecidos como equivalência curricular.
- Persistência do INDE atual permanece como baseline principal. Os modelos supervisionados não foram promovidos.
- MLflow registra somente parâmetros e métricas agregadas; não registrar linhas individuais, RA ou nomes.
- O notebook de monitoramento é demonstrativo/descritivo; não existe monitoramento operacional conectado.

## Situação de execução

Os sete notebooks da sequência oficial foram executados localmente e concluídos sem erros, conforme validação reportada pelo responsável pelo projeto. Isso inclui análise exploratória, investigação de qualidade, preparação de dados, modelagem, registro de experimentos, Quality Gate e monitoramento.

As execuções não ocorreram necessariamente na mesma rodada: os notebooks 03, 04, 05 e 06 foram executados integralmente na rodada de validação mais recente; os notebooks 01 e 02 já haviam sido executados anteriormente. As saídas salvas documentam essas execuções. A reprodução depende da disponibilidade local da planilha original e do ambiente configurado.

## Privacidade

A planilha original e os arquivos com registros individuais devem permanecer locais e fora do Git. Não publique outputs que contenham RA, nomes ou informações que permitam reidentificação.
