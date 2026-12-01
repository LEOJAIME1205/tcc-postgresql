"""Texto original das fontes cuja página lida era só um agregador ou um resumo (protocolo, seção 11, item 4).

    <python com pypdf, beautifulsoup4 e playwright> originais.py <códigos pendentes.txt>

Cada linha do arquivo traz o código e, opcionalmente, o endereço original já identificado na página
do agregador (o link para o texto, que cada agregador põe de um jeito); sem ele, procura-se pelo
programa.

Agregadores (daily.dev, Plushcap, Hashnode feeds, resumos de artigos) repetem o título e o
começo de um texto publicado em outro endereço. Para cada fonte pendente, abre-se de novo a página
lida e procura-se o endereço original: o `canonical` ou o `og:url` de outro site, ou o link de
leitura do agregador (seguindo os redirecionamentos). Se o original já está no conjunto, a fonte
pendente é duplicata dele (E3); se não está, o texto do original passa a ser o texto da fonte,
gravado no lugar do anterior, e a fonte volta para a leitura. Registro em decisoes/originais.csv.
"""

import csv
import os
import re
import sys
import time
import urllib.request
from typing import Dict, Optional
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

from montar import url_normal
from textos import AGENTE, obter

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTOS: str = os.path.expanduser("~/tcc-revisao-textos")
LEITURA_DE: re.Pattern[str] = re.compile(r"read (the )?(full |original )?(post|article|story|more)|ler|original", re.I)


def final(url: str) -> str:
    """Endereço final depois dos redirecionamentos."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENTE}), timeout=30) as r:
            return r.geturl()
    except Exception:
        return url


def dominio(url: str) -> str:
    """Domínio registrado, sem subdomínio (app.daily.dev e daily.dev são o mesmo site)."""
    partes = urlsplit(url).netloc.lower().split(":")[0].split(".")
    return ".".join(partes[-2:])


def original(pagina: str) -> Optional[str]:
    try:
        with urllib.request.urlopen(urllib.request.Request(pagina, headers={"User-Agent": AGENTE}), timeout=30) as r:
            html = r.read(2_000_000).decode("utf-8", errors="replace")
    except Exception:
        return None
    sopa = BeautifulSoup(html, "html.parser")
    site = dominio(pagina)
    candidatos = []
    canonico = sopa.find("link", rel="canonical")
    if canonico and canonico.get("href"):
        candidatos.append(urljoin(pagina, canonico["href"]))
    og = sopa.find("meta", attrs={"property": "og:url"})
    if og and og.get("content"):
        candidatos.append(og["content"])
    for a in sopa.find_all("a", href=True):
        if LEITURA_DE.search(a.get_text(" ")):
            candidatos.append(urljoin(pagina, a["href"]))
    for c in candidatos:
        destino = final(c)
        if dominio(destino) not in ("", site):
            return destino
    return None


def main() -> None:
    linhas_entrada = [l.split() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    codigos = [l[0] for l in linhas_entrada]
    indicados = {l[0]: l[1] for l in linhas_entrada if len(l) > 1}
    registro = {l["codigo"]: l for l in csv.DictReader(open(os.path.join(TEXTOS, "textos.csv"), encoding="utf-8"))}
    candidatos = list(csv.DictReader(open(os.path.join(RAIZ, "candidatos.csv"), encoding="utf-8")))
    por_url: Dict[str, str] = {url_normal(c["url"]): c["codigo"] for c in candidatos}
    linhas = []
    for cod in codigos:
        pagina = registro.get(cod, {}).get("endereco", "")
        achado = indicados.get(cod) or (original(pagina) if pagina else None)
        if not achado:
            linhas.append([cod, pagina, "", "sem original identificável"])
        elif url_normal(achado) in por_url and por_url[url_normal(achado)] != cod:
            linhas.append([cod, pagina, achado, f"duplicata de {por_url[url_normal(achado)]}"])
        else:
            texto, como = obter(achado)
            if texto:
                with open(os.path.join(TEXTOS, f"{cod}.txt"), "w", encoding="utf-8") as t:
                    t.write(f"FONTE: {achado} | ACESSO: {time.strftime('%Y-%m-%d')} | OBTIDO: {como} "
                            f"(original da página {pagina})\n\n{texto}")
                linhas.append([cod, pagina, achado, "texto do original obtido"])
            else:
                linhas.append([cod, pagina, achado, f"original sem texto: {como}"])
        print(*linhas[-1], sep=" | ", flush=True)
        time.sleep(1)
    with open(os.path.join(RAIZ, "decisoes", "originais.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["codigo", "pagina_lida", "original", "situacao"])
        escritor.writerows(linhas)


if __name__ == "__main__":
    main()
