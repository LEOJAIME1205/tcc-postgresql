"""Registro das consultas do buscador web, que faz o papel do Google (protocolo, seção 11).

    python3 registrar_web.py < consultas.json

A entrada é uma lista de {"string": "G1", "consulta": "...", "resultados": [[título, url], ...]},
na ordem em que as consultas rodaram. Cada consulta vira uma página: os resultados vão para
docs/revisao/buscas/web-<string>.jsonl com a página e a posição, e a consulta, para
docs/revisao/buscas/consultas.csv. No fim, imprime quantos resultados distintos cada string já tem,
para a regra de parada (100 distintos, e mais uma consulta enquanto a última trouxer fonte nova).
"""

import csv
import json
import os
import sys
import time
from typing import Any, Dict, List, Set

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUSCAS: str = os.path.join(RAIZ, "buscas")


def normalizar(url: str) -> str:
    return url.strip().rstrip("/").lower().replace("http://", "https://").replace("://www.", "://")


def distintos(chave: str) -> Set[str]:
    caminho = os.path.join(BUSCAS, f"web-{chave}.jsonl")
    if not os.path.exists(caminho):
        return set()
    with open(caminho, encoding="utf-8") as f:
        return {normalizar(json.loads(linha)["url"]) for linha in f}


def main() -> None:
    entradas: List[Dict[str, Any]] = json.load(sys.stdin)
    data = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    for entrada in entradas:
        chave = entrada["string"]
        caminho = os.path.join(BUSCAS, f"web-{chave}.jsonl")
        pagina = 1
        if os.path.exists(caminho):
            with open(caminho, encoding="utf-8") as f:
                pagina = max((json.loads(linha)["pagina"] for linha in f), default=0) + 1
        antes = distintos(chave)
        with open(caminho, "a", encoding="utf-8") as f:
            for posicao, (titulo, url) in enumerate(entrada["resultados"], start=1):
                f.write(json.dumps({"string": chave, "fonte": "web", "pagina": pagina, "posicao": posicao,
                                    "consulta": entrada["consulta"], "data": data, "titulo": titulo,
                                    "url": url}, ensure_ascii=False) + "\n")
        novos = len(distintos(chave) - antes)
        with open(os.path.join(BUSCAS, "consultas.csv"), "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([data, data, "web", chave, entrada["consulta"], len(entrada["resultados"])])
        print(f"{chave} página {pagina}: {len(entrada['resultados'])} resultados, {novos} novos, "
              f"{len(distintos(chave))} distintos na string")


if __name__ == "__main__":
    main()
