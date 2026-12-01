"""Duplicatas por conteúdo e lotes da leitura completa (protocolo, seção 4, etapas 1 e 3).

    python3 lotes_leitura.py <caracteres por lote>

Lê os textos obtidos (textos.csv em ~/tcc-revisao-textos e nas subpastas formal e videos), compara
os pares pela semelhança de Jaccard das sequências de 5 palavras e marca como duplicata (E3) uma
das versões de cada par com semelhança de pelo menos 0,6, que é o mesmo texto republicado em outro
endereço. Antes da comparação saem as sequências presentes em 5 textos ou mais (menus, rodapés,
modelos de site); a página que fica com menos de 150 sequências próprias não trouxe o texto da
fonte e vai para decisoes/sem-texto-proprio.csv. Fica a versão maior, salvo quando a outra já foi para a leitura.

Incremental: as fontes já postas num lote não mudam de lote, e os lotes novos recebem só as fontes
ainda sem lote, até o limite de caracteres por lote (o tamanho do texto, e não o número de fontes,
é o que pesa na leitura). Grava docs/revisao/decisoes/duplicatas-texto.csv e os lotes em
~/tcc-revisao-trabalho/leitura/lote-NN.txt.
"""

import csv
import glob
import json
import os
import re
import sys
from itertools import combinations
from typing import Dict, List, Set, Tuple

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTOS: str = os.path.expanduser("~/tcc-revisao-textos")
LOTES: str = os.path.expanduser("~/tcc-revisao-trabalho/leitura")
LIMIAR: float = 0.6
MAXIMO_FONTES: int = 30
PADRAO_DO_SITE: int = 5  # sequência presente em 5 textos ou mais é menu, rodapé ou modelo do site
MINIMO_PROPRIO: int = 150  # menos que isso de sequências próprias: a página não trouxe o texto


def obtidos() -> Dict[str, str]:
    """Código -> caminho do texto, para os textos obtidos."""
    saida: Dict[str, str] = {}
    for pasta in (TEXTOS, os.path.join(TEXTOS, "formal"), os.path.join(TEXTOS, "videos")):
        registro = os.path.join(pasta, "textos.csv")
        if not os.path.exists(registro):
            continue
        for l in csv.DictReader(open(registro, encoding="utf-8")):
            caminho = os.path.join(pasta, f"{l['codigo']}.txt")
            if l["codigo"] != "codigo" and not l["resultado"].startswith("falha") and os.path.exists(caminho):
                saida[l["codigo"]] = caminho
    return saida


def sequencias(caminho: str) -> Set[int]:
    palavras = re.findall(r"[a-z0-9]+", open(caminho, encoding="utf-8").read().lower())
    return {hash(" ".join(palavras[i:i + 5])) for i in range(max(0, len(palavras) - 4))}


def ja_em_lote() -> Tuple[Set[str], int]:
    """Códigos já lidos ou postos num lote ainda não começado, e o número do último lote. A fonte
    de um lote interrompido que ficou sem resultado volta para um lote novo, e também a fonte
    listada em ~/tcc-revisao-trabalho/releitura.txt (texto obtido de novo depois da leitura)."""
    codigos: Set[str] = set()
    ultimo = 0
    for arquivo in glob.glob(os.path.join(LOTES, "lote-*.txt")):
        ultimo = max(ultimo, int(re.search(r"lote-(\d+)\.txt$", arquivo).group(1)))
        do_lote = [l.split(" | ")[0].strip() for l in open(arquivo, encoding="utf-8") if l.strip()]
        resultado = arquivo.replace(".txt", ".jsonl")
        if os.path.exists(resultado):
            lidos = {json.loads(l)["codigo"] for l in open(resultado, encoding="utf-8") if l.strip()}
            codigos.update(c for c in do_lote if c in lidos)
        else:
            codigos.update(do_lote)
    releitura = os.path.expanduser("~/tcc-revisao-trabalho/releitura.txt")
    if os.path.exists(releitura):
        codigos -= {l.strip() for l in open(releitura, encoding="utf-8") if l.strip()}
    return codigos, ultimo


