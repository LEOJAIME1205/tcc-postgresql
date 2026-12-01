"""Referências das fontes incluídas e lista das pendentes de texto (protocolo, seções 6 e 11).

    python3 bib.py

Grava em docs/revisao/:
- referencias.bib: uma entrada por fonte que entra na síntese (extracao.csv), com a chave formada
  pelo sobrenome do primeiro autor, o ano e a primeira palavra significativa do título, e o código
  da fonte no campo `note`; as obras de fundamentação citadas no texto ficam em
  referencias-base.bib, escrito à mão;
- pendentes-capes.csv: as fontes formais que passaram pelo resumo e ficaram sem texto aberto, com
  título, ano, veículo, DOI e endereço, para a busca pelo Portal de Periódicos da CAPES.
"""

import csv
import os
import re
import unicodedata
from typing import Dict, List, Set

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAZIAS: Set[str] = {"a", "an", "the", "of", "on", "in", "for", "and", "to", "um", "uma", "o", "os", "as", "de",
                    "do", "da", "dos", "das", "e", "em", "para", "com", "why", "how", "what", "is", "are", "we"}


def ascii_(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


def escapa(texto: str) -> str:
    return texto.replace("&amp;", "&").replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")


def chave(autor: str, ano: str, titulo: str, usadas: Set[str]) -> str:
    sobrenome = re.sub(r"[^A-Za-z]", "", ascii_(autor.split(",")[0].split()[-1] if autor.strip() else "anon")).lower()
    palavra = next((w for w in re.findall(r"[a-z0-9]+", ascii_(titulo).lower()) if w not in VAZIAS), "x")
    base = f"{sobrenome or 'anon'}{ano or 'sd'}{palavra}"
    k, n = base, 1
    while k in usadas:
        n += 1
        k = f"{base}{n}"
    usadas.add(k)
    return k


def main() -> None:
    candidatos = {c["codigo"]: c for c in csv.DictReader(open(os.path.join(RAIZ, "candidatos.csv"), encoding="utf-8"))}
    usadas: Set[str] = set()
    entradas: List[str] = []
    for f in csv.DictReader(open(os.path.join(RAIZ, "extracao.csv"), encoding="utf-8")):
        c = candidatos.get(f["codigo"], {})
        autores_indice = [a.strip() for a in (c.get("autores") or "").split(";") if a.strip()]
        autoria = " and ".join(autores_indice) if (f["tipo"] == "formal" and autores_indice) else f["autoria"]
        primeiro = autores_indice[0] if autores_indice else re.split(r"[(,;]", f["autoria"] or "anon")[0]
        k = chave(primeiro, f["ano"], f["titulo"], usadas)
        campos: Dict[str, str] = {"title": "{" + escapa(f["titulo"]) + "}", "year": f["ano"]}
        if autoria:
            campos["author"] = "{" + escapa(autoria) + "}" if f["tipo"] != "formal" else escapa(autoria)
        if f["tipo"] == "formal":
            tipo = "article"
            if c.get("veiculo"):
                campos["journal"] = escapa(c["veiculo"])
            if c.get("doi"):
                campos["doi"] = c["doi"]
            else:
                campos["url"] = f["url"]
        else:
            tipo = "misc"
            campos["howpublished"] = r"\url{" + (f["endereco_lido"] or f["url"]) + "}"
            if f["data_acesso"]:
                campos["urldate"] = f["data_acesso"]
        campos["note"] = f"Fonte {f['codigo']} da revisão multivocal"
        corpo = ",\n".join(f"  {nome} = {{{valor}}}" if not valor.startswith("{") else f"  {nome} = {valor}"
                            for nome, valor in campos.items() if valor)
        entradas.append(f"@{tipo}{{{k},\n{corpo}\n}}")
    open(os.path.join(RAIZ, "referencias.bib"), "w", encoding="utf-8").write("\n\n".join(entradas) + "\n")

    textos = {}
    caminho = os.path.expanduser("~/tcc-revisao-textos/formal/textos.csv")
    if os.path.exists(caminho):
        textos = {l["codigo"]: l for l in csv.DictReader(open(caminho, encoding="utf-8")) if l["codigo"] != "codigo"}
    triagem = {l["codigo"]: l for l in csv.DictReader(open(os.path.join(RAIZ, "triagem.csv"), encoding="utf-8"))}
    with open(os.path.join(RAIZ, "pendentes-capes.csv"), "w", newline="", encoding="utf-8") as saida:
        escritor = csv.writer(saida)
        escritor.writerow(["codigo", "titulo", "ano", "veiculo", "doi", "endereco", "motivo"])
        n = 0
        for cod, t in sorted(triagem.items()):
            if t["tipo"] == "formal" and t["decisao_final"] == "pendente" and t["criterio"] == "I3":
                c = candidatos[cod]
                escritor.writerow([cod, c["titulo"], c["ano"], c["veiculo"], c["doi"], c["url"],
                                   textos.get(cod, {}).get("resultado", t["justificativa"])])
                n += 1
    print(f"{len(entradas)} entradas em referencias.bib; {n} formais pendentes de texto")


if __name__ == "__main__":
    main()
