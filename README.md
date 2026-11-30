# Tech Challenge Fase 5 — Passos Mágicos

Projeto acadêmico da FIAP para análise longitudinal de indicadores educacionais e desenvolvimento de uma solução preditiva responsável.

## Objetivo em investigação

Estimar o INDE do estudante no ano seguinte usando somente informações disponíveis no ano de referência, para apoiar o planejamento de acompanhamento educacional. A definição é uma hipótese de trabalho a ser validada por experimentos e pela avaliação temporal.

## Estrutura atual

- `src/data.py`: leitura, padronização, diagnóstico e pareamento longitudinal.
- `scripts/prepare_data.py`: execução da preparação e do Quality Gate inicial.
- `tests/test_data.py`: testes unitários da camada de dados.
- `docs/data_strategy.md`: definição do problema, alvo, preditores e riscos metodológicos.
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

Execute a preparação:

```powershell
python scripts/prepare_data.py
pytest -q
```

A rotina gera relatórios de qualidade e integridade e a base `data/processed/student_year_transitions.csv`. Os arquivos derivados são locais e estão ignorados pelo Git.

## Estratégia inicial de avaliação

A unidade analítica é uma transição estudante-ano. O RA é usado somente para relacionar registros entre anos e nunca como preditor. As features vêm exclusivamente do ano anterior; o alvo é o INDE do ano seguinte. O plano é reservar 2024 → 2025 como teste temporal final e comparar modelos com um baseline de persistência (INDE atual).

## Privacidade e uso responsável

Os dados de origem contêm informações de estudantes. Não publique a planilha, nomes, RA, registros individuais ou saídas que permitam reidentificação. A previsão é apoio à análise e não deve ser usada como diagnóstico ou decisão automática sobre estudantes.

## Próximas etapas

1. Executar e revisar o diagnóstico e os testes.
2. Investigar dados ausentes, domínios e mudanças de metodologia por fase/ano.
3. Implementar baseline e modelos supervisionados com validação temporal.
4. Integrar experimentos e registro de modelos com MLflow.
5. Disponibilizar inferência e monitoramento, documentando limites e governança.
