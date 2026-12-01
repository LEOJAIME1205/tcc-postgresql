"""Texto completo das fontes que passaram na triagem por título e resumo (protocolo, seções 4 e 11).

    <python com pypdf, beautifulsoup4 e playwright> textos.py <códigos.txt> <pasta de saída>

Para cada código (um por linha), tenta, em ordem: a versão aberta indicada pelos índices
(url_aberta), o PDF do arXiv, a página do DOI e o endereço do resultado. PDF vira texto pelo pypdf;
HTML, pelo BeautifulSoup, sem scripts, estilos, menus e rodapés. Se a página não traz texto sem
JavaScript, abre-se o mesmo endereço num navegador automatizado (Chromium sem disfarce); páginas
que respondem com verificação contra robôs (CAPTCHA, Cloudflare) ficam sem texto.

Grava <pasta>/<código>.txt, com o endereço e a data de acesso na primeira linha, e
<pasta>/textos.csv com o resultado de cada código. Os textos não vão para o repositório
(direito autoral); só os trechos citados na extração.
"""

import csv
import io
import os
import re
import sys
import time
import urllib.error
import urllib.request
from typing import Dict, List, Optional, Tuple

from bs4 import BeautifulSoup
from pypdf import PdfReader

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTE: str = "Mozilla/5.0 (X11; Linux x86_64) revisao-literatura/1.0"
MINIMO_CARACTERES: int = 1500  # abaixo disso, a página não trouxe o texto
SINAIS_DE_BLOQUEIO: Tuple[str, ...] = ("just a moment", "verify you are human", "captcha", "unusual traffic",
                                       "access denied", "enable javascript and cookies")


def baixar(url: str) -> Tuple[bytes, str]:
    pedido = urllib.request.Request(url, headers={"User-Agent": AGENTE, "Accept": "*/*"})
    with urllib.request.urlopen(pedido, timeout=60) as resposta:
        return resposta.read(), resposta.headers.get("Content-Type", "")


def texto_pdf(dados: bytes) -> str:
    leitor = PdfReader(io.BytesIO(dados))
    return "\n".join((pagina.extract_text() or "") for pagina in leitor.pages)


def texto_html(html: str) -> str:
    sopa = BeautifulSoup(html, "html.parser")
    for marca in sopa(["script", "style", "nav", "footer", "header", "aside", "form", "noscript", "svg"]):
        marca.decompose()
    # O maior <article> ou <main>: páginas trazem cartões de "artigos relacionados" também em
    # <article>, e o primeiro nem sempre é o texto. Sem um bloco grande, vale o corpo inteiro.
    blocos = sopa.find_all(["article", "main"])
    principal = max(blocos, key=lambda b: len(b.get_text(" ")), default=None)
    if principal is None or len(principal.get_text(" ")) < MINIMO_CARACTERES:
        principal = sopa.body or sopa
    texto = principal.get_text("\n")
    return re.sub(r"\n\s*\n+", "\n\n", texto).strip()


def bloqueado(texto: str) -> bool:
    inicio = texto[:3000].lower()
    return len(texto) < MINIMO_CARACTERES * 2 and any(s in inicio for s in SINAIS_DE_BLOQUEIO)


