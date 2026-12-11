# Demonstração de inferência — baseline de persistência

## Objetivo e status

Esta demonstração permite executar uma inferência reproduzível sem treinar ou promover um modelo supervisionado. Ela aplica a regra do baseline avaliado no projeto:

\[
\widehat{INDE}_{t+1} = INDE_t
\]

O baseline foi mantido como referência porque obteve o menor MAE na validação 2023→2024 (MAE 0,6360). O Random Forest apresentou RMSE marginalmente menor, mas MAE maior (0,6480); Ridge foi inferior nas duas métricas. Portanto, nenhum modelo supervisionado foi promovido.

**Esta demonstração do baseline não é um endpoint, serviço implantado ou aplicação cliente.** Separadamente, o notebook `07_model_registry_didatico.ipynb` foi preparado para registrar o Random Forest no Unity Catalog Model Registry exclusivamente para demonstrar versionamento. Esse registro não representa aprovação produtiva nem substitui o baseline de persistência. A execução do notebook 07 foi confirmada: o modelo `workspace.default.pede_random_forest_didatico`, versão 1, está com status `READY` no Unity Catalog. Run ID: `81d36206ab964350bd1b4b775c261a9c`. [Abrir versão no Catalog Explorer](https://dbc-d3eebb7a-01a1.cloud.databricks.com/explore/data/models/workspace/default/pede_random_forest_didatico/version/1?o=7474643934397091). O registro é exclusivamente didático e não representa aprovação para produção.

## Execução local

Prepare um CSV de teste contendo somente dados fictícios ou sintéticos e a coluna `INDE_atual`. Não use nem publique RA, nomes ou registros individuais reais.

Exemplo de arquivo `data/sample/inference_input.csv`:

```csv
INDE_atual
6.8
7.1
8.0
```

Execute na raiz do repositório:

```powershell
python scripts/predict_persistence.py --input data/sample/inference_input.csv --output data/sample/inference_output.csv
```

A saída contém o número da linha, a estimativa e a identificação do método. A rotina falha se `INDE_atual` estiver ausente ou não puder ser convertido em número. Não faz imputação, clipping ou correção automática.

**Validação funcional:** o script foi testado com um CSV sintético de três linhas, confirmando a geração da saída pelo baseline de persistência. Esse teste é uma verificação funcional local; não representa implantação, execução de endpoint ou avaliação com dados reais.

## Limitações

- A regra apenas replica o INDE atual; não aprende padrões.
- A avaliação reportada é temporal e restrita aos períodos de desenvolvimento.
- A demonstração não acessa PEDE2025 nem a transição 2024→2025.
- O registro didático do Random Forest não altera a decisão do Quality Gate e não deve receber alias `Champion`.
- Qualquer uso real exigiria validação de dados, controles de acesso, avaliação de impacto, revisão humana e aprovação institucional.
