"""Junta os resultados de todas as buscas e remove as duplicatas (protocolo, seções 4 e 8).

    python3 montar.py

Lê docs/revisao/buscas/*.jsonl e grava:
- docs/revisao/buscas.csv: uma linha por resultado de cada consulta, com o meio, a string, a
  página e a posição, e o código da fonte única a que ele pertence;
- docs/revisao/candidatos.csv: uma linha por fonte única, com os meios e as strings em que
  apareceu e os metadados mais completos entre as versões.

Duplicatas: mesmo DOI, mesmo identificador do arXiv, mesmo endereço normalizado, mesmo vídeo, ou
mesmo título normalizado com o mesmo ano (ou sem ano de um dos lados). O código de cada fonte
única é estável entre execuções: F (meio formal) ou C (cinzenta) seguido de um hash curto da
chave principal; e o resultado que já tinha código na execução anterior (buscas.csv) o mantém,
para que novas buscas e o snowballing não renumerem as fontes já triadas.
"""

import csv
import glob
import hashlib
import json
import os
import re
import unicodedata
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlsplit, urlunsplit

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUSCAS: str = os.path.join(RAIZ, "buscas")
FORMAIS: Tuple[str, ...] = ("openalex", "semanticscholar", "ieee", "snowball")


def codigos_anteriores() -> Dict[Tuple[str, str, str, str], str]:
    """Código já atribuído a cada resultado (meio, string, página, posição) na execução anterior."""
    caminho = os.path.join(RAIZ, "buscas.csv")
    if not os.path.exists(caminho):
        return {}
    return {(l["meio"], l["string"], l["pagina"], l["posicao"]): l["codigo"]
            for l in csv.DictReader(open(caminho, encoding="utf-8"))}


