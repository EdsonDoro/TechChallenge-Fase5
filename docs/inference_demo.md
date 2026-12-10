# Demonstração de inferência — baseline de persistência

## Objetivo e status

Esta demonstração permite executar uma inferência reproduzível sem treinar ou promover um modelo supervisionado. Ela aplica a regra do baseline avaliado no projeto:

\[
\widehat{INDE}_{t+1} = INDE_t
\]

O baseline foi mantido como referência porque obteve o menor MAE na validação 2023→2024 (MAE 0,6360). O Random Forest apresentou RMSE marginalmente menor, mas MAE maior (0,6480); Ridge foi inferior nas duas métricas. Portanto, nenhum modelo supervisionado foi promovido.

**Esta demonstração não é um endpoint, serviço implantado, aplicação cliente ou modelo registrado no MLflow Model Registry.** Ela não representa monitoramento operacional e não autoriza decisões automatizadas sobre estudantes.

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

## Limitações

- A regra apenas replica o INDE atual; não aprende padrões.
- A avaliação reportada é temporal e restrita aos períodos de desenvolvimento.
- A demonstração não acessa PEDE2025 nem a transição 2024→2025.
- A execução local do script ainda precisa ser registrada como evidência pelo responsável pela entrega.
- Qualquer uso real exigiria validação de dados, controles de acesso, avaliação de impacto, revisão humana e aprovação institucional.
