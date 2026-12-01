"""Snowballing das fontes formais incluídas: uma iteração para trás e para frente (protocolo,
seções 3.2 e 11, item 3; Wohlin, 2014).

    python3 snowball.py <códigos das sementes.txt> [openalex|semanticscholar ...]

Para cada semente (fonte formal incluída na leitura completa):
- OpenAlex: a obra pelo DOI (ou pelo título exato), as referências (`referenced_works`, para trás)
  e as obras que a citam (filtro `cites:`, para frente);
- Semantic Scholar: `/paper/{id}/references` e `/paper/{id}/citations`, que completam o OpenAlex.

Grava docs/revisao/buscas/snowball-tras.jsonl e snowball-frente.jsonl, um registro por obra
achada, com a semente no campo `string`, no mesmo formato das buscas; montar.py junta tudo e
remove as duplicatas. As obras já presentes no conjunto saem ali, como duplicatas; as novas vão
para a triagem por título e resumo, com os mesmos critérios.
"""

import csv
import json
import os
import re
import sys
import time
import urllib.parse
from typing import Any, Dict, List, Optional

import indices
from indices import _json, _registro, _registro_openalex, CAMPOS_OPENALEX

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S2: str = "https://api.semanticscholar.org/graph/v1/paper/"
CAMPOS_S2: str = "title,year,externalIds,abstract,url,venue,authors,openAccessPdf,publicationDate"


def normal(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def obra_openalex(c: Dict[str, str]) -> Optional[Dict[str, Any]]:
    campos = "id,doi,display_name,publication_year,referenced_works,cited_by_count"
    if c["doi"]:
        try:
            return indices.openalex_obra("doi:" + c["doi"], campos)
        except Exception:
            pass
    filtro = urllib.parse.quote(f"title.search:{normal(c['titulo'])}")
    try:
        dados = _json(f"https://api.openalex.org/works?filter={filtro}&per-page=5&select={campos}")
    except Exception:
        return None
    for w in dados.get("results", []):
        if normal(w.get("display_name") or "") == normal(c["titulo"]):
            return w
    return None


def openalex_lista(ids: List[str]) -> List[Dict[str, Any]]:
    obras: List[Dict[str, Any]] = []
    for i in range(0, len(ids), 50):
        filtro = "openalex_id:" + "|".join(w.rsplit("/", 1)[-1] for w in ids[i:i + 50])
        obras.extend(indices.openalex_filtro(filtro, CAMPOS_OPENALEX, 1.2))
    return obras


def registro_s2(p: Dict[str, Any], posicao: int) -> Dict[str, Any]:
    ext = p.get("externalIds") or {}
    return _registro("semanticscholar", posicao, id_fonte=p.get("paperId") or "", titulo=p.get("title") or "",
                     ano=p.get("year"), data=p.get("publicationDate") or "", veiculo=p.get("venue") or "",
                     doi=ext.get("DOI") or "", arxiv=ext.get("ArXiv") or "",
                     url=p.get("url") or "", resumo=p.get("abstract") or "",
                     autores="; ".join(a.get("name", "") for a in (p.get("authors") or [])[:8]),
                     url_aberta=(p.get("openAccessPdf") or {}).get("url") or "")


def s2_id(c: Dict[str, str]) -> Optional[str]:
    achado = re.search(r"semanticscholar\.org/paper/([0-9a-f]{40})", c["url"])
    if achado:
        return achado.group(1)
    if c["doi"]:
        return "DOI:" + c["doi"]
    # Artigo achado pela busca web, sem identificador: pelo título exato.
    try:
        dados = _json(f"{S2}search/match?query={urllib.parse.quote(c['titulo'])}&fields=title")
        melhor = (dados.get("data") or [{}])[0]
        if normal(melhor.get("title") or "") == normal(c["titulo"]):
            return melhor["paperId"]
    except Exception:
        pass
    return None


def s2_vizinhos(ident: str, direcao: str) -> List[Dict[str, Any]]:
    chave = "citedPaper" if direcao == "references" else "citingPaper"
    saida: List[Dict[str, Any]] = []
    deslocamento = 0
    while True:
        url = (f"{S2}{urllib.parse.quote(ident, safe=':')}/{direcao}?fields={CAMPOS_S2}"
               f"&limit=1000&offset={deslocamento}")
        try:
            dados = _json(url)
        except Exception:
            return saida
        lote = [d[chave] for d in dados.get("data") or [] if d.get(chave) and d[chave].get("title")]
        saida.extend(lote)
        time.sleep(1.5)
        if "next" not in dados or not dados.get("data"):
            return saida
        deslocamento = dados["next"]


def main() -> None:
    sementes = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    meios = sys.argv[2:] or ["openalex", "semanticscholar"]
    candidatos = {c["codigo"]: c for c in csv.DictReader(open(os.path.join(RAIZ, "candidatos.csv"), encoding="utf-8"))}
    data = time.strftime("%Y-%m-%d")
    saidas = {d: open(os.path.join(RAIZ, "buscas", f"snowball-{d}.jsonl"), "a", encoding="utf-8")
              for d in ("tras", "frente")}
    resumo: List[List[Any]] = []
    for cod in sementes:
        c = candidatos[cod]
        achados: Dict[str, List[Dict[str, Any]]] = {"tras": [], "frente": []}
        if "openalex" in meios:
            w = obra_openalex(c)
            if w:
                wid = w["id"].rsplit("/", 1)[-1]
                achados["tras"] += [_registro_openalex(o, 0) for o in openalex_lista(w.get("referenced_works") or [])]
                achados["frente"] += [_registro_openalex(o, 0) for o in
                                      indices.openalex_filtro(f"cites:{wid}", CAMPOS_OPENALEX, 1.2)]
        if "semanticscholar" in meios:
            ident = s2_id(c)
            if ident:
                achados["tras"] += [registro_s2(p, 0) for p in s2_vizinhos(ident, "references")]
                achados["frente"] += [registro_s2(p, 0) for p in s2_vizinhos(ident, "citations")]
        for direcao, lista in achados.items():
            for n, r in enumerate(lista, start=1):
                r.update({"posicao": n, "string": cod, "pagina": f"{r['fonte']}-{direcao}", "consulta": f"{direcao} de {cod}",
                          "data": data})
                saidas[direcao].write(json.dumps(r, ensure_ascii=False) + "\n")
            saidas[direcao].flush()
        resumo.append([cod, len(achados["tras"]), len(achados["frente"])])
        print(cod, "para trás:", len(achados["tras"]), "para frente:", len(achados["frente"]), flush=True)
    with open(os.path.join(RAIZ, "buscas", "consultas.csv"), "a", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        for cod, tras, frente in resumo:
            escritor.writerow([data, "snowball", cod, f"referências e citações de {cod} ({'+'.join(meios)})",
                               tras + frente])


if __name__ == "__main__":
    main()
