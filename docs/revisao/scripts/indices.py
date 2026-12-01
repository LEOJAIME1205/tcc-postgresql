"""Consultas aos índices da revisão multivocal (docs/protocolo-mlr.md, seções 3 e 11).

Só biblioteca padrão. Cada função devolve os registros na ordem em que o índice os devolve,
normalizados no mesmo formato, e pausa entre as requisições para não pesar sobre o serviço.

- OpenAlex: busca booleana em título e resumo (`title_and_abstract.search`), sem prefixo.
- Semantic Scholar: busca em massa (`/paper/search/bulk`), com `+`, `|`, aspas e prefixo `*`.
- arXiv: API oficial, campos `ti:` e `abs:`, período por `submittedDate`.
- IEEE Xplore: a mesma consulta que a página de busca do site faz, no campo All Metadata.
"""

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any, Callable, Dict, List, Optional

AGENTE: str = "revisao-literatura/1.0"
Registro = Dict[str, Any]


def _pedir(url: str, corpo: Optional[bytes] = None, cabecalhos: Optional[Dict[str, str]] = None,
           tentativas: int = 8) -> bytes:
    """GET (ou POST, com corpo), repetindo com espera crescente em 429 e erros 5xx."""
    espera = 2.0
    for tentativa in range(tentativas):
        pedido = urllib.request.Request(url, data=corpo, headers={"User-Agent": AGENTE, **(cabecalhos or {})})
        try:
            with urllib.request.urlopen(pedido, timeout=60) as resposta:
                return resposta.read()
        except urllib.error.HTTPError as erro:
            if erro.code in (429, 500, 502, 503, 504) and tentativa < tentativas - 1:
                time.sleep(espera)
                espera = min(espera * 2, 60.0)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if tentativa < tentativas - 1:
                time.sleep(espera)
                espera = min(espera * 2, 60.0)
                continue
            raise
    raise RuntimeError(f"sem resposta: {url}")


def _json(url: str, corpo: Optional[bytes] = None, cabecalhos: Optional[Dict[str, str]] = None) -> Any:
    return json.loads(_pedir(url, corpo, cabecalhos).decode("utf-8"))


def _registro(fonte: str, posicao: int, **campos: Any) -> Registro:
    base: Registro = {"fonte": fonte, "posicao": posicao, "id_fonte": "", "titulo": "", "ano": None,
                      "data": "", "tipo": "", "veiculo": "", "doi": "", "url": "", "resumo": "",
                      "autores": "", "url_aberta": ""}
    base.update({k: v for k, v in campos.items() if v is not None})
    if base["doi"]:
        base["doi"] = str(base["doi"]).lower().removeprefix("https://doi.org/")
    return base


# --- OpenAlex ---------------------------------------------------------------------------------

def _resumo_openalex(invertido: Optional[Dict[str, List[int]]]) -> str:
    if not invertido:
        return ""
    posicoes = {p: palavra for palavra, lista in invertido.items() for p in lista}
    return " ".join(posicoes[p] for p in sorted(posicoes))


CAMPOS_OPENALEX: str = ("id,doi,display_name,publication_year,publication_date,type,primary_location,"
                         "abstract_inverted_index,authorships,best_oa_location")


def _registro_openalex(w: Dict[str, Any], posicao: int) -> Registro:
    local = w.get("primary_location") or {}
    fonte = local.get("source") or {}
    aberta = w.get("best_oa_location") or {}
    return _registro(
        "openalex", posicao, id_fonte=w["id"].rsplit("/", 1)[-1],
        titulo=w.get("display_name") or "", ano=w.get("publication_year"),
        data=w.get("publication_date") or "", tipo=w.get("type") or "",
        veiculo=fonte.get("display_name") or "", doi=w.get("doi") or "",
        url=local.get("landing_page_url") or w.get("doi") or w["id"],
        resumo=_resumo_openalex(w.get("abstract_inverted_index")),
        autores="; ".join(a["author"]["display_name"] for a in w.get("authorships", [])[:8]),
        url_aberta=aberta.get("pdf_url") or aberta.get("landing_page_url") or "",
        tipo_veiculo=fonte.get("type") or "", editora=fonte.get("host_organization_name") or "")


def _url_openalex(parametros: Dict[str, Any]) -> str:
    """URL da API do OpenAlex; com OPENALEX_API_KEY no ambiente, a chave vai junto."""
    chave = os.environ.get("OPENALEX_API_KEY")
    return "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {**parametros, **({"api_key": chave} if chave else {})})


