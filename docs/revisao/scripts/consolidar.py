"""Consolidação da triagem, da qualidade e da extração (protocolo, seções 4 a 6).

    python3 consolidar.py

Junta as decisões de todas as etapas (decisoes/*.csv), o registro do texto completo
(~/tcc-revisao-textos/**/textos.csv) e os resultados da leitura completa
(~/tcc-revisao-trabalho/leitura/lote-*.jsonl, ou decisoes/leitura/ quando copiados para o
repositório), confere os totais da qualidade e aplica o limiar da cinzenta (9,5 de 19). Grava em
docs/revisao/:

- triagem.csv: uma linha por fonte, com a decisão de cada etapa e a decisão final;
- textos.csv: o resultado da obtenção do texto completo (endereço, data, como), sem o texto;
- qualidade.csv: a nota de cada pergunta para as fontes incluídas na leitura;
- extracao.csv: uma linha por fonte que entra na síntese;
- criterios.csv: uma linha por trecho extraído, com o código da síntese (decisoes/codificacao.csv),
  o código secundário e a direção revista na codificação, quando houver.
"""

import csv
import glob
import json
import os
from typing import Dict, List, Optional

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECISOES: str = os.path.join(RAIZ, "decisoes")
TEXTOS: str = os.path.expanduser("~/tcc-revisao-textos")
LEITURA: List[str] = [os.path.expanduser("~/tcc-revisao-trabalho/leitura"), os.path.join(DECISOES, "leitura")]
CINZENTA: List[str] = ["a1", "a2", "a3", "a4", "m1", "m2", "m3", "m4", "m5", "m6",
                       "o1", "o2", "o3", "o4", "d1", "p1", "n1", "n2", "t1"]
FORMAL: List[str] = ["f1", "f2", "f3", "f4", "f5"]
LIMIAR: float = 9.5


def ler(caminho: str) -> List[Dict[str, str]]:
    if not os.path.exists(caminho):
        return []
    return [l for l in csv.DictReader(open(caminho, encoding="utf-8")) if l.get("codigo") != "codigo"]


def por_codigo(padrao: str) -> Dict[str, Dict[str, str]]:
    saida: Dict[str, Dict[str, str]] = {}
    for arquivo in sorted(glob.glob(os.path.join(DECISOES, padrao))):
        for l in ler(arquivo):
            saida[l["codigo"]] = l
    return saida


def leitura() -> Dict[str, dict]:
    saida: Dict[str, dict] = {}
    for pasta in LEITURA:
        for arquivo in sorted(glob.glob(os.path.join(pasta, "lote-*.jsonl"))):
            lote = os.path.basename(arquivo).replace(".jsonl", "")
            for linha in open(arquivo, encoding="utf-8"):
                if linha.strip():
                    registro = json.loads(linha)
                    registro["lote"] = lote
                    saida[registro["codigo"]] = registro
    return saida


def e_formal(registro: dict) -> bool:
    """Literatura formal pela natureza da fonte (revisão por pares), não pelo meio em que foi achada:
    um artigo de conferência achado pela busca web é formal."""
    return registro.get("tipo") == "formal" or (registro["codigo"].startswith("F") and registro.get("tipo") != "cinzenta")


def total(registro: dict) -> Optional[float]:
    q = registro.get("qualidade") or {}
    itens = FORMAL if e_formal(registro) else CINZENTA
    if not all(i in q for i in itens):
        return None
    return round(sum(float(q[i]) for i in itens), 1)


