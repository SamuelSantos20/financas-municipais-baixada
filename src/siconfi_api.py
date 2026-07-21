"""Cliente simples para a API de Dados Abertos do SICONFI."""

from __future__ import annotations

import time
from collections.abc import Iterator, Mapping
from typing import Any

import requests


BASE_URL = "https://apidatalake.tesouro.gov.br/ords/cdwhprd/siconfi/tt"


class SiconfiClient:
    """Consulta endpoints do SICONFI com paginacao e limite de requisicoes."""

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: int = 60,
        interval_seconds: float = 1.1,
        page_size: int = 5000,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.interval_seconds = interval_seconds
        self.page_size = page_size
        self.session = requests.Session()
        self.session.headers.update(
            {"User-Agent": "financas-municipais-baixada/1.0"}
        )

    def iter_items(
        self,
        endpoint: str,
        params: Mapping[str, Any] | None = None,
    ) -> Iterator[dict[str, Any]]:
        """Entrega todos os itens de uma consulta, percorrendo as paginas."""
        offset = 0
        query = dict(params or {})

        while True:
            page_params = {
                **query,
                "offset": offset,
                "limit": self.page_size,
            }
            response = self.session.get(
                f"{self.base_url}/{endpoint.lstrip('/')}",
                params=page_params,
                timeout=self.timeout,
            )
            response.raise_for_status()
            payload = response.json()
            items = payload.get("items", [])

            yield from items

            if not payload.get("hasMore") or not items:
                break

            offset += len(items)
            time.sleep(self.interval_seconds)

    def get_items(
        self,
        endpoint: str,
        params: Mapping[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Retorna todos os itens da consulta em uma lista."""
        return list(self.iter_items(endpoint, params))

