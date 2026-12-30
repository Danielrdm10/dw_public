# dw

ETL em Python que lê registros de ocorrência de um banco PostgreSQL, aplica as regras de classificação e grava as tabelas do mês em um data warehouse.

> Este repositório contém somente código. Não há dados reais, credenciais nem endereços de servidores.

## Como funciona

1. `bases.py` lê procedimentos, ocorrências, envolvidos e armas do mês, descarta situações que não interessam e associa área e município.
2. `microdado.py` monta a tabela detalhada e grava em `bronze.microdado_do`.
3. `base_dp.py` soma os indicadores por área e grava em `bronze.base_dp`.

A cada execução, o mês corrente é apagado e gravado de novo. No dia 1, o mês anterior também é refeito.

`const.py` guarda as conexões e as listas de códigos, e `function.py`, as funções de apoio.

## Uso

```bash
pip install poetry
poetry install --no-root
cp .env.example .env   # preencha com os seus dados
poetry run python main.py
```

O banco do DW precisa ter o schema `bronze` e as tabelas auxiliares `tbls_aux.cod_mun`, `delito_do`, `lista_etit`, `areas` e `cisp_mun`. O repositório não inclui os scripts de criação.
