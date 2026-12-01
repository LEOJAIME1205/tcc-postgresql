"""Versões abertas das fontes formais incluídas, pelo lote do Semantic Scholar (protocolo, seção 11).

    python3 abertos.py <códigos.txt>

Pergunta numa requisição em lote (até 500 identificadores) o PDF aberto, o identificador do
arXiv e o DOI de cada fonte; o identificador é o do Semantic Scholar (do endereço) ou o DOI.
Grava docs/revisao/abertos.csv (código, PDF aberto, arXiv), que textos.py usa antes do DOI.
"""

import csv
import json
import os
import re
import sys
import time
import urllib.request
from typing import Dict, List

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> None:
    codigos = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    candidatos = {c["codigo"]: c for c in csv.DictReader(open(os.path.join(RAIZ, "candidatos.csv"), encoding="utf-8"))}
    ids: Dict[str, str] = {}
    for cod in codigos:
        c = candidatos[cod]
        s2 = re.search(r"semanticscholar\.org/paper/([0-9a-f]{40})", c["url"])
        if s2:
            ids[cod] = s2.group(1)
        elif c["doi"]:
            ids[cod] = "DOI:" + c["doi"]
    saida = os.path.join(RAIZ, "abertos.csv")
    linhas: List[List[str]] = [["codigo", "pdf_aberto", "arxiv"]]
    # As entradas de execuções anteriores (outras fontes) ficam; as destas fontes são refeitas.
    if os.path.exists(saida):
        linhas += [[l["codigo"], l["pdf_aberto"], l["arxiv"]] for l in csv.DictReader(open(saida, encoding="utf-8"))
                   if l["codigo"] not in ids]
    pares = list(ids.items())
    for inicio in range(0, len(pares), 400):
        lote = pares[inicio:inicio + 400]
        corpo = json.dumps({"ids": [i for _, i in lote]}).encode()
        pedido = urllib.request.Request(
            "https://api.semanticscholar.org/graph/v1/paper/batch?fields=openAccessPdf,externalIds",
            data=corpo, headers={"Content-Type": "application/json", "User-Agent": "revisao-literatura/1.0"})
        for tentativa in range(10):
            try:
                resposta = json.loads(urllib.request.urlopen(pedido, timeout=90).read())
                break
            except urllib.error.HTTPError as erro:
                if erro.code != 429 or tentativa == 9:
                    raise
                time.sleep(5 * (tentativa + 1))
        for (cod, _), papel in zip(lote, resposta):
            if not papel:
                continue
            pdf = (papel.get("openAccessPdf") or {}).get("url") or ""
            arxiv = (papel.get("externalIds") or {}).get("ArXiv") or ""
            if pdf or arxiv:
                linhas.append([cod, pdf, arxiv])
        time.sleep(3)
    csv.writer(open(saida, "w", newline="", encoding="utf-8")).writerows(linhas)
    print(f"{len(ids)} consultados, {len(linhas) - 1} com versão aberta ou arXiv")


if __name__ == "__main__":
    main()
