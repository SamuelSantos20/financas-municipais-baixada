"""Extrai as Declaracoes de Contas Anuais dos municipios configurados."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.siconfi_api import SiconfiClient  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ano-inicial", type=int, default=2019)
    parser.add_argument("--ano-final", type=int, default=2025)
    parser.add_argument(
        "--municipios",
        type=Path,
        default=ROOT / "config" / "municipios.csv",
    )
    parser.add_argument(
        "--saida",
        type=Path,
        default=ROOT / "data" / "raw" / "dca_baixada_fluminense.csv",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.ano_inicial > args.ano_final:
        raise ValueError("O ano inicial nao pode ser maior que o ano final.")

    municipios = pd.read_csv(args.municipios)
    client = SiconfiClient()
    registros: list[dict] = []

    for municipio in municipios.itertuples(index=False):
        for ano in range(args.ano_inicial, args.ano_final + 1):
            items = client.get_items(
                "dca",
                {
                    "an_exercicio": ano,
                    "id_ente": int(municipio.codigo_ibge),
                },
            )
            for item in items:
                item["municipio_consultado"] = municipio.municipio
            registros.extend(items)
            print(f"{municipio.municipio} | {ano} | {len(items)} registros")
            time.sleep(client.interval_seconds)

    args.saida.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(registros)
    df.to_csv(args.saida, index=False, encoding="utf-8-sig")
    print(f"Arquivo salvo em {args.saida} ({len(df)} registros).")


if __name__ == "__main__":
    main()