def com_navegador(url: str) -> Optional[str]:
    """Abre a página num Chromium automatizado, sem disfarce, e devolve o HTML renderizado."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        try:
            pagina = navegador.new_page(locale="en-US")
            pagina.goto(url, wait_until="domcontentloaded", timeout=45000)
            pagina.wait_for_timeout(3000)
            return pagina.content()
        except Exception:
            return None
        finally:
            navegador.close()


def obter(url: str) -> Tuple[Optional[str], str]:
    """Texto de um endereço e como foi obtido (ou o motivo da falha)."""
    try:
        dados, tipo = baixar(url)
    except urllib.error.HTTPError as erro:
        dados, tipo = b"", f"HTTP {erro.code}"
    except Exception as erro:  # rede, tempo esgotado, endereço inválido
        dados, tipo = b"", f"erro {type(erro).__name__}"
    if dados and ("pdf" in tipo or dados[:5] == b"%PDF-"):
        try:
            texto = texto_pdf(dados)
            if len(texto) >= MINIMO_CARACTERES:
                return texto, "pdf"
        except Exception:
            pass
    if dados and "html" in tipo:
        texto = texto_html(dados.decode("utf-8", errors="replace"))
        if len(texto) >= MINIMO_CARACTERES and not bloqueado(texto):
            return texto, "html"
    html = com_navegador(url)
    if html:
        texto = texto_html(html)
        if len(texto) >= MINIMO_CARACTERES and not bloqueado(texto):
            return texto, "navegador"
        if bloqueado(texto):
            return None, "verificação contra robôs"
    return None, tipo or "sem texto"


def artigo_completo(texto: str) -> bool:
    """Fonte formal: o texto precisa ter tamanho de artigo e seções de início e de fim. A página do
    editor com só o resumo e as referências não passa."""
    baixo = texto.lower()
    inicio = any(m in baixo for m in ("introduction", "introdução", "introducción", "background"))
    fim = any(m in baixo for m in ("conclusion", "conclusão", "discussion", "summary", "considerações finais"))
    return len(texto) >= 12000 and inicio and fim


def abertos() -> Dict[str, Tuple[str, str]]:
    caminho = os.path.join(RAIZ, "abertos.csv")
    if not os.path.exists(caminho):
        return {}
    return {l["codigo"]: (l["pdf_aberto"], l["arxiv"]) for l in csv.DictReader(open(caminho, encoding="utf-8"))}


ABERTOS: Dict[str, Tuple[str, str]] = abertos()


def enderecos(c: Dict[str, str]) -> List[str]:
    lista: List[str] = []
    pdf, ax_s2 = ABERTOS.get(c["codigo"], ("", ""))
    if pdf:
        lista.append(pdf)
    if ax_s2:
        lista.append(f"https://arxiv.org/pdf/{ax_s2}")
    if c.get("url_aberta"):
        lista.append(c["url_aberta"])
    ax = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", c.get("url", "") + " " + c.get("url_aberta", ""))
    if ax:
        lista.append(f"https://arxiv.org/pdf/{ax.group(1)}")
    if c.get("doi"):
        lista.append("https://doi.org/" + c["doi"])
    if c.get("url"):
        lista.append(c["url"])
    vistos: List[str] = []
    # A página do Semantic Scholar só traz resumo e metadados; o PDF aberto que ela indica já entra
    # pelo abertos.csv.
    for u in lista:
        if u and u not in vistos and "youtube.com" not in u and "semanticscholar.org/paper" not in u:
            vistos.append(u)
    return vistos


def main() -> None:
    codigos = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    saida = sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    candidatos = {c["codigo"]: c for c in csv.DictReader(open(os.path.join(RAIZ, "candidatos.csv"), encoding="utf-8"))}
    registro = os.path.join(saida, "textos.csv")
    feitos = set()
    if os.path.exists(registro):
        feitos = {l["codigo"] for l in csv.DictReader(open(registro, encoding="utf-8"))}
    with open(registro, "a", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        if not feitos:
            escritor.writerow(["codigo", "resultado", "endereco", "caracteres", "data"])
        for cod in codigos:
            if cod in feitos or cod not in candidatos:
                continue
            obtido, como, usado = None, "sem endereço", ""
            for url in enderecos(candidatos[cod]):
                obtido, como = obter(url)
                usado = url
                if obtido and cod.startswith("F") and not artigo_completo(obtido):
                    obtido, como = None, "só a página do editor ou o resumo"
                if obtido:
                    break
                time.sleep(1)
            data = time.strftime("%Y-%m-%d")
            if obtido:
                with open(os.path.join(saida, f"{cod}.txt"), "w", encoding="utf-8") as t:
                    t.write(f"FONTE: {usado} | ACESSO: {data} | OBTIDO: {como}\n\n{obtido}")
            escritor.writerow([cod, como if obtido else f"falha: {como}", usado, len(obtido or ""), data])
            f.flush()
            print(cod, como if obtido else f"FALHA {como}", usado[:80], flush=True)
            time.sleep(1)


if __name__ == "__main__":
    main()