def _paginas_openalex(filtro: str, campos: str, pausa_s: float) -> List[Dict[str, Any]]:
    """Todas as obras de um filtro, por número de página (o cursor exige chave de API), até o
    limite de 10.000 resultados dessa paginação."""
    obras: List[Dict[str, Any]] = []
    pagina = 1
    while True:
        dados = _json(_url_openalex({"filter": filtro, "per_page": 200, "page": pagina, "select": campos}))
        obras.extend(dados["results"])
        time.sleep(pausa_s)
        if len(obras) >= int(dados["meta"]["count"]) or not dados["results"]:
            return obras
        pagina += 1


def openalex(consulta: str, desde: int = 2010, ate: Optional[int] = None,
             pausa_s: float = 1.2) -> List[Registro]:
    """Todos os resultados de `consulta` em título e resumo, do mais relevante ao menos.

    A paginação por número pode trocar a ordem de obras empatadas entre uma página e outra. Por
    isso a contagem por ano, pedida numa requisição só, é comparada com o que veio, e os anos que
    não batem são buscados de novo, inteiros. A pausa de 1,2 s respeita o limite do OpenAlex para
    buscas booleanas longas."""
    ate = ate or int(time.strftime("%Y"))
    base = f"title_and_abstract.search:{consulta},publication_year:{desde}-{ate}"
    grupos = _json(_url_openalex({"filter": base, "group_by": "publication_year"}))["group_by"]
    esperado = {int(g["key"]): int(g["count"]) for g in grupos}
    time.sleep(pausa_s)
    obras = _paginas_openalex(base, CAMPOS_OPENALEX, pausa_s)
    por_id = {w["id"]: w for w in obras}
    for ano, contagem in esperado.items():
        if sum(1 for w in por_id.values() if w.get("publication_year") == ano) != contagem:
            for w in _paginas_openalex(f"title_and_abstract.search:{consulta},publication_year:{ano}",
                                       CAMPOS_OPENALEX, pausa_s):
                if w["id"] not in por_id:
                    por_id[w["id"]] = w
                    obras.append(w)
    vistos: set[str] = set()
    registros: List[Registro] = []
    for w in obras:
        if w["id"] not in vistos:
            vistos.add(w["id"])
            registros.append(_registro_openalex(w, len(registros) + 1))
    if len(registros) != sum(esperado.values()):
        raise RuntimeError(f"OpenAlex devolveu {len(registros)} obras distintas, e o total é {sum(esperado.values())}")
    return registros


def openalex_contagem(consulta: str, desde: str = "2010-01-01") -> int:
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"filter": f"title_and_abstract.search:{consulta},from_publication_date:{desde}", "per_page": 1,
         "select": "id"})
    return int(_json(url)["meta"]["count"])


def openalex_obra(identificador: str, campos: str = "id,doi,display_name,publication_year,referenced_works,"
                  "cited_by_count") -> Dict[str, Any]:
    """Uma obra pelo identificador do OpenAlex (W...) ou pelo DOI (doi:10...)."""
    url = f"https://api.openalex.org/works/{urllib.parse.quote(identificador, safe=':/')}?select={campos}"
    return dict(_json(url))


def openalex_filtro(filtro: str, campos: str = CAMPOS_OPENALEX, pausa_s: float = 0.3) -> List[Dict[str, Any]]:
    """Todas as obras de um filtro qualquer (por exemplo, `cites:W123` no snowballing)."""
    return _paginas_openalex(filtro, campos, pausa_s)


# --- Semantic Scholar -------------------------------------------------------------------------

def semantic_scholar(consulta: str, anos: str = "2010-", pausa_s: float = 1.5) -> List[Registro]:
    """Todos os resultados da busca em massa, na ordem devolvida (sem ranking de relevância)."""
    campos = "paperId,externalIds,title,abstract,year,publicationDate,venue,publicationTypes,openAccessPdf,url,authors"
    registros: List[Registro] = []
    token: Optional[str] = None
    while True:
        parametros = {"query": consulta, "year": anos, "fields": campos}
        if token:
            parametros["token"] = token
        dados = _json("https://api.semanticscholar.org/graph/v1/paper/search/bulk?"
                      + urllib.parse.urlencode(parametros))
        for p in dados.get("data", []):
            ids = p.get("externalIds") or {}
            aberta = p.get("openAccessPdf") or {}
            registros.append(_registro(
                "semanticscholar", len(registros) + 1, id_fonte=p.get("paperId") or "",
                titulo=p.get("title") or "", ano=p.get("year"), data=p.get("publicationDate") or "",
                tipo=",".join(p.get("publicationTypes") or []), veiculo=p.get("venue") or "",
                doi=ids.get("DOI") or "", url=p.get("url") or "", resumo=p.get("abstract") or "",
                autores="; ".join(a.get("name", "") for a in (p.get("authors") or [])[:8]),
                url_aberta=aberta.get("url") or "", arxiv=ids.get("ArXiv") or "", dblp=ids.get("DBLP") or ""))
        token = dados.get("token")
        time.sleep(pausa_s)
        if not token:
            return registros


