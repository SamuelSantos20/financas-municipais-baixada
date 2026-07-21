"""Gera comandos INSERT PostgreSQL em lotes a partir do CSV da DCA."""

from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import TextIO


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "sql" / "02_inserir_dados_dca.sql"
TABLE_NAME = "financas_publicas.dca_municipios"
BATCH_SIZE = 1000

COLUMNS = (
    "ano",
    "instituicao_responsavel",
    "codigo_ibge",
    "uf",
    "demonstrativo_contabil",
    "tabela_anexo",
    "tipo_valor",
    "codigo_conta",
    "descricao_conta",
    "valor_reais",
    "populacao_estimada",
    "municipio",
)

EXPECTED_HEADERS = [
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arquivo", type=Path, required=True)
    parser.add_argument("--saida", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--lote", type=int, default=BATCH_SIZE)
    parser.add_argument(
        "--limite",
        type=int,
        default=None,
        help="Quantidade maxima de registros; omita para gerar a base completa.",
    )
    return parser.parse_args()


def sql_text(value: str) -> str:
    """Converte texto em literal SQL preservando Unicode e quebras de linha."""
    escaped = (
        value.replace("\\", "\\\\")
        .replace("'", "''")
        .replace("\r", "\\r")
        .replace("\n", "\\n")
    )
    return "E'" + escaped + "'"


def sql_integer(value: str, field: str, row_number: int) -> str:
    try:
        return str(int(value))
    except ValueError as error:
        raise ValueError(
            f"Linha {row_number}: {field} não é um inteiro válido: {value!r}"
        ) from error


def sql_decimal(value: str, row_number: int) -> str:
    try:
        number = Decimal(value)
    except InvalidOperation as error:
        raise ValueError(
            f"Linha {row_number}: valor monetário inválido: {value!r}"
        ) from error
    if not number.is_finite():
        raise ValueError(f"Linha {row_number}: valor monetário não finito")
    return format(number, "f")


def row_to_sql(row: dict[str, str], row_number: int) -> str:
    values = (
        sql_integer(row["exercicio"], "exercicio", row_number),
        sql_text(row["instituicao"]),
        sql_text(row["cod_ibge"]),
        sql_text(row["uf"]),
        sql_text(row["anexo"]),
        sql_text(row["rotulo"]),
        sql_text(row["coluna"]),
        sql_text(row["cod_conta"]),
        sql_text(row["conta"]),
        sql_decimal(row["valor"], row_number),
        sql_integer(row["populacao"], "populacao", row_number),
        sql_text(row["municipio_consultado"]),
    )
    return "    (" + ", ".join(values) + ")"


def write_batch(output: TextIO, rows: list[str]) -> None:
    output.write(f"INSERT INTO {TABLE_NAME} (\n")
    output.write("    " + ",\n    ".join(COLUMNS) + "\n")
    output.write(") VALUES\n")
    output.write(",\n".join(rows))
    output.write(";\n\n")


def main() -> None:
    args = parse_args()
    if args.lote < 1:
        raise ValueError("O tamanho do lote deve ser maior que zero.")
    if args.limite is not None and args.limite < 1:
        raise ValueError("O limite de registros deve ser maior que zero.")
    if not args.arquivo.is_file():
        raise FileNotFoundError(f"CSV não encontrado: {args.arquivo}")

    args.saida.parent.mkdir(parents=True, exist_ok=True)
    total_rows = 0
    total_batches = 0
    batch: list[str] = []

    with args.arquivo.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != EXPECTED_HEADERS:
            raise ValueError(f"Cabeçalho incompatível: {reader.fieldnames}")

        with args.saida.open("w", encoding="utf-8", newline="\n") as output:
            output.write("-- Gerado automaticamente a partir da DCA do SICONFI.\n")
            output.write("-- Execute primeiro: sql/01_criar_tabela_dca.sql\n")
            output.write(
                f"-- O arquivo contém INSERTs em lotes de até {args.lote} linhas.\n"
            )
            if args.limite is not None:
                output.write(
                    f"-- AMOSTRA: somente os primeiros {args.limite} registros.\n"
                )
            output.write("\n")
            output.write("BEGIN;\n\n")

            for row_number, row in enumerate(reader, start=2):
                if args.limite is not None and total_rows >= args.limite:
                    break
                batch.append(row_to_sql(row, row_number))
                total_rows += 1

                if len(batch) >= args.lote:
                    write_batch(output, batch)
                    total_batches += 1
                    batch.clear()

            if batch:
                write_batch(output, batch)
                total_batches += 1

            output.write("COMMIT;\n")

    print(f"Arquivo gerado: {args.saida}")
    print(f"Registros: {total_rows:,}")
    print(f"Lotes INSERT: {total_batches:,}")


if __name__ == "__main__":
    main()
