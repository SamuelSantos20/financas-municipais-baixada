# Financas Municipais da Baixada Fluminense

Pipeline de extracao e analise de dados fiscais dos municipios da Baixada
Fluminense, utilizando a API de Dados Abertos do SICONFI, mantida pela
Secretaria do Tesouro Nacional.

O objetivo do projeto e comparar como os municipios arrecadam e aplicam seus
recursos, criando indicadores de equilibrio orcamentario, investimento,
endividamento, gastos com pessoal e dependencia de transferencias.

## Pergunta de negocio

Quais municipios da Baixada Fluminense apresentam maior saude fiscal e melhor
capacidade de transformar receita publica em investimentos para a populacao?

## Fontes oficiais

- [Documentacao interativa da API SICONFI](https://apidatalake.tesouro.gov.br/docs/siconfi/)
- [Relatorios contabeis e fiscais de estados e municipios](https://www.tesourotransparente.gov.br/temas/contabilidade-e-custos/relatorios-contabeis-e-fiscais-de-estados-df-e-municipios)
- [Portal do SICONFI](https://siconfi.tesouro.gov.br/)

A API e publica, nao exige chave e retorna JSON. O cliente deste repositorio
trata a paginacao e utiliza um intervalo entre requisicoes para respeitar as
orientacoes de consumo do servico.

## Estrutura

```text
financas-municipais-baixada/
|-- config/
|   `-- municipios.csv
|-- data/
|   |-- processed/
|   `-- raw/
|-- scripts/
|   |-- extrair_dca.py
|   `-- extrair_rreo.py
|-- src/
|   `-- siconfi_api.py
|-- .gitignore
|-- README.md
`-- requirements.txt
```

## Bases utilizadas

### DCA - Declaracao de Contas Anuais

Base anual recomendada para iniciar a analise.

| Anexo | Conteudo |
| --- | --- |
| DCA-Anexo I-AB | Balanco Patrimonial |
| DCA-Anexo I-C | Receitas Orcamentarias |
| DCA-Anexo I-D | Despesas por categoria economica |
| DCA-Anexo I-E | Despesas por funcao |
| DCA-Anexo I-F | Restos a pagar por categoria |
| DCA-Anexo I-G | Restos a pagar por funcao |
| DCA-Anexo I-HI | Variacoes Patrimoniais |

### RREO - Relatorio Resumido da Execucao Orcamentaria

Base bimestral que permite acompanhar a execucao do orcamento, a Receita
Corrente Liquida, os resultados fiscais e os gastos por funcao.

## Como executar

### 1. Criar o ambiente virtual

```bash
python -m venv .venv
```

No Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 2. Instalar as dependencias

```bash
pip install -r requirements.txt
```

### 3. Extrair a DCA

Por padrao, o script coleta todos os municipios configurados entre 2019 e
2025:

```bash
python scripts/extrair_dca.py
```

Para escolher o intervalo:

```bash
python scripts/extrair_dca.py --ano-inicial 2022 --ano-final 2025
```

O resultado sera salvo em:

```text
data/raw/dca_baixada_fluminense.csv
```

### 4. Extrair o RREO

Exemplo para o sexto bimestre de 2024:

```bash
python scripts/extrair_rreo.py --ano 2024 --bimestre 6
```

## Municipios iniciais

- Nilopolis
- Nova Iguacu
- Duque de Caxias
- Belford Roxo
- Sao Joao de Meriti
- Mesquita
- Queimados
- Japeri

Para incluir outro municipio, adicione seu nome e codigo IBGE ao arquivo
`config/municipios.csv`.

## Indicadores planejados

- Receita e despesa por municipio e ano
- Superavit ou deficit orcamentario
- Investimento por habitante
- Despesa com pessoal sobre a Receita Corrente Liquida
- Divida consolidada sobre a Receita Corrente Liquida
- Dependencia de transferencias governamentais
- Diferenca entre despesas empenhadas, liquidadas e pagas
- Ranking de saude fiscal dos municipios

## Proximas etapas

1. Limpar e padronizar os rotulos contabeis.
2. Construir uma modelagem dimensional no PostgreSQL.
3. Calcular os indicadores financeiros em SQL.
4. Criar um dashboard no Power BI ou Metabase.
5. Documentar os principais achados e limitacoes da base.

## Tecnologias

- Python
- Pandas
- Requests
- SICONFI API
- PostgreSQL
- Power BI ou Metabase

## Importacao direta para PostgreSQL

O script `scripts/importar_postgresql.py` cria o schema e a tabela, valida o
cabecalho do CSV e faz a carga em lote usando `COPY FROM STDIN`. As credenciais
nao ficam salvas no repositorio.

No Windows PowerShell, configure a conexao:

```powershell
$env:PGHOST = "localhost"
$env:PGPORT = "5432"
$env:PGDATABASE = "financas_baixada"
$env:PGUSER = "postgres"
$env:PGPASSWORD = "sua_senha"
```

Depois execute:

```powershell
python scripts/importar_postgresql.py `
  --arquivo "C:\Users\Samuel\Downloads\dca_baixada_fluminense.csv"
```

Por seguranca, o modo padrao interrompe a execucao quando a tabela ja possui
dados. Para apagar os registros anteriores e recarregar o CSV:

```powershell
python scripts/importar_postgresql.py `
  --arquivo "C:\Users\Samuel\Downloads\dca_baixada_fluminense.csv" `
  --modo substituir
```

Tambem e possivel usar uma URL de conexao:

```powershell
$env:DATABASE_URL = "postgresql://usuario:senha@localhost:5432/financas_baixada"
```

### INSERTs de demonstracao

O arquivo `sql/02_inserir_dados_dca_amostra.sql` contem 500 registros e pode
ser visualizado diretamente no GitHub. Ele serve para demonstracao e testes;
nao representa a base completa.

Para gerar localmente todos os 73.778 registros em comandos `INSERT`:

```powershell
python scripts/gerar_insert_postgresql.py `
  --arquivo "C:\Users\Samuel\Downloads\dca_baixada_fluminense.csv"
```

O arquivo completo e salvo como `sql/02_inserir_dados_dca.sql` e fica fora do
Git por causa do tamanho. Para gerar outra amostra:

```powershell
python scripts/gerar_insert_postgresql.py `
  --arquivo "C:\Users\Samuel\Downloads\dca_baixada_fluminense.csv" `
  --saida "sql\02_inserir_dados_dca_amostra.sql" `
  --limite 500
```

## Licenca dos dados

Os conjuntos do SICONFI sao disponibilizados pelo Tesouro Nacional como dados
abertos. Consulte os metadados de cada conjunto para conhecer as condicoes de
uso e sempre cite a fonte oficial.

