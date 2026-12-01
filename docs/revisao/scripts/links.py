"""Links das fontes cinzentas incluídas, uma iteração (protocolo, seção 3.3; Garousi et al., 5.1.1).

    <python com beautifulsoup4> links.py <códigos das fontes incluídas.txt>

Para cada fonte cinzenta incluída, abre de novo a página lida (registro de textos) e recolhe os
links do corpo do texto (o mesmo bloco que textos.py usa), sem menus, rodapés e barras laterais.
Saem por programa, antes da triagem:
- âncoras da própria página, endereços de navegação do site (etiquetas, categorias, autores,
  preços, cadastro, termos) e arquivos de imagem;
- redes sociais e encurtadores;
- fóruns e espelhos de fórum (Hacker News, Reddit, Stack Overflow, GitHub issues e discussions),
  fora de escopo pela seção 3.3;
- repositórios de código (GitHub, GitLab), pacotes, imagens de contêiner, documentação
  (`docs.`, `/docs/`, `/reference/`, `/manual/`) e páginas iniciais de sites e produtos, que são
  documentação de uso ou apresentação de produto (E1).
Os demais, sem os endereços já presentes no conjunto, recebem o título da própria página e vão
para docs/revisao/buscas/links-L1.jsonl, com a fonte de origem no campo `string`.
"""

import csv
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Set
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

from montar import url_normal

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTOS: str = os.path.expanduser("~/tcc-revisao-textos")
AGENTE: Dict[str, str] = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) revisao-literatura/1.0"}
FORA: re.Pattern[str] = re.compile(
    r"(twitter\.com|x\.com|linkedin\.com|facebook\.com|instagram\.com|bsky\.app|mastodon|threads\.net|"
    r"t\.me|discord\.(gg|com)|slack\.com|bit\.ly|tinyurl\.com|lnkd\.in|ow\.ly|buff\.ly|"
    r"news\.ycombinator\.com|reddit\.com|stackoverflow\.com|stackexchange\.com|serverfault\.com|"
    r"github\.com|gitlab\.com|bitbucket\.org|pypi\.org|npmjs\.com|crates\.io|rubygems\.org|"
    r"amazon\.[a-z.]+|goodreads\.com|google\.com|apple\.com/podcasts|spotify\.com|hub\.docker\.com|"
    r"hn\.algolia\.com|^community\.[a-z.]+|^forum\.[a-z.]+|^forums\.[a-z.]+|^discuss\.[a-z.]+|^docs\.[a-z.]+)$")
DOCUMENTACAO: re.Pattern[str] = re.compile(r"/(docs?|documentation|reference|manual|api|download|downloads|install)(/|$)",
                                           re.I)
NAVEGACAO: re.Pattern[str] = re.compile(
    r"/(tag|tags|category|categories|author|authors|about|pricing|careers|jobs|contact|signup|sign-up|"
    r"login|signin|register|privacy|terms|legal|cookie|newsletter|subscribe|search|feed|rss)(/|$)", re.I)
IMAGEM: re.Pattern[str] = re.compile(r"\.(png|jpe?g|gif|svg|webp|ico|mp4|mp3|zip|gz)$", re.I)


def corpo(html: str) -> BeautifulSoup:
    sopa = BeautifulSoup(html, "html.parser")
    for marca in sopa(["script", "style", "nav", "footer", "header", "aside", "form", "noscript", "svg"]):
        marca.decompose()
    blocos = sopa.find_all(["article", "main"])
    principal = max(blocos, key=lambda b: len(b.get_text(" ")), default=None)
    if principal is None or len(principal.get_text(" ")) < 1500:
        principal = sopa.body or sopa
    return principal


def baixar(url: str, limite: int = 2_000_000) -> Optional[str]:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=30) as r:
            if "html" not in r.headers.get("Content-Type", "") and "pdf" not in r.headers.get("Content-Type", ""):
                return None
            if "pdf" in r.headers.get("Content-Type", ""):
                return "%PDF"
            return r.read(limite).decode("utf-8", errors="replace")
    except Exception:
        return None


def titulo(url: str) -> str:
    html = baixar(url, 300_000)
    if html is None:
        return ""
    if html == "%PDF":
        return os.path.basename(urlsplit(url).path)
    sopa = BeautifulSoup(html, "html.parser")
    og = sopa.find("meta", attrs={"property": "og:title"})
    if og and og.get("content"):
        return og["content"].strip()
    return sopa.title.get_text().strip() if sopa.title else ""


def main() -> None:
    sementes = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    lidos: Dict[str, str] = {}
    for pasta in (TEXTOS, os.path.join(TEXTOS, "videos")):
        caminho = os.path.join(pasta, "textos.csv")
        if os.path.exists(caminho):
            for l in csv.DictReader(open(caminho, encoding="utf-8")):
                if l["codigo"] != "codigo" and not l["resultado"].startswith("falha"):
                    lidos[l["codigo"]] = l["endereco"]
    candidatos = list(csv.DictReader(open(os.path.join(RAIZ, "candidatos.csv"), encoding="utf-8")))
    conhecidos: Set[str] = {url_normal(c["url"]) for c in candidatos} | {url_normal(u) for u in lidos.values()}
    vistos: Set[str] = set()
    data = time.strftime("%Y-%m-%d")
    saida = open(os.path.join(RAIZ, "buscas", "links-L1.jsonl"), "a", encoding="utf-8")
    contagem: Dict[str, int] = {"links": 0, "fora": 0, "conhecidos": 0, "novos": 0}
    for cod in sementes:
        origem = lidos.get(cod)
        if not origem:
            continue
        html = baixar(origem)
        if not html or html == "%PDF":
            print(cod, "página indisponível", flush=True)
            continue
        posicao = 0
        novos: List[dict] = []
        for a in corpo(html).find_all("a", href=True):
            url = urljoin(origem, a["href"]).split("#")[0]
            partes = urlsplit(url)
            if partes.scheme not in ("http", "https"):
                continue
            contagem["links"] += 1
            hospedeiro = partes.netloc.lower().removeprefix("www.")
            if (FORA.search(hospedeiro) or IMAGEM.search(partes.path) or NAVEGACAO.search(partes.path)
                    or DOCUMENTACAO.search(partes.path) or partes.path in ("", "/")):
                contagem["fora"] += 1
                continue
            normal = url_normal(url)
            if normal in conhecidos or normal in vistos:
                contagem["conhecidos"] += normal in conhecidos
                continue
            vistos.add(normal)
            posicao += 1
            contagem["novos"] += 1
            novos.append({"fonte": "links", "posicao": posicao, "string": cod, "pagina": "", "consulta":
                          f"links de {cod}", "data": data, "titulo": "", "url": url,
                          "texto_do_link": a.get_text(" ").strip()[:200], "doi": "", "ano": None})
        with ThreadPoolExecutor(max_workers=8) as grupo:
            for registro, achado in zip(novos, grupo.map(lambda r: titulo(r["url"]), novos)):
                registro["titulo"] = achado or registro["texto_do_link"]
                saida.write(json.dumps(registro, ensure_ascii=False) + "\n")
        saida.flush()
        print(cod, "novos até aqui:", contagem["novos"], flush=True)
        time.sleep(1)
    print(contagem)


if __name__ == "__main__":
    main()
