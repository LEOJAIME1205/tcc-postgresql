"""Outras versões abertas das fontes formais sem texto (protocolo, seção 11, item 4).

    python3 versoes.py <códigos.txt> [arxiv]

(com `arxiv`, só o arXiv, para poupar a cota diária do OpenAlex)

Para cada fonte formal cujo texto completo não foi obtido, procura pelo título exato:
- no arXiv (API pública, campo ti), uma versão de autor;
- no OpenAlex (filtro title.search), as localizações abertas (repositório institucional, versão
  aceita), quando a cota diária permite.
Só conta a versão cujo título normalizado é igual ao do registro. Acrescenta as versões achadas a
docs/revisao/abertos.csv, que textos.py usa antes do DOI; depois, apagam-se as linhas dessas fontes
do registro de textos e roda-se textos.py de novo.
"""

import csv
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTE: Dict[str, str] = {"User-Agent": "revisao-literatura/1.0"}


def normal(titulo: str) -> str:
    titulo = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", titulo).strip()


def arxiv(titulo: str) -> Optional[str]:
    # Todas as palavras no título (AND), e não a frase: tirar as palavras curtas quebraria a frase.
    termos = [w for w in normal(titulo).split() if len(w) > 2][:10]
    consulta = urllib.parse.quote(" AND ".join(f"ti:{w}" for w in termos))
    url = f"https://export.arxiv.org/api/query?search_query={consulta}&max_results=5"
    try:
        dados = urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=60).read()
    except Exception:
        return None
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for entrada in ET.fromstring(dados).findall("a:entry", ns):
        if normal(entrada.findtext("a:title", "", ns)) == normal(titulo):
            ident = entrada.findtext("a:id", "", ns)
            achado = re.search(r"abs/([^v]+)", ident)
            if achado:
                return achado.group(1)
    return None


def openalex(titulo: str) -> Optional[str]:
    filtro = urllib.parse.quote(f"title.search:{normal(titulo)}")
    url = f"https://api.openalex.org/works?filter={filtro}&per-page=5&select=title,open_access,locations"
    chave = os.environ.get("OPENALEX_API_KEY")
    if chave:
        url += f"&api_key={chave}"
    try:
        resposta = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=60).read())
    except Exception:
        return None
    for obra in resposta.get("results", []):
        if normal(obra.get("title") or "") != normal(titulo):
            continue
        for local in obra.get("locations") or []:
            if local.get("is_oa") and local.get("pdf_url"):
                return local["pdf_url"]
        oa = (obra.get("open_access") or {}).get("oa_url")
        if oa:
            return oa
    return None


def main() -> None:
    codigos = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    candidatos = {c["codigo"]: c for c in csv.DictReader(open(os.path.join(RAIZ, "candidatos.csv"), encoding="utf-8"))}
    caminho = os.path.join(RAIZ, "abertos.csv")
    existentes: Dict[str, Tuple[str, str]] = {}
    if os.path.exists(caminho):
        existentes = {l["codigo"]: (l["pdf_aberto"], l["arxiv"]) for l in csv.DictReader(open(caminho, encoding="utf-8"))}
    achados: List[Tuple[str, str, str]] = []
    for cod in codigos:
        titulo = candidatos[cod]["titulo"]
        ax = arxiv(titulo)
        time.sleep(3)  # o arXiv pede uma requisição a cada 3 segundos
        pdf = None if ax or (len(sys.argv) > 2 and sys.argv[2] == "arxiv") else openalex(titulo)
        if ax or pdf:
            achados.append((cod, pdf or "", ax or ""))
            print(cod, ax or pdf, flush=True)
        time.sleep(1)
    for cod, pdf, ax in achados:
        antigo = existentes.get(cod, ("", ""))
        existentes[cod] = (pdf or antigo[0], ax or antigo[1])
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["codigo", "pdf_aberto", "arxiv"])
        for cod, (pdf, ax) in sorted(existentes.items()):
            escritor.writerow([cod, pdf, ax])
    print(f"{len(codigos)} procuradas, {len(achados)} com outra versão aberta")


if __name__ == "__main__":
    main()