def main() -> None:
    candidatos = {c["codigo"]: c for c in ler(os.path.join(RAIZ, "candidatos.csv"))}
    fase1 = {**por_codigo("fase1-formal-*.csv"), **por_codigo("fase1-cinzenta-*.csv")}
    revistas = por_codigo("conferencia-fase1.csv")
    fase2 = por_codigo("fase2-formal-*.csv")
    # Snowballing e links: título e resumo num arquivo só (codigo, fase_titulo, fase_resumo, ...).
    nova = {**por_codigo("fase1-snowball-*.csv"), **por_codigo("fase1-links-*.csv"), **por_codigo("fase1-openalex-*.csv")}
    for cod, l in nova.items():
        fase1[cod] = {"decisao": "resumo" if l["fase_titulo"] == "segue" else "excluir",
                      "criterio": l["criterio"] if l["fase_titulo"] != "segue" else "",
                      "justificativa": l["justificativa"]}
        if l["fase_titulo"] == "segue" and cod.startswith("F"):
            fase2[cod] = {"decisao": l["fase_resumo"] or "incluir", "criterio": l["criterio"],
                          "justificativa": l["justificativa"]}
    videos = por_codigo("fase3-videos.csv")
    duplicatas = por_codigo("duplicatas-texto.csv")
    sem_texto = por_codigo("sem-texto-proprio.csv")
    ajustes = por_codigo("ajustes-leitura.csv")
    datas = por_codigo("datas.csv")
    originais = por_codigo("originais.csv")
    codificacao: Dict[str, Dict[str, str]] = {}
    caminho_cod = os.path.join(DECISOES, "codificacao.csv")
    if os.path.exists(caminho_cod):
        codificacao = {l["id"]: l for l in csv.DictReader(open(caminho_cod, encoding="utf-8"))}
    textos: Dict[str, Dict[str, str]] = {}
    for registro in (os.path.join(TEXTOS, "textos.csv"), os.path.join(TEXTOS, "formal", "textos.csv"),
                     os.path.join(TEXTOS, "videos", "textos.csv")):
        for l in ler(registro):
            textos[l["codigo"]] = l
    lidos = leitura()

    linhas_triagem: List[List[str]] = []
    linhas_qualidade: List[List[str]] = []
    linhas_extracao: List[List[str]] = []
    linhas_criterios: List[List[str]] = []
    divergencias: List[str] = []
    for cod in sorted(candidatos):
        c = candidatos[cod]
        f1 = fase1.get(cod, {})
        d1 = f1.get("decisao", "")
        if cod in revistas:
            d1 = revistas[cod]["decisao_revista"]
        d2 = fase2.get(cod, {}).get("decisao", "") if cod.startswith("F") else ""
        passou_titulo = d1 in ("resumo", "incluir", "segue")
        passou_resumo = (d2 == "incluir") if cod.startswith("F") else passou_titulo
        etapa_texto = ""
        if passou_resumo:
            if cod in videos:
                etapa_texto = "transcrição" if videos[cod]["decisao"] == "segue" else "sem transcrição"
            elif cod in textos:
                etapa_texto = "falha" if textos[cod]["resultado"].startswith("falha") else "obtido"
            else:
                etapa_texto = "a obter"
        final, criterio, justificativa, etapa = "", "", "", ""
        if not d1:
            final, criterio, justificativa, etapa = "pendente", "", "triagem ainda não feita", "título"
        elif not passou_titulo:
            final, criterio, justificativa, etapa = "excluir", f1.get("criterio", ""), f1.get("justificativa", ""), "título"
        elif not passou_resumo:
            f2 = fase2.get(cod, {})
            final, criterio, justificativa, etapa = "excluir", f2.get("criterio", ""), f2.get("justificativa", ""), "resumo"
        elif etapa_texto == "sem transcrição":
            final, criterio, justificativa, etapa = "excluir", "I3", videos[cod]["justificativa"], "texto completo"
        elif etapa_texto in ("falha", "a obter"):
            motivo = textos.get(cod, {}).get("resultado", "texto ainda não obtido")
            final, criterio, justificativa, etapa = "pendente", "I3", motivo, "texto completo"
        elif cod in sem_texto:
            final, criterio, justificativa, etapa = "pendente", "I3", sem_texto[cod]["justificativa"], "texto completo"
        elif cod in duplicatas:
            final, criterio, etapa = "excluir", "E3", "texto completo"
            justificativa = f"mesmo texto de {duplicatas[cod]['duplicata_de']} (semelhança {duplicatas[cod]['semelhanca']})"
        elif cod in originais and originais[cod]["situacao"].startswith("duplicata de"):
            final, criterio, etapa = "excluir", "E3", "texto completo"
            justificativa = (f"a página lida era agregador ou comentários de {originais[cod]['original']}, "
                             f"já presente como {originais[cod]['situacao'].removeprefix('duplicata de ')}")
        elif cod in lidos:
            r = lidos[cod]
            final, criterio, justificativa, etapa = r["decisao"], r.get("criterio", ""), r.get("justificativa", ""), "leitura"
            if final == "incluir":  # soma das perguntas contra o total informado na leitura
                original, informado = total(r), (r.get("qualidade") or {}).get("total")
                if original is not None and informado is not None and abs(float(informado) - original) > 0.01:
                    divergencias.append(f"{cod}: total informado {informado}, soma {original}")
            if final == "incluir" and not e_formal(r) and not r.get("ano"):
                # A data pode estar só no cabeçalho ou nos metadados, que a extração tira
                # (decisoes/datas.csv); sem data em lugar nenhum, a fonte sai por E4.
                achada = datas.get(cod, {}).get("data", "")
                if achada:
                    r["ano"] = int(achada[:4])
                    q = r.setdefault("qualidade", {})
                    meia = any(m in datas[cod]["como"] for m in ("modificação", "repositório"))
                    if float(q.get("d1", 0)) < 1:
                        q["d1"] = 0.5 if meia else 1
                else:
                    final, criterio = "excluir", "E4"
                    justificativa = "sem data no texto nem nos metadados da página (decisoes/datas.csv)"
            if final == "incluir":
                nota = total(r)
                formal = e_formal(r)
                q = r.get("qualidade") or {}
                acima = "" if formal else ("sim" if nota is not None and nota >= LIMIAR else "não")
                linhas_qualidade.append([cod, "formal" if formal else "cinzenta"]
                                        + [("" if formal else str(q.get(i, ""))) for i in CINZENTA]
                                        + [(str(q.get(i, "")) if formal else "") for i in FORMAL]
                                        + [str(nota if nota is not None else ""), acima])
                if acima == "não":
                    final, criterio, justificativa = "excluir", "qualidade", f"nota {nota} abaixo de {LIMIAR}"
                else:
                    t = dict(textos.get(cod, {}))
                    if originais.get(cod, {}).get("situacao", "").startswith("texto do original"):
                        t["endereco"] = originais[cod]["original"]  # o texto lido é o do original
                    criterios = r.get("criterios") or []
                    linhas_extracao.append([
                        cod, r.get("titulo") or c["titulo"], r.get("autoria", ""), str(r.get("ano") or c["ano"]),
                        c["url"], t.get("endereco", ""), t.get("data", ""), r.get("tipo", ""),
                        str(r.get("nivel") or ""), r.get("interesse", ""), "; ".join(r.get("carga") or []),
                        r.get("lado_pg", ""), r.get("lado_especializado", ""), r.get("evidencia", ""),
                        r.get("escala", ""), str(nota if nota is not None else ""), str(len(criterios))])
                    for n, k in enumerate(criterios, start=1):
                        cdf = codificacao.get(f"{cod}#{n}", {})
                        linhas_criterios.append([cod, str(n), k.get("trecho", ""), k.get("fator", ""),
                                                 k.get("direcao", ""), k.get("condicao", ""), cdf.get("codigo", ""),
                                                 cdf.get("secundario", ""), cdf.get("direcao_revista", "")])
        else:
            final, criterio, justificativa, etapa = "pendente", "", "leitura completa ainda não feita", "leitura"
        if cod in ajustes:  # correção registrada, com justificativa, depois da conferência
            a = ajustes[cod]
            final, criterio, justificativa = a["decisao"], a["criterio"], a["justificativa"]
        linhas_triagem.append([cod, "formal" if cod.startswith("F") else "cinzenta", c["meios"], d1, d2,
                               etapa_texto, final, criterio, etapa, justificativa])

    def gravar(nome: str, cabecalho: List[str], linhas: List[List[str]]) -> None:
        with open(os.path.join(RAIZ, nome), "w", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            escritor.writerow(cabecalho)
            escritor.writerows(linhas)

    gravar("triagem.csv", ["codigo", "tipo", "meios", "fase_titulo", "fase_resumo", "texto_completo",
                           "decisao_final", "criterio", "etapa", "justificativa"], linhas_triagem)
    gravar("textos.csv", ["codigo", "resultado", "endereco", "caracteres", "data"],
           [[k, v["resultado"], v["endereco"], v["caracteres"], v["data"]] for k, v in sorted(textos.items())])
    gravar("qualidade.csv", ["codigo", "tipo"] + CINZENTA + FORMAL + ["total", "acima_do_limiar"], linhas_qualidade)
    gravar("extracao.csv", ["codigo", "titulo", "autoria", "ano", "url", "endereco_lido", "data_acesso", "tipo",
                            "nivel", "interesse", "carga", "lado_pg", "lado_especializado", "evidencia", "escala",
                            "qualidade", "n_criterios"], linhas_extracao)
    gravar("criterios.csv", ["codigo", "n", "trecho", "fator", "direcao", "condicao", "codigo_sintese",
                             "codigo_secundario", "direcao_revista"], linhas_criterios)
    contagem: Dict[str, int] = {}
    for l in linhas_triagem:
        chave = f"{l[1]} {l[6]} {l[7]} ({l[8]})"
        contagem[chave] = contagem.get(chave, 0) + 1
    for k in sorted(contagem):
        print(f"{contagem[k]:5d}  {k}")
    print(f"na síntese: {len(linhas_extracao)} fontes, {len(linhas_criterios)} trechos")
    for d in divergencias:
        print("total divergente:", d)


if __name__ == "__main__":
    main()
