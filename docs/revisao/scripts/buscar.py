"""Busca oficial da revisão multivocal (docs/protocolo-mlr.md, seções 3 e 11).

    python3 buscar.py formal     # F1 a F5 no OpenAlex, no Semantic Scholar, no IEEE Xplore e no arXiv
    python3 buscar.py youtube    # G1 a G6 no YouTube, 100 primeiros resultados de cada

Cada consulta grava os resultados, na ordem devolvida, em docs/revisao/buscas/<meio>-<string>.jsonl
e acrescenta uma linha a docs/revisao/buscas/consultas.csv com a data, o meio, a string, o texto
exato e o número de resultados. Uma consulta já gravada não roda de novo.
"""

import csv
import json
import os
import sys
import time
from typing import Callable, Dict, List

import indices
from strings import BLOCOS, string

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUSCAS: str = os.path.join(RAIZ, "buscas")
CONSULTAS: str = os.path.join(BUSCAS, "consultas.csv")

STRINGS_G: Dict[str, str] = {  # protocolo, seção 3.3
    "G1": '"just use postgres" OR "postgres for everything"',
    "G2": "postgres instead of elasticsearch",
    "G3": "pgvector vs vector database",
    "G4": "postgres as a message queue vs rabbitmq",
    "G5": "timescaledb vs influxdb",
    "G6": "polyglot persistence vs single database postgres",
}


def registrar(meio: str, chave: str, texto: str, registros: List[indices.Registro], inicio: str) -> None:
    caminho = os.path.join(BUSCAS, f"{meio}-{chave}.jsonl")
    with open(caminho, "w", encoding="utf-8") as f:
        for r in registros:
            f.write(json.dumps({"string": chave, **r}, ensure_ascii=False) + "\n")
    novo = not os.path.exists(CONSULTAS)
    with open(CONSULTAS, "a", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        if novo:
            escritor.writerow(["inicio", "fim", "meio", "string", "texto", "resultados"])
        escritor.writerow([inicio, time.strftime("%Y-%m-%dT%H:%M:%S%z"), meio, chave, texto, len(registros)])
    print(f"{meio:16} {chave}: {len(registros)} resultados", flush=True)


def ja_feita(meio: str, chave: str) -> bool:
    return os.path.exists(os.path.join(BUSCAS, f"{meio}-{chave}.jsonl"))


def rodar(meio: str, chave: str, texto: str, buscar: Callable[[str], List[indices.Registro]]) -> None:
    if ja_feita(meio, chave):
        print(f"{meio:16} {chave}: já gravada", flush=True)
        return
    inicio = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    registrar(meio, chave, texto, buscar(texto), inicio)


def formal() -> None:
    hoje = int(time.strftime("%Y"))
    meios: Dict[str, Callable[[str], List[indices.Registro]]] = {
        "ieee": lambda t: indices.ieee(t, desde=2010, ate=hoje),
        "arxiv": lambda t: indices.arxiv(t),
        "semanticscholar": lambda t: indices.semantic_scholar(t, pausa_s=3.0),
        "openalex": lambda t: indices.openalex(t, desde=2010, ate=hoje),
    }
    so = sys.argv[2:]  # opcional: só os meios indicados
    for meio, buscar in meios.items():
        if so and meio not in so:
            continue
        for bloco in BLOCOS:
            try:
                rodar(meio, bloco, string(bloco, meio, final=True), buscar)
            except Exception as erro:  # um meio que falha não impede os outros
                print(f"{meio:16} {bloco}: FALHOU ({erro!r})", flush=True)


def youtube() -> None:
    for chave, texto in STRINGS_G.items():
        rodar("youtube", chave, texto, lambda t: indices.youtube(t, minimo=100))


def main() -> None:
    os.makedirs(BUSCAS, exist_ok=True)
    {"formal": formal, "youtube": youtube}[sys.argv[1]]()


if __name__ == "__main__":
    main()