def titulo_normal(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", sem_acento.lower()).strip()


def url_normal(url: str) -> str:
    if not url:
        return ""
    partes = urlsplit(url.strip())
    hospedeiro = partes.netloc.lower().removeprefix("www.").removeprefix("m.")
    caminho = re.sub(r"/+$", "", partes.path)
    caminho = re.sub(r"\.md$", "", caminho)  # versões em Markdown das mesmas páginas
    consulta = ""
    if "youtube.com" in hospedeiro:
        v = re.search(r"(?:^|&)v=([A-Za-z0-9_-]{11})", partes.query)
        consulta = f"v={v.group(1)}" if v else ""
    elif hospedeiro.endswith("medium.com") or "?p=" in url:
        consulta = partes.query if "?p=" in url else ""
    return urlunsplit(("https", hospedeiro, caminho.lower(), consulta, ""))


def arxiv_id(registro: Dict[str, Any]) -> str:
    for campo in ("arxiv", "id_fonte", "url"):
        valor = str(registro.get(campo) or "")
        achado = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", valor)
        if achado and (campo == "arxiv" or "arxiv" in valor or registro.get("fonte") == "arxiv"):
            return achado.group(1)
    return ""


def ler_resultados() -> List[Dict[str, Any]]:
    resultados: List[Dict[str, Any]] = []
    for caminho in sorted(glob.glob(os.path.join(BUSCAS, "*.jsonl"))):
        meio = os.path.basename(caminho).split("-")[0]
        with open(caminho, encoding="utf-8") as f:
            for linha in f:
                r = json.loads(linha)
                r["meio"] = meio
                resultados.append(r)
    return resultados


class Uniao:
    """Conjuntos disjuntos para juntar os resultados que são a mesma fonte."""

    def __init__(self, n: int) -> None:
        self.pai = list(range(n))

    def achar(self, i: int) -> int:
        while self.pai[i] != i:
            self.pai[i] = self.pai[self.pai[i]]
            i = self.pai[i]
        return i

    def unir(self, a: int, b: int) -> None:
        ra, rb = self.achar(a), self.achar(b)
        if ra != rb:
            self.pai[max(ra, rb)] = min(ra, rb)


def chaves(r: Dict[str, Any]) -> List[str]:
    saida: List[str] = []
    doi = str(r.get("doi") or "").lower().strip()
    if doi:
        saida.append("doi:" + doi)
    ax = arxiv_id(r)
    if ax:
        saida.append("arxiv:" + ax)
    if r["meio"] in ("web", "youtube", "links"):
        u = url_normal(str(r.get("url") or ""))
        if u:
            saida.append("url:" + u)
    t = titulo_normal(str(r.get("titulo") or ""))
    if r["meio"] not in ("web", "links") and len(t) >= 25:  # títulos da web são pouco confiáveis
        saida.append("titulo:" + t)
    return saida


def agrupar(resultados: List[Dict[str, Any]]) -> List[List[int]]:
    uniao = Uniao(len(resultados))
    dono: Dict[str, int] = {}
    for i, r in enumerate(resultados):
        for chave in chaves(r):
            if chave in dono:
                uniao.unir(dono[chave], i)
            else:
                dono[chave] = i
    grupos: Dict[int, List[int]] = {}
    for i in range(len(resultados)):
        grupos.setdefault(uniao.achar(i), []).append(i)
    return list(grupos.values())


def melhor(valores: List[Any]) -> Any:
    preenchidos = [v for v in valores if v not in (None, "")]
    return max(preenchidos, key=lambda v: len(str(v))) if preenchidos else ""


def codigo(grupo: List[Dict[str, Any]]) -> str:
    formal = any(r["meio"] in FORMAIS for r in grupo)
    referencia = sorted(c for r in grupo for c in chaves(r))
    base = referencia[0] if referencia else json.dumps(grupo[0], sort_keys=True)
    return ("F" if formal else "C") + hashlib.sha1(base.encode()).hexdigest()[:7]


def main() -> None:
    resultados = ler_resultados()
    grupos = agrupar(resultados)
    anteriores = codigos_anteriores()
    caminho_dup = os.path.join(RAIZ, "decisoes", "duplicatas-texto.csv")
    duplicatas = {l["codigo"] for l in csv.DictReader(open(caminho_dup, encoding="utf-8"))} if os.path.exists(caminho_dup) else set()
    usados = set(anteriores.values())
    unidos: List[Tuple[str, str]] = []
    linhas_busca: List[Dict[str, Any]] = []
    candidatos: List[Dict[str, Any]] = []
    for indices_grupo in grupos:
        grupo = [resultados[i] for i in indices_grupo]
        # Uma fonte já triada mantém o código, mesmo que um resultado novo traga outra chave (um
        # DOI, por exemplo). Se o resultado novo junta duas fontes antes separadas, fica o código
        # mais frequente e o outro é registrado como unido (duplicata, E3).
        velhos: Dict[str, int] = {}
        for r in grupo:
            chave = (r["meio"], str(r.get("string", "")), str(r.get("pagina", "")), str(r.get("posicao", "")))
            if chave in anteriores:
                velhos[anteriores[chave]] = velhos.get(anteriores[chave], 0) + 1
        if velhos:
            # Fica o código que não saiu como duplicata (a versão lida), depois o mais frequente.
            cod = sorted(velhos, key=lambda k: (k in duplicatas, -velhos[k], k))[0]
            unidos.extend((cod, outro) for outro in velhos if outro != cod)
        else:
            cod = codigo(grupo)
            if cod in usados:
                cod = cod[0] + hashlib.sha1((cod + "|novo").encode()).hexdigest()[:7]
        for r in grupo:
            linhas_busca.append({"codigo": cod, "meio": r["meio"], "string": r.get("string", ""),
                                 "pagina": r.get("pagina", ""), "posicao": r.get("posicao", ""),
                                 "consulta": r.get("consulta", ""), "data": r.get("data", ""),
                                 "titulo": r.get("titulo", ""), "url": r.get("url", ""),
                                 "doi": r.get("doi", ""), "ano": r.get("ano", "")})
        formais = [r for r in grupo if r["meio"] in FORMAIS + ("arxiv",)]
        fonte_meta = formais or grupo
        candidatos.append({
            "codigo": cod,
            "meios": "|".join(sorted({r["meio"] for r in grupo})),
            "strings": "|".join(sorted({str(r.get("string", "")) for r in grupo})),
            "ocorrencias": len(grupo),
            "titulo": melhor([r.get("titulo") for r in fonte_meta]),
            "ano": melhor([r.get("ano") for r in fonte_meta]),
            "tipo": melhor([r.get("tipo") for r in fonte_meta]),
            "veiculo": melhor([r.get("veiculo") for r in fonte_meta]),
            "tipo_veiculo": melhor([r.get("tipo_veiculo") for r in fonte_meta]),
            "doi": melhor([r.get("doi") for r in grupo]),
            "url": melhor([r.get("url") for r in fonte_meta]),
            "url_aberta": melhor([r.get("url_aberta") for r in grupo]),
            "autores": melhor([r.get("autores") for r in fonte_meta]),
            "resumo": melhor([r.get("resumo") for r in grupo]),
            "duracao": melhor([r.get("duracao") for r in grupo]),
        })
    candidatos.sort(key=lambda c: c["codigo"])
    def numero(valor: Any) -> Tuple[int, str]:
        texto = str(valor or "")
        return (int(texto), "") if texto.isdigit() else (0, texto)

    linhas_busca.sort(key=lambda r: (r["meio"], r["string"], numero(r["pagina"]), numero(r["posicao"])))
    for nome, linhas in (("buscas.csv", linhas_busca), ("candidatos.csv", candidatos)):
        with open(os.path.join(RAIZ, nome), "w", newline="", encoding="utf-8") as f:
            escritor = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
            escritor.writeheader()
            escritor.writerows(linhas)
    if unidos:
        with open(os.path.join(RAIZ, "decisoes", "codigos-unidos.csv"), "w", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            escritor.writerow(["codigo_mantido", "codigo_unido"])
            escritor.writerows(sorted(set(unidos)))
        print("fontes antes separadas que um resultado novo juntou:", len(set(unidos)))
    por_meio: Dict[str, int] = {}
    for r in resultados:
        por_meio[r["meio"]] = por_meio.get(r["meio"], 0) + 1
    print("resultados por meio:", por_meio, "| total:", len(resultados))
    print("fontes únicas:", len(candidatos), "| formais:", sum(1 for c in candidatos if c["codigo"].startswith("F")),
          "| cinzentas:", sum(1 for c in candidatos if c["codigo"].startswith("C")))


if __name__ == "__main__":
    main()
