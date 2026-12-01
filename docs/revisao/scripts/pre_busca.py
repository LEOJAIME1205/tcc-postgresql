"""Teste das strings contra o conjunto de controle (docs/protocolo-mlr.md, seção 3.1).

    python3 pre_busca.py openalex      # contagens e controle recuperado, inicial e final
    python3 pre_busca.py ieee          # só o estudo de controle indexado no IEEE Xplore
    python3 pre_busca.py semanticscholar

Grava o resultado em docs/revisao/pre-busca/teste-<índice>.json.
"""

import json
import os
import sys
import time
import urllib.parse
from typing import Any, Dict, List

import indices
from strings import BLOCOS, string

AQUI: str = os.path.dirname(os.path.abspath(__file__))
SAIDA: str = os.path.join(os.path.dirname(AQUI), "pre-busca")

# Conjunto de controle: estudos formais achados na pré-busca exploratória, com o bloco que deve
# recuperá-los. Identificador do OpenAlex, DOI e título.
CONTROLE: List[Dict[str, str]] = [
    {"openalex": "W3029865833", "doi": "10.1145/3318464.3386131", "bloco": "F2",
     "titulo": "PASE: PostgreSQL Ultra-High-Dimensional Approximate Nearest Neighbor Search Extension"},
    {"openalex": "W7161709845", "doi": "", "bloco": "F2", "titulo": "Benchmarking Open Source Vector Databases"},
    {"openalex": "W4281715865", "doi": "", "bloco": "F4",
     "titulo": "SciTS: A Benchmark for Time-Series Databases in Scientific Experiments and Industrial Internet of Things"},
    {"openalex": "W3175487091", "doi": "10.1109/icde51399.2021.00057", "bloco": "F4",
     "titulo": "TS-Benchmark: A Benchmark for Time Series Databases"},
    {"openalex": "W3036431327", "doi": "", "bloco": "F4",
     "titulo": "Comparative Analysis of Time Series Databases in the Context of Edge Computing for Low Power Sensor Networks"},
    {"openalex": "W3033093379", "doi": "10.1007/s10707-020-00407-w", "bloco": "F5",
     "titulo": "MongoDB Vs PostgreSQL: A comparative study on performance aspects"},
    {"openalex": "W4366588492", "doi": "", "bloco": "F1",
     "titulo": "A Benchmark for Performance Evaluation of a Multi-Model Database vs. Polyglot Persistence"},
    {"openalex": "W2953028579", "doi": "10.1145/3323214", "bloco": "F1",
     "titulo": "Multi-model Databases: A New Journey to Handle the Variety of Data"},
]


def completar_dois() -> None:
    for c in CONTROLE:
        if not c["doi"]:
            obra = indices.openalex_obra(c["openalex"], "id,doi")
            c["doi"] = str(obra.get("doi") or "").lower().removeprefix("https://doi.org/")
            time.sleep(0.2)


def testar_openalex() -> Dict[str, Any]:
    ids = "|".join(c["openalex"] for c in CONTROLE)
    resultado: Dict[str, Any] = {"indice": "openalex", "data": time.strftime("%Y-%m-%d"), "strings": {}}
    for bloco in BLOCOS:
        for final in (False, True):
            texto = string(bloco, "openalex", final)
            total = indices.openalex_contagem(texto)
            url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
                {"filter": f"title_and_abstract.search:{texto},from_publication_date:2010-01-01,openalex:{ids}",
                 "per_page": 50, "select": "id"})
            achados = sorted(w["id"].rsplit("/", 1)[-1] for w in indices._json(url)["results"])
            chave = f"{bloco}-{'final' if final else 'inicial'}"
            resultado["strings"][chave] = {"texto": texto, "total": total, "controle_recuperado": achados}
            print(f"{chave:11} total {total:6}  controle: {achados}")
            time.sleep(0.3)
    return resultado


def testar_ieee() -> Dict[str, Any]:
    alvo = next(c for c in CONTROLE if c["doi"].startswith("10.1109/"))
    resultado: Dict[str, Any] = {"indice": "ieee", "data": time.strftime("%Y-%m-%d"), "controle": alvo["titulo"],
                                 "strings": {}}
    for final in (False, True):
        texto = string(alvo["bloco"], "ieee", final)
        com_doi = f'({texto}) AND ("DOI":{alvo["doi"]})'
        achados = indices.ieee(com_doi, por_pagina=10)
        total = len(indices.ieee(texto, por_pagina=100)) if final else None
        chave = f"{alvo['bloco']}-{'final' if final else 'inicial'}"
        resultado["strings"][chave] = {"texto": texto, "controle_recuperado": bool(achados), "total": total}
        print(chave, "recupera o controle:", bool(achados), "| total:", total)
        time.sleep(4)
    return resultado


def testar_semantic_scholar() -> Dict[str, Any]:
    dois = {c["doi"].lower(): c["titulo"] for c in CONTROLE if c["doi"]}
    resultado: Dict[str, Any] = {"indice": "semanticscholar", "data": time.strftime("%Y-%m-%d"), "strings": {}}
    for bloco in BLOCOS:
        for final in (False, True):
            texto = string(bloco, "semanticscholar", final)
            registros = indices.semantic_scholar(texto, pausa_s=3.0)
            achados = sorted(dois[r["doi"].lower()] for r in registros if r["doi"].lower() in dois)
            chave = f"{bloco}-{'final' if final else 'inicial'}"
            resultado["strings"][chave] = {"texto": texto, "total": len(registros), "controle_recuperado": achados}
            print(f"{chave:11} total {len(registros):6}  controle: {achados}", flush=True)
            time.sleep(3)
    return resultado


def main() -> None:
    os.makedirs(SAIDA, exist_ok=True)
    completar_dois()
    indice = sys.argv[1]
    testes = {"openalex": testar_openalex, "ieee": testar_ieee, "semanticscholar": testar_semantic_scholar}
    resultado = testes[indice]()
    resultado["conjunto_de_controle"] = CONTROLE
    with open(os.path.join(SAIDA, f"teste-{indice}.json"), "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
