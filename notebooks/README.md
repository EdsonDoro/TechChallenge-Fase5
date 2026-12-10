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
| 6 | `05_quality_gate.ipynb` | Verificação estrutural e elegibilidade para revisão preditiva | Consome base e métricas dos notebooks 03/04 |
| 7 | `06_monitoramento.ipynb` | Cobertura e acompanhamento descritivo | Consome a base longitudinal e previsões agregadas opcionais |

## Preparação e execução local

Execute tudo a partir da raiz do repositório, com o ambiente virtual ativo. A planilha deve estar em:

`data/raw/BASE DE DADOS PEDE - DATATHON.xlsx`

Instale as dependências, incluindo JupyterLab e o kernel IPython:

```powershell
python -m pip install -r requirements.txt
python -m jupyter lab
```

Execute o comando a partir da raiz do projeto. No JupyterLab, selecione o kernel do ambiente virtual e execute os notebooks na ordem acima, de cima para baixo, usando **Restart Kernel and Run All** em cada notebook. Não execute o notebook 04 antes do 03, nem o 05/06 antes da geração da base e das métricas.

Alternativa reproduzível por scripts para preparação e comparação principal:

```bash
python scripts/prepare_data.py --workbook "data/raw/BASE DE DADOS PEDE - DATATHON.xlsx"
python scripts/train_models.py
python -m pytest -v
```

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

## Registro da execução no Databricks

Em 10/12/2026, o responsável pelo projeto confirmou a execução integral dos sete notebooks no workspace Databricks, sem falhas após ajustes de ambiente e configuração.

- A planilha original foi armazenada fora do repositório, no Volume gerenciado `/Volumes/workspace/default/pede_raw/`.
- Foi necessário instalar `openpyxl` no ambiente do notebook com `%pip install openpyxl`.
- Os notebooks executaram as leituras das abas PEDE2022, PEDE2023 e PEDE2024; PEDE2025 não foi carregada no fluxo de desenvolvimento.
- No notebook 04, o experimento MLflow foi configurado com caminho absoluto no Workspace, conforme exigência do Databricks. O experimento recebeu três execuções: `baseline_persistencia`, `ridge` e `random_forest`.
- O notebook 05 informou: “Quality Gate estrutural aprovado; períodos: 570 treino e 692 validação”. Na reexecução após a revisão do critério de promoção, exibiu: “REPROVADO PARA PROMOÇÃO: nenhum candidato superou a persistência em MAE. MAE baseline: 0.6360”. A reprovação refere-se à promoção dos candidatos; o Quality Gate estrutural continua aprovado.
- A avaliação comum dos três modelos usou 678 registros com INDE atual disponível.
- O notebook 06 gerou resumo descritivo para 2022→2023 (570 registros, nenhum alvo ausente, INDE atual disponível em 100%) e 2023→2024 (692 registros, nenhum alvo ausente, INDE atual disponível em aproximadamente 97,98%).
- O notebook 06 foi executado integralmente. Como não havia arquivo de previsões versionadas, informou: “Sem previsões versionadas para monitorar. Nenhum desempenho operacional foi inferido.”
- O monitoramento é demonstrativo/descritivo; não há monitoramento operacional conectado.

### Métricas registradas no MLflow

Valores aproximados apresentados na tabela de validação do workspace:

| Modelo | MAE | RMSE |
|---|---:|---:|
| `baseline_persistencia` | 0,6360 | 0,8210 |
| `random_forest` | 0,6480 | 0,8195 |
| `ridge` | 0,7961 | 1,0104 |

O MAE é a métrica principal. A persistência apresentou o menor MAE e permanece como referência. O Random Forest apresentou RMSE ligeiramente menor, mas não superou a persistência em MAE. Ridge teve desempenho inferior nas duas métricas. Nenhum modelo supervisionado foi promovido.

Os 692 registros da partição de validação não equivalem ao número de observações avaliadas: 678 tinham INDE atual disponível para a comparação comum com o baseline. Os 14 restantes não entraram nessa comparação.

A aprovação estrutural do Quality Gate não deve ser interpretada como aprovação para promoção de modelo. A decisão preditiva continua sendo não promover os modelos supervisionados.

## Situação dos testes automatizados

A última execução local reportada em 10/12/2026 registrou **93 testes aprovados em 21,26 segundos**. Essa contagem corresponde à execução local da suíte completa e não representa uma execução de testes no Databricks.

## Privacidade e reprodutibilidade

A planilha original e os arquivos com registros individuais devem permanecer fora do Git. Os resultados publicados devem ser agregados e não conter RA, nomes ou informações que permitam reidentificação.

Os caminhos locais e do Volume Databricks são configurações de ambiente. Antes de executar os notebooks em outro ambiente, ajuste somente a variável de caminho da planilha para o local apropriado, sem alterar os anos permitidos nem a estratégia temporal.