# --- arXiv ------------------------------------------------------------------------------------

ATOM: Dict[str, str] = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom",
                        "os": "http://a9.com/-/spec/opensearch/1.1/"}


def arxiv(consulta: str, desde: str = "201001010000", ate: str = "209912312359",
          por_pagina: int = 200, pausa_s: float = 3.5) -> List[Registro]:
    """Todos os resultados, por relevância, com o período de submissão aplicado na consulta."""
    completa = f"({consulta}) AND submittedDate:[{desde} TO {ate}]"
    registros: List[Registro] = []
    inicio = 0
    while True:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": completa, "start": inicio, "max_results": por_pagina,
             "sortBy": "relevance", "sortOrder": "descending"})
        raiz = ET.fromstring(_pedir(url))
        total = int(raiz.findtext("os:totalResults", default="0", namespaces=ATOM))
        entradas = raiz.findall("a:entry", ATOM)
        for e in entradas:
            ident = (e.findtext("a:id", default="", namespaces=ATOM) or "").rsplit("/abs/", 1)[-1]
            publicado = e.findtext("a:published", default="", namespaces=ATOM)
            registros.append(_registro(
                "arxiv", len(registros) + 1, id_fonte=ident,
                titulo=re.sub(r"\s+", " ", e.findtext("a:title", default="", namespaces=ATOM)).strip(),
                ano=int(publicado[:4]) if publicado else None, data=publicado[:10], tipo="preprint",
                veiculo="arXiv", doi=e.findtext("arxiv:doi", default="", namespaces=ATOM),
                url=f"https://arxiv.org/abs/{ident}",
                resumo=re.sub(r"\s+", " ", e.findtext("a:summary", default="", namespaces=ATOM)).strip(),
                autores="; ".join(a.findtext("a:name", default="", namespaces=ATOM)
                                  for a in e.findall("a:author", ATOM)[:8]),
                url_aberta=f"https://arxiv.org/pdf/{ident}"))
        inicio += len(entradas)
        time.sleep(pausa_s)
        if not entradas or inicio >= total:
            return registros


# --- IEEE Xplore ------------------------------------------------------------------------------

