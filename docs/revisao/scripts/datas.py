"""Data de publicação pelos metadados da página (E4; protocolo, seção 4, critério Date da Tabela 7).

    <python com beautifulsoup4 e playwright> datas.py <códigos.txt>

O texto extraído para a leitura não traz o cabeçalho nem os metadados da página, onde muitos blogs
põem a data. Antes de excluir uma fonte por E4 (sem data identificável), ou quando a leitura não
achou o ano, procura-se a data na página original, nesta ordem: metadados de publicação
(`article:published_time`, `og:published_time`, `datePublished` e `dateCreated` no JSON-LD,
`<meta name="date">`, `citation_publication_date`), o elemento `<time datetime>` e a data no
endereço (/2023/05/ ou /2023-05-17-). Também a autoria pelos metadados (`author`,
`article:author`, JSON-LD, nome do site). Grava decisoes/datas.csv (código, data, como foi achada,
autoria).
"""

import csv
import json
import os
import re
import sys
import time
from typing import Optional, Tuple

from bs4 import BeautifulSoup

from textos import baixar, com_navegador

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTOS: str = os.path.expanduser("~/tcc-revisao-textos")
DATA: re.Pattern[str] = re.compile(r"(20[0-2]\d|199\d)-([01]\d)(?:-([0-3]\d))?")
META: Tuple[Tuple[str, str], ...] = (("property", "article:published_time"), ("property", "og:published_time"),
                                     ("name", "article:published_time"), ("itemprop", "datePublished"),
                                     ("name", "citation_publication_date"), ("name", "date"),
                                     ("name", "publish-date"), ("name", "pubdate"), ("name", "dc.date"),
                                     ("property", "article:modified_time"))


def no_jsonld(sopa: BeautifulSoup) -> Optional[str]:
    for bloco in sopa.find_all("script", type="application/ld+json"):
        try:
            dados = json.loads(bloco.string or "")
        except Exception:
            continue
        pilha = [dados]
        while pilha:
            item = pilha.pop()
            if isinstance(item, list):
                pilha.extend(item)
            elif isinstance(item, dict):
                for chave in ("datePublished", "dateCreated", "uploadDate"):
                    if isinstance(item.get(chave), str) and DATA.search(item[chave]):
                        return item[chave]
                pilha.extend(v for v in item.values() if isinstance(v, (dict, list)))
    return None


def autoria_da_pagina(html: str) -> str:
    """Autoria pelos metadados (o cabeçalho com a assinatura sai na extração do texto)."""
    sopa = BeautifulSoup(html, "html.parser")
    for atributo, valor in (("name", "author"), ("property", "article:author"), ("name", "citation_author"),
                            ("name", "twitter:creator"), ("property", "og:site_name")):
        marca = sopa.find("meta", attrs={atributo: valor})
        if marca and marca.get("content", "").strip():
            return f"{marca['content'].strip()} ({valor})"
    for bloco in sopa.find_all("script", type="application/ld+json"):
        try:
            dados = json.loads(bloco.string or "")
        except Exception:
            continue
        for item in (dados if isinstance(dados, list) else [dados]):
            autor = item.get("author") if isinstance(item, dict) else None
            if isinstance(autor, list) and autor:
                autor = autor[0]
            if isinstance(autor, dict) and autor.get("name"):
                return f"{autor['name']} (JSON-LD)"
    return ""


def data_da_pagina(html: str, url: str) -> Tuple[str, str]:
    sopa = BeautifulSoup(html, "html.parser")
    for atributo, valor in META:
        marca = sopa.find("meta", attrs={atributo: valor})
        if marca and marca.get("content") and DATA.search(marca["content"]):
            como = "metadado " + valor + (" (data de modificação)" if "modified" in valor else "")
            return DATA.search(marca["content"]).group(0), como
    achado = no_jsonld(sopa)
    if achado:
        return DATA.search(achado).group(0), "JSON-LD"
    marca = sopa.find("time", datetime=True)
    if marca and DATA.search(marca["datetime"]):
        return DATA.search(marca["datetime"]).group(0), "elemento time"
    no_endereco = re.search(r"/(20[0-2]\d)[/-]([01]\d)(?:[/-]([0-3]\d))?[/-]", url)
    if no_endereco:
        return "-".join(g for g in no_endereco.groups() if g), "endereço"
    return "", ""


def main() -> None:
    codigos = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    enderecos = {}
    for pasta in (TEXTOS, os.path.join(TEXTOS, "formal"), os.path.join(TEXTOS, "videos")):
        caminho = os.path.join(pasta, f"textos.csv")
        if os.path.exists(caminho):
            for l in csv.DictReader(open(caminho, encoding="utf-8")):
                enderecos[l["codigo"]] = l["endereco"]
    saida = os.path.join(RAIZ, "decisoes", "datas.csv")
    anteriores = {}
    if os.path.exists(saida):
        anteriores = {l["codigo"]: l for l in csv.DictReader(open(saida, encoding="utf-8"))}
    for cod in codigos:
        url = enderecos.get(cod, "")
        data, como, autoria = "", "sem endereço", ""
        if url:
            try:
                html = baixar(url)[0].decode("utf-8", errors="replace")
            except Exception:
                html = com_navegador(url) or ""
            data, como = data_da_pagina(html, url) if html else ("", "página indisponível")
            if not data and html:
                html = com_navegador(url) or ""
                data, como = data_da_pagina(html, url) if html else ("", "")
            como = como or "não achada"
            autoria = autoria_da_pagina(html) if html else ""
        anteriores[cod] = {"codigo": cod, "data": data, "como": como, "autoria": autoria, "endereco": url}
        print(cod, data or "-", como, "|", autoria, flush=True)
        time.sleep(1)
    with open(saida, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=["codigo", "data", "como", "autoria", "endereco"])
        escritor.writeheader()
        escritor.writerows(sorted(anteriores.values(), key=lambda l: l["codigo"]))


if __name__ == "__main__":
    main()
