# Tech Challenge Fase 5 — Passos Mágicos

Projeto acadêmico da FIAP para análise longitudinal de indicadores educacionais e investigação de uma abordagem preditiva responsável.

## Objetivo

Investigar se é possível estimar o INDE do estudante no ano seguinte usando somente informações disponíveis no ano de referência, para apoiar o planejamento de acompanhamento educacional. A solução é exploratória e não deve ser usada como diagnóstico ou decisão automática.

## Estratégia temporal e governança

- Desenvolvimento: 2022→2023 (treino) e 2023→2024 (validação).
- Avaliação final: 2024→2025, reservada e ainda não utilizada.
- RA é usado somente para pareamento e agrupamento; nunca como preditor ou saída.
- Dados brutos, nomes, RA e saídas individuais não devem ser versionados.
- Nenhuma decisão sobre modelo, variável ou hiperparâmetro pode ser baseada no holdout.

## Estrutura do projeto

- `src/`: leitura, preparação, auditorias de qualidade, elegibilidade de preditores e métodos de avaliação.
- `scripts/`: comandos reproduzíveis para preparação, auditorias e experimentos.
- `tests/`: testes unitários das funções e das regras de governança.
- `notebooks/`: fluxo analítico e apresentação dos experimentos.
- `docs/data_dictionary.md`: dicionário, evidências de qualidade e decisões de preparação.
- `docs/data_strategy.md`: definição do problema, alvo, preditores e riscos metodológicos.
- `docs/experiment_matrix.md`: matriz consolidada de experimentos, resultados e decisões.
- `docs/longitudinal_findings.md`: achados recentes de erros por fase, distribuição dos erros e limitações da normalização.
- `data/README.md`: instruções para armazenar os dados localmente.

## Principais conclusões

Os experimentos temporais, a divisão agrupada por estudante, o Group K-Fold e as correções históricas não demonstraram ganho consistente sobre a persistência do INDE atual. A persistência permanece como baseline principal. Os resultados e suas limitações estão consolidados em [Matriz de experimentos e decisões](docs/experiment_matrix.md).

Na validação temporal do Databricks, o baseline apresentou o menor MAE (0,6360). O Random Forest teve MAE 0,6480 e RMSE 0,8196; Ridge foi inferior nas duas métricas. Portanto, nenhum modelo supervisionado foi aprovado para substituir a persistência. Para fins didáticos, foi acrescentado o notebook 07, que registra uma versão do Random Forest no Unity Catalog Model Registry, explicitamente marcada como `didactic_only_not_production`. Esse registro demonstra versionamento, não promoção produtiva.

Essa conclusão é limitada aos dois períodos de desenvolvimento e não significa que nenhuma abordagem futura possa funcionar com dados adicionais, semântica confirmada e maior histórico.

## Validação no Databricks

Em 10/12/2026, conforme execução reportada e resultados apresentados no workspace Databricks, os sete notebooks originais (01 a 06) foram executados sem falhas após os ajustes de ambiente e configuração descritos em [notebooks/README.md](notebooks/README.md). O notebook 07 foi executado no Databricks e a versão 1 do modelo didático foi confirmada como `READY` no Unity Catalog Model Registry.

Resultados observados:

- Quality Gate estrutural: aprovado; partição com 570 registros de treino (2022→2023) e 692 de validação (2023→2024).
- Avaliação comum dos modelos: 678 registros com INDE atual disponível, usados para comparar baseline e candidatos.
- MLflow: experimento criado e três execuções registradas (baseline_persistencia, ridge e random_forest).
- Monitoramento descritivo: duas transições, sem alvos ausentes; disponibilidade do INDE atual de 100% em 2022→2023 e aproximadamente 97,98% em 2023→2024. O notebook 06 foi executado sem previsões versionadas e informou que nenhum desempenho operacional foi inferido.
- Monitoramento operacional conectado: não implementado.
- Registro/versionamento didático: confirmado no notebook 07; versão 1 do modelo `workspace.default.pede_random_forest_didatico` com status `READY` no Unity Catalog. Registro exclusivamente didático, sem aprovação para produção.
- Quality Gate estrutural aprovado não equivale à aprovação para promoção produtiva. O Random Forest foi registrado apenas para demonstrar o fluxo de MLflow/Unity Catalog.

Métricas exibidas na tabela do MLflow (validação; valores arredondados):

| Modelo | MAE | RMSE |
|---|---:|---:|
| baseline_persistencia | 0,6360 | 0,8210 |
| random_forest | 0,6480 | 0,8196 |
| ridge | 0,7961 | 1,0104 |

O baseline tem o menor MAE, métrica principal definida no projeto. O Random Forest tem RMSE marginalmente menor, mas não supera o baseline em MAE. A decisão registrada é manter a persistência como referência e não aprovar modelos supervisionados para produção. O Random Forest poderá ser registrado apenas como artefato didático, sem alias `Champion` ou endpoint.

Na reexecução final do notebook 05, o Quality Gate exibiu: “REPROVADO PARA PROMOÇÃO: nenhum candidato superou a persistência em MAE. MAE baseline: 0.6360”. O resultado confirma a decisão de não promover candidatos; a reprovação é do critério de promoção, não da execução do notebook nem da integridade estrutural.

A diferença entre os 692 registros da partição de validação e os 678 efetivamente avaliados decorre da exigência de INDE atual disponível para a comparação comum com o baseline: 14 registros não integram essa avaliação comparável.

