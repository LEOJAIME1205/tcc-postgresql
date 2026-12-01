"""Conferência da extração: cada trecho citado precisa estar, literalmente, no texto da fonte.

    python3 validar.py <leitura.jsonl> [<leitura.jsonl> ...]

Compara cada `trecho` com o texto completo da fonte (em ~/tcc-revisao-textos), só pelas letras e
números, na ordem: espaços, pontuação, aspas tipográficas, hifenização de fim de linha e maiúsculas
não contam. Trechos com reticências valem por partes. Imprime os trechos
que não aparecem, para correção, e o total conferido. Os textos ficam fora do repositório.
"""

import json
import os
import re
import sys
import unicodedata
from typing import Dict, Optional

TEXTOS: str = os.path.expanduser("~/tcc-revisao-textos")


def normal(texto: str) -> str:
    texto = unicodedata.normalize("NFKC", texto)
    texto = texto.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    texto = texto.replace("–", "-").replace("—", "-").replace("­", "")
    texto = re.sub(r"-\s*\n\s*", "", texto)  # hifenização de fim de linha nos PDFs
    return re.sub(r"\s+", " ", texto).strip().lower()


def so_texto(texto: str) -> str:
    return re.sub(r"[^0-9a-zà-ÿ]+", "", texto)


def texto_da_fonte(codigo: str) -> Optional[str]:
    for pasta in (TEXTOS, os.path.join(TEXTOS, "formal"), os.path.join(TEXTOS, "videos")):
        caminho = os.path.join(pasta, f"{codigo}.txt")
        if os.path.exists(caminho):
            return open(caminho, encoding="utf-8").read()
    return None


def main() -> None:
    cache: Dict[str, str] = {}
    total = falhas = sem_texto = 0
    for arquivo in sys.argv[1:]:
        for linha in open(arquivo, encoding="utf-8"):
            if not linha.strip():
                continue
            registro = json.loads(linha)
            cod = registro["codigo"]
            for criterio in registro.get("criterios") or []:
                trecho = str(criterio.get("trecho", ""))
                if not trecho:
                    continue
                total += 1
                if cod not in cache:
                    bruto = texto_da_fonte(cod)
                    cache[cod] = so_texto(normal(bruto)) if bruto else ""
                if not cache[cod]:
                    sem_texto += 1
                    continue
                # Compara só letras e números, na ordem: diferenças de pontuação, espaços, travessões,
                # aspas e hifenização de PDF não contam; uma palavra trocada, acrescentada ou fora de
                # ordem conta.
                partes = [so_texto(p) for p in re.split(r"\s*(?:\.\.\.|…|\[\.\.\.\])\s*", normal(trecho))]
                partes = [p for p in partes if len(p) > 12] or [so_texto(normal(trecho))]
                if not all(p in cache[cod] for p in partes):
                    falhas += 1
                    print(f"{cod}\t{trecho[:140]}")
    print(f"trechos: {total}; não encontrados: {falhas}; sem texto: {sem_texto}", file=sys.stderr)


if __name__ == "__main__":
    main()