def main() -> None:
    limite = int(sys.argv[1])
    textos = obtidos()
    em_lote, ultimo = ja_em_lote()
    brutos = {k: sequencias(v) for k, v in textos.items()}
    frequencia: Dict[int, int] = {}
    for conjunto in brutos.values():
        for h in conjunto:
            frequencia[h] = frequencia.get(h, 0) + 1
    conjuntos = {k: {h for h in v if frequencia[h] < PADRAO_DO_SITE} for k, v in brutos.items()}
    sem_texto = sorted(k for k, v in conjuntos.items() if len(v) < MINIMO_PROPRIO)
    with open(os.path.join(RAIZ, "decisoes", "sem-texto-proprio.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["codigo", "decisao", "criterio", "justificativa"])
        for k in sem_texto:
            escritor.writerow([k, "pendente", "I3", "a página obtida só traz o modelo do site, sem o texto da fonte"])
    for k in sem_texto:
        del conjuntos[k]
    arquivo_dup = os.path.join(RAIZ, "decisoes", "duplicatas-texto.csv")
    duplicatas: Dict[str, Tuple[str, float]] = {}
    if os.path.exists(arquivo_dup):
        for l in csv.DictReader(open(arquivo_dup, encoding="utf-8")):
            duplicatas[l["codigo"]] = (l["duplicata_de"], float(l["semelhanca"]))
    for a, b in combinations(sorted(conjuntos), 2):
        if a in duplicatas or b in duplicatas:
            continue
        ca, cb = conjuntos[a], conjuntos[b]
        if not ca or not cb or min(len(ca), len(cb)) / max(len(ca), len(cb)) < 0.3:
            continue
        semelhanca = len(ca & cb) / len(ca | cb)
        if semelhanca < LIMIAR:
            continue
        if a in em_lote and b in em_lote:
            continue  # as duas já foram lidas; a consolidação trata o par
        if a in em_lote or b in em_lote:
            fica, sai = (a, b) if a in em_lote else (b, a)
        else:
            fica, sai = (a, b) if len(ca) >= len(cb) else (b, a)
        duplicatas[sai] = (fica, semelhanca)
    os.makedirs(os.path.dirname(arquivo_dup), exist_ok=True)
    with open(arquivo_dup, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["codigo", "decisao", "criterio", "duplicata_de", "semelhanca"])
        for cod, (de, s) in sorted(duplicatas.items()):
            escritor.writerow([cod, "excluir", "E3", de, f"{s:.2f}"])
    candidatos = {c["codigo"]: c for c in csv.DictReader(open(os.path.join(RAIZ, "candidatos.csv"), encoding="utf-8"))}
    novos = sorted(k for k in conjuntos if k not in duplicatas and k not in em_lote)
    # Formais primeiro, depois cinzentas, cada grupo do maior texto para o menor.
    novos.sort(key=lambda k: (k[0] != "F", -os.path.getsize(textos[k])))
    lotes: List[List[str]] = []
    atual: List[str] = []
    soma = 0
    for k in novos:
        tamanho = os.path.getsize(textos[k])
        if atual and (soma + tamanho > limite or len(atual) >= MAXIMO_FONTES):
            lotes.append(atual)
            atual, soma = [], 0
        atual.append(k)
        soma += tamanho
    if atual:
        lotes.append(atual)
    os.makedirs(LOTES, exist_ok=True)
    for n, lote in enumerate(lotes, start=ultimo + 1):
        with open(os.path.join(LOTES, f"lote-{n:02d}.txt"), "w", encoding="utf-8") as f:
            for k in lote:
                c = candidatos.get(k, {})
                titulo = re.sub(r"\s+", " ", c.get("titulo", ""))[:150]  # um título com quebras de linha quebra o lote
                f.write(f"{k} | {textos[k]} | {c.get('ano', '')} | {c.get('url', '')} | {titulo}\n")
    print(f"textos: {len(textos)}; sem texto próprio: {len(sem_texto)}; duplicatas: {len(duplicatas)}; "
          f"já em lote: {len(em_lote)}; "
          f"novos: {len(novos)} em {len(lotes)} lotes (lote-{ultimo + 1:02d} a lote-{ultimo + len(lotes):02d})")


if __name__ == "__main__":
    main()