A validação no Databricks não utilizou a aba PEDE2025. O período 2024→2025 permanece reservado para avaliação final futura, após congelamento metodológico e autorização explícita.

## Preparação do ambiente local

Python 3.11 ou superior é recomendado.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Coloque a planilha original em `data/raw/BASE DE DADOS PEDE - DATATHON.xlsx`. O arquivo original não deve ser versionado.

## Execução dos testes

No ambiente local configurado:

```powershell
$python = ".\.venv\Scripts\python.exe"
$arquivos = @(
    (Get-ChildItem "src" -Filter "*.py" -Recurse).FullName
    (Get-ChildItem "scripts" -Filter "*.py" -Recurse).FullName
)
foreach ($arquivo in $arquivos) {
    & $python -m py_compile $arquivo
    if ($LASTEXITCODE -ne 0) { throw "Falha na compilação: $arquivo" }
}
Write-Host "Todos os arquivos Python foram compilados."
& $python -m pytest -v
if ($LASTEXITCODE -ne 0) { throw "A suíte de testes falhou." }
```

Últimas execuções reportadas em 11/12/2026: **93 testes aprovados localmente em 21,26 s** e **93 testes aprovados no terminal Databricks em 24,93 s**. Os testes usam dados sintéticos e verificam, entre outras regras, que alterações no holdout não afetam os resultados dos experimentos de desenvolvimento. As duas execuções são evidências distintas; consulte `docs/evidence_index.txt` para os comandos e respectivos ambientes.

## Execução reproduzível

Com o ambiente virtual ativo e a planilha local em `data/raw/BASE DE DADOS PEDE - DATATHON.xlsx`, execute a preparação e a comparação principal:

```bash
python scripts/prepare_data.py --workbook "data/raw/BASE DE DADOS PEDE - DATATHON.xlsx"
python scripts/train_models.py
python -m pytest -v
```

A preparação carrega somente 2022, 2023 e 2024. O treino usa 2022→2023 e a validação usa 2023→2024. O holdout 2024→2025 permanece reservado e não é utilizado. Os experimentos complementares já realizados estão consolidados em [docs/experiment_matrix.md](docs/experiment_matrix.md); não é necessário repetir todas as auditorias exploratórias para reproduzir a conclusão principal.

## Notebooks

Consulte [notebooks/README.md](notebooks/README.md) para a sequência, dependências e instruções. O fluxo agora contém oito notebooks: os sete originais (01 a 06, com duas etapas identificadas como 02) e o notebook adicional 07, dedicado ao registro didático do Random Forest no Unity Catalog Model Registry.

## Relatórios consolidados

Os relatórios agregados da investigação estão organizados em `reports/`:

- [Decomposição da variação do IPS](reports/ips_decomposition.md): separa a variação observada entre efeito de composição e variação dentro das fases sintaticamente comparáveis.
- [Investigação da origem da mudança do IPS](reports/ips_origin_investigation.md): apresenta cobertura, distribuição, estatísticas por fase e análise pareada.
- [Resultados longitudinais em CSV](reports/longitudinal/): tabelas agregadas de cobertura, transições, distribuição do INDE, métricas e erros dos modelos.

Os relatórios usam somente PEDE2022, PEDE2023 e PEDE2024. O RA é utilizado apenas em memória para pareamento e não deve aparecer nos arquivos publicados. Agrupamentos de fase são sintáticos e não comprovam equivalência curricular. As análises são descritivas e não demonstram causalidade nem confirmam, por si só, mudanças na fórmula ou escala do IPS.

## Pendências metodológicas

1. Confirmar documentalmente a semântica das colunas INDE históricas e atuais.
2. Classificar as ausências por indicador e fase.
3. Esclarecer valores de indicadores acima de 10 com a fonte.
4. Confirmar a disponibilidade de ITP/OE para a Fase 11.
5. Validar a comparabilidade das fases ao longo do tempo.
6. Congelar alvo, preditores, pipeline, baseline e critérios antes de autorizar a avaliação final.

## Privacidade e uso responsável

A base de origem contém informações de estudantes. Não publique a planilha, nomes, RA, registros individuais ou saídas que permitam reidentificação. Qualquer resultado deve ser interpretado como apoio à análise, com revisão humana e atenção às limitações de cobertura, semântica e comparabilidade.

## Inferência de referência, monitoramento e entrega

- [Demonstração de inferência](docs/inference_demo.md): execução local do baseline de persistência com entrada sintética. Não é endpoint nem modelo supervisionado promovido.
- [Plano de monitoramento e governança](docs/monitoring_governance_plan.md): controles propostos, status atual e pendências para eventual operação.
- [Rascunho do relatório final](reports/relatorio_final_rascunho.md): consolidação dos resultados e limitações para revisão antes da exportação em PDF.
- [Índice de evidências](docs/evidence_index.txt): campos para inserir links reais do Databricks, MLflow, testes, apresentação e vídeo.

A demonstração de inferência replica o INDE atual como referência e rejeita ausências; não treina modelo, não acessa PEDE2025 e não substitui implantação ou consumo por uma aplicação. O notebook 06 não encontrou previsões versionadas, portanto não existe monitoramento operacional comprovado. O registro didático do Random Forest está confirmado na versão 1 (`READY`), sem promoção, alias `Champion` ou endpoint.
