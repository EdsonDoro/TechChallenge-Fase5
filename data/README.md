# Dados do projeto

Coloque a planilha original recebida no Datathon em:

`data/raw/BASE DE DADOS PEDE - DATATHON.xlsx`

O arquivo original contém dados de estudantes e **não deve ser enviado ao GitHub**. O repositório deve conter somente código, documentação e, quando permitido, dados derivados anonimizados/agregados.

A estrutura esperada é:

```
data/
  raw/        # arquivo original, ignorado pelo Git
  processed/  # relatórios e base longitudinal gerados localmente
```

Execute `python scripts/prepare_data.py` para gerar:
- `quality_report.csv`: completude e estatísticas por coluna/ano;
- `integrity_report.csv`: integridade de RA e disponibilidade do INDE;
- `student_year_transitions.csv`: pares de anos consecutivos para modelagem.
