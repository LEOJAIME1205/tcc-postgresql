"""Funil de seleção (protocolo, seção 8).

    <python com matplotlib> funil.py

Lê buscas.csv, candidatos.csv e triagem.csv e grava em docs/revisao/:
- funil.csv: as contagens de cada etapa, separadas entre literatura formal e cinzenta e entre a
  busca oficial e as fontes acrescentadas por snowballing e por links;
- funil-meios.csv: resultados por meio e por string (etapa 1);
- funil.pdf e funil.png: a figura do funil para o artigo.
"""

import csv
import os
from collections import Counter
from typing import Dict, List

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUSCA_OFICIAL = {"openalex", "semanticscholar", "ieee", "arxiv", "web", "youtube"}


def ler(nome: str) -> List[Dict[str, str]]:
    return list(csv.DictReader(open(os.path.join(RAIZ, nome), encoding="utf-8")))


def main() -> None:
    buscas = ler("buscas.csv")
    candidatos = {c["codigo"]: c for c in ler("candidatos.csv")}
    triagem = ler("triagem.csv")
    extracao = {e["codigo"]: e for e in ler("extracao.csv")}

    por_meio = Counter((b["meio"], b["string"] if b["meio"] not in ("snowball", "links") else "-") for b in buscas)
    with open(os.path.join(RAIZ, "funil-meios.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["meio", "string", "resultados"])
        for (meio, string), n in sorted(por_meio.items()):
            escritor.writerow([meio, string, n])

    def origem(cod: str) -> str:
        meios = set(candidatos[cod]["meios"].split("|"))
        return "busca" if meios & BUSCA_OFICIAL else "acrescentada"

    linhas: List[List[str]] = []
    for grupo in ("busca", "acrescentada"):
        regs = [b for b in buscas if (b["meio"] in BUSCA_OFICIAL) == (grupo == "busca")]
        fontes = [t for t in triagem if origem(t["codigo"]) == grupo]
        for tipo in ("formal", "cinzenta"):
            ts = [t for t in fontes if t["tipo"] == tipo]
            passou_titulo = [t for t in ts if t["fase_titulo"] in ("resumo", "incluir", "segue")]
            passou_resumo = [t for t in passou_titulo if t["etapa"] != "resumo"]
            lidas_incl = [t for t in ts if t["etapa"] == "leitura" and
                          (t["decisao_final"] == "incluir" or t["criterio"] == "qualidade")]
            # Conjunto final pela natureza da fonte (um artigo achado pela web é formal), como na síntese.
            final = [e for e in extracao.values() if e["tipo"] == tipo and origem(e["codigo"]) == grupo]
            linhas += [
                [grupo, tipo, "1. resultados", str(sum(1 for b in regs if (b["codigo"][0] == "F") == (tipo == "formal")))],
                [grupo, tipo, "2. fontes únicas", str(len(ts))],
                [grupo, tipo, "3a. depois do título", str(len(passou_titulo))],
                [grupo, tipo, "3b. depois do resumo (formal) ou do trecho (cinzenta)", str(len(passou_resumo))],
                [grupo, tipo, "4a. sem texto acessível (pendentes ou I3 de vídeo)",
                 str(sum(1 for t in passou_resumo if t["etapa"] == "texto completo" and t["criterio"] == "I3"))],
                [grupo, tipo, "4b. duplicatas pelo texto (E3)",
                 str(sum(1 for t in passou_resumo if t["etapa"] == "texto completo" and t["criterio"] == "E3"))],
                [grupo, tipo, "4c. lidas por inteiro", str(sum(1 for t in passou_resumo if t["etapa"] == "leitura"))],
                [grupo, tipo, "4d. incluídas na leitura (antes da qualidade)", str(len(lidas_incl))],
                [grupo, tipo, "5. abaixo do limiar de qualidade", str(sum(1 for t in ts if t["criterio"] == "qualidade"))],
                [grupo, tipo, "6. conjunto final", str(len(final))],
            ]
    niveis = Counter((e["tipo"], e["nivel"] or "-") for e in extracao.values())
    for (tipo, nivel), n in sorted(niveis.items()):
        linhas.append(["final", tipo, f"7. nível {nivel}", str(n)])
    with open(os.path.join(RAIZ, "funil.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["grupo", "tipo", "etapa", "fontes"])
        escritor.writerows(linhas)
    for l in linhas:
        print(" | ".join(l))
    figura(linhas)


def figura(linhas: List[List[str]]) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib ausente: figura não gerada")
        return
    valor = {(g, t, e.split(".")[0]): int(n) for g, t, e, n in linhas}
    etapas = [("2", "Fontes únicas"), ("3a", "Depois do título"), ("3b", "Depois do resumo\nou do trecho"),
              ("4c", "Lidas por inteiro"), ("6", "Conjunto final")]
    series = (("busca", "Busca oficial", "#2a78d6"), ("acrescentada", "Snowballing e links", "#eb6834"))
    tinta, tinta2 = "#2b2b2b", "#6b6b6b"
    fig, eixos = plt.subplots(1, 2, figsize=(9.2, 3.6), sharey=True)
    maximo = max(valor.values())
    for eixo, tipo, nome in ((eixos[0], "formal", "Literatura formal"), (eixos[1], "cinzenta", "Literatura cinzenta")):
        posicoes = list(range(len(etapas)))[::-1]
        for deslocamento, (grupo, rotulo, cor) in zip((0.19, -0.19), series):
            for p, (e, _) in zip(posicoes, etapas):
                v = valor.get((grupo, tipo, e), 0)
                if v > 0:
                    eixo.barh(p + deslocamento, v, height=0.34, color=cor, label=rotulo if p == posicoes[0] else None)
                eixo.text(max(v, 1) * 1.08, p + deslocamento, f"{v:,}".replace(",", "."), va="center",
                          fontsize=7.5, color=tinta)
        eixo.set_yticks(posicoes)
        eixo.set_yticklabels([r for _, r in etapas], fontsize=8, color=tinta)
        eixo.set_xscale("log")
        eixo.set_xlim(1, maximo * 6)
        eixo.set_xticks([])
        eixo.minorticks_off()
        eixo.set_title(nome, fontsize=9, color=tinta)
        eixo.tick_params(axis="y", length=0)
        for lado in ("top", "right", "bottom"):
            eixo.spines[lado].set_visible(False)
        eixo.spines["left"].set_color("#bdbdbd")
    eixos[0].legend(fontsize=7.5, frameon=False, loc="lower right", labelcolor=tinta)
    fig.text(0.5, 0.01, "Número de fontes (escala logarítmica)", ha="center", fontsize=7.5, color=tinta2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(RAIZ, f"funil.{ext}"), dpi=200)
    print("figura gravada em funil.pdf e funil.png")


if __name__ == "__main__":
    main()
