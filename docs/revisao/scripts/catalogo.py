"""Catálogo de critérios da síntese (protocolo, seção 7, item 3).

    python3 catalogo.py

Lê criterios.csv (com `codigo_sintese` preenchido pela codificação), extracao.csv e
sintese/codigos.json, e grava em docs/revisao/:

- catalogo.csv: uma linha por critério, com o número de trechos e de fontes, as fontes por tipo,
  por nível da cinzenta, por evidência e por interesse declarado, a direção (fontes que favorecem
  consolidar, especializar ou dependem), o apoio ponderado pela qualidade, as cargas e o acordo
  entre a literatura formal e a cinzenta (QS6.4);
- catalogo-cargas.csv: critério × carga, com as fontes em cada direção (QS6.2);
- condicoes.csv: as condições e limiares declarados, por critério e carga (QS6.3).

Contagens por fonte, não por trecho: uma fonte que repete o critério conta uma vez em cada
direção que afirma. Peso de qualidade: nota da cinzenta / 19 e nota da formal / 5, de modo que as
duas fiquem entre 0 e 1. Acordo entre formal e cinzenta (QS6.4): compara a direção mais apontada
em cada lado, só quando cada lado tem ao menos três fontes no critério.
"""

import csv
import json
import os
from collections import defaultdict
from typing import Dict, List, Set

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRECOES: List[str] = ["consolidar", "especializar", "depende"]
MINIMO_LADO: int = 3  # fontes de cada lado (formal, cinzenta) para comparar as direções na QS6.4


def ler(nome: str) -> List[Dict[str, str]]:
    return list(csv.DictReader(open(os.path.join(RAIZ, nome), encoding="utf-8")))


def peso(fonte: Dict[str, str]) -> float:
    if not fonte["qualidade"]:
        return 0.0
    return float(fonte["qualidade"]) / (5.0 if fonte["tipo"] == "formal" else 19.0)


def maioria(contagem: Dict[str, int]) -> str:
    if not any(contagem.values()):
        return ""
    ordem = sorted(DIRECOES, key=lambda d: -contagem.get(d, 0))
    if contagem.get(ordem[0], 0) == contagem.get(ordem[1], 0):
        return "empate"
    return ordem[0]