def ieee(consulta: str, desde: int = 2010, ate: int = 2026, por_pagina: int = 100,
         pausa_s: float = 4.0) -> List[Registro]:
    """A busca da página do IEEE Xplore (command search), página a página.

    A resposta traz informações da sessão (como o endereço IP), que não são gravadas."""
    registros: List[Registro] = []
    pagina = 1
    cabecalhos = {"Content-Type": "application/json", "Accept": "application/json, text/plain, */*",
                  "Origin": "https://ieeexplore.ieee.org",
                  "Referer": "https://ieeexplore.ieee.org/search/searchresult.jsp",
                  "User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
    while True:
        corpo = json.dumps({"queryText": consulta, "highlight": False, "returnType": "SEARCH",
                            "matchPubs": True, "rowsPerPage": por_pagina, "pageNumber": pagina,
                            "ranges": [f"{desde}_{ate}_Year"]}).encode("utf-8")
        dados = _json("https://ieeexplore.ieee.org/rest/search", corpo, cabecalhos)
        for r in dados.get("records", []):
            numero = str(r.get("articleNumber") or "")
            registros.append(_registro(
                "ieee", len(registros) + 1, id_fonte=numero,
                titulo=re.sub(r"<[^>]+>", "", r.get("articleTitle") or ""),
                ano=int(r["publicationYear"]) if str(r.get("publicationYear", "")).isdigit() else None,
                data=r.get("publicationDate") or "", tipo=r.get("contentType") or "",
                veiculo=re.sub(r"<[^>]+>", "", r.get("publicationTitle") or ""), doi=r.get("doi") or "",
                url=f"https://ieeexplore.ieee.org/document/{numero}" if numero else "",
                resumo=re.sub(r"<[^>]+>", "", r.get("abstract") or ""),
                autores="; ".join(a.get("preferredName", "") for a in (r.get("authors") or [])[:8]),
                acesso=(r.get("accessType") or {}).get("type") or ""))
        total_paginas = int(dados.get("totalPages") or 0)
        if pagina >= total_paginas or not dados.get("records"):
            return registros
        pagina += 1
        time.sleep(pausa_s)


# --- YouTube ----------------------------------------------------------------------------------

def _secoes(dados: Any) -> List[Dict[str, Any]]:
    """As seções da lista principal: as da página inicial ou as acrescentadas pela continuação."""
    try:
        return list(dados["contents"]["twoColumnSearchResultsRenderer"]["primaryContents"]
                    ["sectionListRenderer"]["contents"])
    except (KeyError, TypeError):
        pass
    for comando in dados.get("onResponseReceivedCommands", []):
        acao = comando.get("appendContinuationItemsAction")
        if acao:
            return list(acao.get("continuationItems", []))
    return []


def _videos(dados: Any, saida: List[Dict[str, Any]]) -> None:
    """Os vídeos da lista principal (videoRenderer direto na seção), na ordem; prateleiras de
    Shorts e de sugestões ficam fora."""
    for secao in _secoes(dados):
        for item in secao.get("itemSectionRenderer", {}).get("contents", []):
            if "videoRenderer" in item:
                saida.append(item["videoRenderer"])


def _texto(campo: Any) -> str:
    if not isinstance(campo, dict):
        return ""
    if "simpleText" in campo:
        return str(campo["simpleText"])
    return "".join(str(r.get("text", "")) for r in campo.get("runs", []))


def _continuacao(dados: Any) -> Optional[str]:
    """O token da próxima página da lista principal, no último item das seções."""
    for secao in reversed(_secoes(dados)):
        item = secao.get("continuationItemRenderer")
        if item:
            return str(item["continuationEndpoint"]["continuationCommand"]["token"])
    return None


def youtube(consulta: str, minimo: int = 100, pausa_s: float = 4.0) -> List[Registro]:
    """Os primeiros `minimo` vídeos da busca do YouTube em inglês, como a página de resultados.

    A primeira página vem do HTML (ytInitialData); as seguintes, do mesmo pedido de continuação
    que a página faz ao rolar."""
    cabecalhos = {"Accept-Language": "en-US,en;q=0.9", "User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
    url = "https://www.youtube.com/results?" + urllib.parse.urlencode(
        {"search_query": consulta, "hl": "en", "gl": "US", "persist_hl": 1, "persist_gl": 1})
    html = _pedir(url, cabecalhos=cabecalhos).decode("utf-8", errors="replace")
    inicial = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    chave = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html)
    versao = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', html)
    if not (inicial and chave and versao):
        raise RuntimeError("página de resultados do YouTube sem os dados esperados")
    dados: Any = json.loads(inicial.group(1))
    brutos: List[Dict[str, Any]] = []
    while True:
        _videos(dados, brutos)
        token = _continuacao(dados)
        if len(brutos) >= minimo or not token:
            break
        time.sleep(pausa_s)
        corpo = json.dumps({"context": {"client": {"clientName": "WEB", "clientVersion": versao.group(1),
                                                   "hl": "en", "gl": "US"}},
                            "continuation": token}).encode("utf-8")
        dados = _json(f"https://www.youtube.com/youtubei/v1/search?key={chave.group(1)}&prettyPrint=false",
                      corpo, {**cabecalhos, "Content-Type": "application/json"})
    registros: List[Registro] = []
    vistos: set[str] = set()
    for v in brutos:
        ident = str(v.get("videoId") or "")
        if not ident or ident in vistos:
            continue
        vistos.add(ident)
        registros.append(_registro(
            "youtube", len(registros) + 1, id_fonte=ident, titulo=_texto(v.get("title")),
            data=_texto(v.get("publishedTimeText")), tipo="video",
            veiculo=_texto(v.get("ownerText")), url=f"https://www.youtube.com/watch?v={ident}",
            resumo=" ".join(_texto(s.get("snippetText")) for s in v.get("detailedMetadataSnippets", [])),
            duracao=_texto(v.get("lengthText")), visualizacoes=_texto(v.get("viewCountText"))))
    return registros


BUSCADORES: Dict[str, Callable[[str], List[Registro]]] = {
    "openalex": openalex, "semanticscholar": semantic_scholar, "arxiv": arxiv, "ieee": ieee,
    "youtube": youtube,
}
