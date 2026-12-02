# Tech Challenge Fase 5 — Passos Mágicos

Projeto acadêmico da FIAP para análise longitudinal de indicadores educacionais e desenvolvimento de uma solução preditiva responsável.

## Objetivo em investigação

Estimar o INDE do estudante no ano seguinte usando somente informações disponíveis no ano de referência, para apoiar o planejamento de acompanhamento educacional. A definição é uma hipótese de trabalho a ser validada por experimentos e pela avaliação temporal.

## Estrutura atual

- `src/data.py`: leitura, padronização, diagnóstico e pareamento longitudinal.
- `src/phase_audit.py`: auditoria da nomenclatura e cobertura do INDE por fase.
- `src/feature_phase_audit.py`: cobertura e distribuição agregada dos preditores por fase, preservando rótulos originais e separando períodos.
- `src/predictor_eligibility.py`: matriz conservadora de elegibilidade por variável, período e fase.
- `src/missingness_audit.py`: perfil agregado de ausências por período, fase e variável.
- `src/missingness_patterns.py`: assinaturas conjuntas de ausência por fase.
- `src/methodology_matrix.py`: matriz descritiva de cobertura do INDE e disponibilidade das variáveis por fase.
- `src/inde_audit.py`: auditoria das colunas INDE e comparação descritiva entre colunas da mesma aba (2022–2024).
- `src/transition_audit.py`: auditoria agregada do pareamento longitudinal e cobertura do par INDE nos períodos de desenvolvimento.
- `src/student_overlap_audit.py`: mede a sobreposição agregada de estudantes entre treino e validação, sem exportar RA.\n- `src/grouped_modeling.py`: avaliação complementar com grupos de estudantes disjuntos por RA.
- `scripts/prepare_data.py`: execução da preparação e do Quality Gate inicial.
- `scripts/audit_phase_labels.py`: auditoria dos rótulos e cobertura de INDE.
- `scripts/audit_predictors_by_phase.py`: auditoria da cobertura e distribuição dos preditores por fase.
- `scripts/build_predictor_eligibility.py`: geração do resumo de elegibilidade e do detalhe por fase.
- `scripts/audit_missingness.py`: geração do perfil de ausências por fase.
- `scripts/audit_missingness_patterns.py`: geração das assinaturas conjuntas de ausência.
- `scripts/build_methodology_matrix.py`: geração da matriz descritiva por fase.
- `scripts/audit_inde_columns.py`: auditoria das colunas INDE nas abas de desenvolvimento, sem abrir a aba de 2025.
- `scripts/audit_transitions.py`: auditoria do pareamento e cobertura INDE, sem abrir o holdout.
- `scripts/audit_student_overlap.py`: auditoria de sobreposição de estudantes entre as coortes de treino e validação.\n- `scripts/evaluate_group_split.py`: comparação de modelos com separação de estudantes entre treino e validação.
- `tests/`: testes unitários das camadas de dados e auditoria.
- `docs/data_strategy.md`: definição do problema, alvo, preditores e riscos metodológicos.
- `docs/data_dictionary.md`: dicionário conceitual, evidências da auditoria e regras de preparação.
- `notebooks/`: seis notebooks que apresentam o fluxo exploratório, preparação, modelagem, MLflow, Quality Gate e monitoramento.
- `pytest.ini`: configuração para descoberta consistente dos testes.
- `data/README.md`: instruções para armazenar os dados localmente.

## Preparação do ambiente local

Python 3.11 ou superior é recomendado.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Coloque a planilha original em `data/raw/BASE DE DADOS PEDE - DATATHON.xlsx`. O arquivo original não deve ser versionado.

Execute a preparação e as auditorias:

```powershell
python scripts/prepare_data.py
python -m pytest -v
python scripts/audit_phase_labels.py
python scripts/audit_predictors_by_phase.py
python scripts/build_predictor_eligibility.py
python scripts/audit_missingness.py
python scripts/audit_missingness_patterns.py
python scripts/build_methodology_matrix.py
python scripts/audit_inde_columns.py
python scripts/audit_transitions.py
python scripts/audit_student_overlap.py\npython scripts/evaluate_group_split.py
```

Os relatórios são agregados, não incluem RA ou nomes e excluem 2024 → 2025, reservado como teste temporal final. A matriz classifica apenas a cobertura observada do par INDE e a disponibilidade das variáveis; não confirma equivalência entre fases, aplicabilidade dos indicadores ou semântica das colunas INDE.

## Estratégia inicial de avaliação

A unidade analítica é uma transição estudante-ano. O RA é usado somente para relacionar registros entre anos e nunca como preditor. As features vêm exclusivamente do ano anterior; o alvo é o INDE do ano seguinte. O plano é reservar 2024 → 2025 como teste temporal final e comparar modelos com um baseline de persistência (INDE atual).

## Privacidade e uso responsável

Os dados de origem contêm informações de estudantes. Não publique a planilha, nomes, RA, registros individuais ou saídas que permitam reidentificação. A previsão é apoio à análise e não deve ser usada como diagnóstico ou decisão automática sobre estudantes.

## Fluxo dos notebooks

Consulte `notebooks/README.md` e execute os notebooks de 01 a 06, na ordem proposta. Eles importam as funções de `src/` e não devem duplicar regras de negócio. Os notebooks de modelagem, MLflow, Quality Gate e monitoramento são estruturas iniciais: métricas e decisões só devem ser consideradas válidas depois da execução com os dados locais e revisão dos resultados.

## Próximas etapas

1. Confirmar a semântica das colunas INDE e classificar a natureza das ausências.
2. Avaliar a comparabilidade metodológica das fases sem inferir equivalências apenas pelos rótulos.
3. Refinar a estratégia de validação e os candidatos no notebook 03.
4. Registrar experimentos reproduzíveis no MLflow.
5. Definir limites justificados para Quality Gate, inferência e monitoramento.


## Avaliação agrupada complementar

Para executar a validação cruzada por estudante (cinco folds), depois de preparar a base local:

```bash
./.venv/Scripts/python.exe scripts/evaluate_group_kfold.py
```

O relatório agregado e por fold será salvo em `data/processed/group_kfold_model_metrics.csv`. A rotina usa apenas 2022→2023 e 2023→2024; 2024→2025 continua reservado.


## Experimento de correção histórica

Para comparar persistência com correção pela média/mediana da variação histórica do INDE:

```bash
./.venv/Scripts/python.exe scripts/evaluate_delta_adjustments.py
```

Os relatórios temporal e Group K-Fold serão salvos em `data/processed/`. O experimento usa somente 2022→2023 e 2023→2024; 2024→2025 permanece reservado.