def main() -> None:
    codigos = {c["codigo"]: c for c in json.load(open(os.path.join(RAIZ, "sintese", "codigos.json"), encoding="utf-8"))}
    fontes = {f["codigo"]: f for f in ler("extracao.csv")}
    trechos = [t for t in ler("criterios.csv") if t["codigo_sintese"] and t["codigo"] in fontes]
    for t in trechos:  # a direção revista na codificação, quando houver, prevalece
        t["direcao"] = t.get("direcao_revista") or t["direcao"]
    por_codigo: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for t in trechos:
        por_codigo[t["codigo_sintese"]].append(t)

    linhas: List[List[str]] = []
    linhas_cargas: List[List[str]] = []
    linhas_condicoes: List[List[str]] = []
    for cod in sorted(codigos):
        lista = por_codigo.get(cod, [])
        cods_fonte: Set[str] = {t["codigo"] for t in lista}
        direcoes_fonte: Dict[str, Set[str]] = defaultdict(set)  # fonte -> direções que afirma
        for t in lista:
            direcoes_fonte[t["codigo"]].add(t["direcao"])
        dir_total = {d: sum(1 for f in cods_fonte if d in direcoes_fonte[f]) for d in DIRECOES}
        dir_tipo = {tipo: {d: sum(1 for f in cods_fonte if fontes[f]["tipo"] == tipo and d in direcoes_fonte[f])
                           for d in DIRECOES} for tipo in ("formal", "cinzenta")}
        apoio = {d: round(sum(peso(fontes[f]) for f in cods_fonte if d in direcoes_fonte[f]), 2) for d in DIRECOES}
        tipos = defaultdict(int)
        niveis = defaultdict(int)
        evidencias = defaultdict(int)
        interesses = defaultdict(int)
        cargas: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))
        for f in cods_fonte:
            fonte = fontes[f]
            tipos[fonte["tipo"]] += 1
            if fonte["tipo"] == "cinzenta":
                niveis[fonte["nivel"] or "?"] += 1
            evidencias[fonte["evidencia"] or "?"] += 1
            interesses[fonte["interesse"] or "?"] += 1
            for carga in (fonte["carga"] or "geral").split("; "):
                for d in direcoes_fonte[f]:
                    cargas[carga][d].add(f)
        formal, cinzenta = maioria(dir_tipo["formal"]), maioria(dir_tipo["cinzenta"])
        # QS6.4: só se compara quando cada lado tem ao menos MINIMO_LADO fontes no critério.
        if tipos["formal"] < MINIMO_LADO or tipos["cinzenta"] < MINIMO_LADO:
            acordo = ("poucas formais" if tipos["formal"] < MINIMO_LADO else "") + \
                     (" e " if tipos["formal"] < MINIMO_LADO and tipos["cinzenta"] < MINIMO_LADO else "") + \
                     ("poucas cinzentas" if tipos["cinzenta"] < MINIMO_LADO else "")
        elif "empate" in (formal, cinzenta):
            acordo = "empate num dos lados"
        else:
            acordo = "acordo" if formal == cinzenta else "divergência"
        c = codigos[cod]
        linhas.append([
            cod, c["categoria"], c["criterio"], str(len(lista)), str(len(cods_fonte)),
            str(tipos["formal"]), str(tipos["cinzenta"]),
            "; ".join(f"{k}: {v}" for k, v in sorted(niveis.items())),
            "; ".join(f"{k}: {v}" for k, v in sorted(evidencias.items(), key=lambda x: -x[1])),
            "; ".join(f"{k}: {v}" for k, v in sorted(interesses.items(), key=lambda x: -x[1])),
            str(dir_total["consolidar"]), str(dir_total["especializar"]), str(dir_total["depende"]),
            str(apoio["consolidar"]), str(apoio["especializar"]), str(apoio["depende"]),
            "/".join(str(dir_tipo["formal"][d]) for d in DIRECOES),
            "/".join(str(dir_tipo["cinzenta"][d]) for d in DIRECOES),
            formal, cinzenta, acordo,
            "; ".join(f"{k}: {len(set().union(*v.values()))}" for k, v in
                      sorted(cargas.items(), key=lambda x: -len(set().union(*x[1].values())))),
        ])
        for carga, dirs in sorted(cargas.items()):
            linhas_cargas.append([cod, c["criterio"], carga] + [str(len(dirs.get(d, set()))) for d in DIRECOES])
        for t in lista:
            if t["condicao"].strip():
                fonte = fontes[t["codigo"]]
                linhas_condicoes.append([cod, c["criterio"], fonte["carga"], t["direcao"], t["condicao"],
                                         t["codigo"], fonte["tipo"], fonte["evidencia"]])

    def gravar(nome: str, cabecalho: List[str], corpo: List[List[str]]) -> None:
        with open(os.path.join(RAIZ, nome), "w", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            escritor.writerow(cabecalho)
            escritor.writerows(corpo)

    gravar("catalogo.csv", ["codigo", "categoria", "criterio", "trechos", "fontes", "formais", "cinzentas",
                            "niveis_cinzenta", "evidencia", "interesse", "fontes_consolidar", "fontes_especializar",
                            "fontes_depende", "apoio_consolidar", "apoio_especializar", "apoio_depende",
                            "formal_c/e/d", "cinzenta_c/e/d", "maioria_formal", "maioria_cinzenta", "qs64",
                            "cargas"], linhas)
    gravar("catalogo-cargas.csv", ["codigo", "criterio", "carga"] + [f"fontes_{d}" for d in DIRECOES], linhas_cargas)
    gravar("condicoes.csv", ["codigo", "criterio", "carga", "direcao", "condicao", "fonte", "tipo", "evidencia"],
           linhas_condicoes)
    # Versão legível: uma tabela por categoria, na ordem do livro de códigos.
    md = ["# Catálogo de critérios", "",
          "Gerado por `scripts/catalogo.py` a partir de `criterios.csv`, `extracao.csv` e `sintese/codigos.json`.",
          f"{len(trechos)} trechos de {len(fontes)} fontes. Contagens por fonte; C/E/D = fontes que favorecem "
          "consolidar, especializar ou dizem que depende; apoio = soma das notas de qualidade normalizadas "
          "(cinzenta/19, formal/5) das fontes em cada direção; QS6.4 compara a direção mais apontada nas "
          "fontes formais e nas cinzentas quando cada lado tem ao menos três fontes.", ""]
    categorias: List[str] = []
    for c in codigos.values():
        if c["categoria"] not in categorias:
            categorias.append(c["categoria"])
    por_cod = {l[0]: l for l in linhas}
    for cat in categorias:
        md += [f"## {cat}", "", "| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |",
               "|---|---|---|---|---|---|---|---|---|"]
        for cod, c in codigos.items():
            if c["categoria"] != cat:
                continue
            l = por_cod[cod]
            md.append(f"| {cod} | {l[2]} | {l[4]} ({l[5]}/{l[6]}) | {l[10]}/{l[11]}/{l[12]} | {l[13]}/{l[14]}/{l[15]} | "
                      f"{l[16]} | {l[17]} | {l[20]} | {l[21]} |")
        md.append("")
    open(os.path.join(RAIZ, "catalogo.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(f"{len(trechos)} trechos codificados de {len(fontes)} fontes; {len(linhas_condicoes)} condições")


if __name__ == "__main__":
    main()
