"""Extrai o RREO de um bimestre para os municipios configurados."""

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
    parser.add_argument("--ano", type=int, required=True)
    parser.add_argument("--bimestre", type=int, choices=range(1, 7), default=6)
    parser.add_argument(
        "--municipios",
        type=Path,
        default=ROOT / "config" / "municipios.csv",
    )
    parser.add_argument(
        "--saida",
        type=Path,
        default=None,
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    saida = args.saida or (
        ROOT / "data" / "raw" / f"rreo_{args.ano}_bimestre_{args.bimestre}.csv"
    )
    municipios = pd.read_csv(args.municipios)
    client = SiconfiClient()
    registros: list[dict] = []

    for municipio in municipios.itertuples(index=False):
        items = client.get_items(
            "rreo",
            {
                "an_exercicio": args.ano,
                "nr_periodo": args.bimestre,
                "co_tipo_demonstrativo": "RREO",
                "id_ente": int(municipio.codigo_ibge),
            },
        )
        for item in items:
            item["municipio_consultado"] = municipio.municipio
        registros.extend(items)
        print(f"{municipio.municipio} | {len(items)} registros")
        time.sleep(client.interval_seconds)

    saida.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(registros)
    df.to_csv(saida, index=False, encoding="utf-8-sig")
    print(f"Arquivo salvo em {saida} ({len(df)} registros).")


if __name__ == "__main__":
    main()

