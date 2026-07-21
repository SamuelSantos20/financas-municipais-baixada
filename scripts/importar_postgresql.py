"""Cria a tabela DCA e importa um CSV diretamente para o PostgreSQL."""

from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path

import psycopg


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_SQL = ROOT / "sql" / "01_criar_tabela_dca.sql"
TABLE_NAME = "financas_publicas.dca_municipios"

ORIGINAL_HEADERS = [
    "exercicio",
    "instituicao",
    "cod_ibge",
    "uf",
    "anexo",
    "rotulo",
    "coluna",
    "cod_conta",
    "conta",
    "valor",
    "populacao",
    "municipio_consultado",
]

READABLE_HEADERS = [
    "Ano",
    "Instituição responsável",
    "Código IBGE",
    "UF",
    "Demonstrativo contábil",
    "Tabela do anexo",
    "Tipo do valor",
    "Código da conta",
    "Descrição da conta",
    "Valor (R$)",
    "População estimada",
    "Município",
]

COPY_SQL = f"""
COPY {TABLE_NAME} (
    ano,
    instituicao_responsavel,
    codigo_ibge,
    uf,
    demonstrativo_contabil,
    tabela_anexo,
    tipo_valor,
    codigo_conta,
    descricao_conta,
    valor_reais,
    populacao_estimada,
    municipio
)
FROM STDIN
WITH (
    FORMAT CSV,
    HEADER TRUE,
    DELIMITER ',',
    ENCODING 'UTF8'
)
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--arquivo",
        type=Path,
        required=True,
        help="Caminho do CSV gerado pelo extrator DCA.",
    )
    parser.add_argument(
        "--modo",
        choices=("falhar", "substituir", "acrescentar"),
        default="falhar",
        help=(
            "falhar: interrompe se a tabela tiver dados; "
            "substituir: apaga e recarrega; acrescentar: adiciona novas linhas."
        ),
    )
    return parser.parse_args()


def validate_csv(path: Path) -> int:
    if not path.is_file():
        raise FileNotFoundError(f"CSV não encontrado: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        headers = next(reader, None)
        if headers not in (ORIGINAL_HEADERS, READABLE_HEADERS):
            raise ValueError(
                "Cabeçalho incompatível. Use o CSV original ou a versão "
                "com colunas legíveis gerada por este projeto."
            )
        return sum(1 for _ in reader)


def connection_description() -> str:
    if os.getenv("DATABASE_URL"):
        return "DATABASE_URL"
    host = os.getenv("PGHOST", "localhost")
    port = os.getenv("PGPORT", "5432")
    database = os.getenv("PGDATABASE", "não informado")
    user = os.getenv("PGUSER", "não informado")
    return f"host={host} port={port} database={database} user={user}"


def main() -> None:
    args = parse_args()
    expected_rows = validate_csv(args.arquivo)
    schema_sql = SCHEMA_SQL.read_text(encoding="utf-8")
    conninfo = os.getenv("DATABASE_URL", "")

    print(f"CSV validado: {expected_rows:,} registros")
    print(f"Conexão: {connection_description()}")

    with psycopg.connect(
        conninfo,
        application_name="financas-municipais-baixada",
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(schema_sql)
            cursor.execute(f"SELECT count(*) FROM {TABLE_NAME}")
            existing_rows = cursor.fetchone()[0]

            if existing_rows and args.modo == "falhar":
                raise RuntimeError(
                    f"A tabela já contém {existing_rows:,} registros. "
                    "Use --modo substituir ou --modo acrescentar."
                )

            if args.modo == "substituir":
                cursor.execute(f"TRUNCATE TABLE {TABLE_NAME} RESTART IDENTITY")

            with args.arquivo.open("rb") as csv_file:
                with cursor.copy(COPY_SQL) as copy:
                    while chunk := csv_file.read(1024 * 1024):
                        copy.write(chunk)

            cursor.execute(f"SELECT count(*) FROM {TABLE_NAME}")
            final_rows = cursor.fetchone()[0]

        connection.commit()

    inserted_rows = final_rows if args.modo == "substituir" else final_rows - existing_rows
    print(f"Importação concluída: {inserted_rows:,} registros inseridos")
    print(f"Total na tabela {TABLE_NAME}: {final_rows:,}")


if __name__ == "__main__":
    main()
