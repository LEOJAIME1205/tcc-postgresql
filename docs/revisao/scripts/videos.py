"""Transcrição publicada dos vídeos que passaram na triagem (I3; protocolo, seção 11).

    python3 videos.py <códigos.txt> <saída.csv>

Para cada vídeo, lê a página do YouTube (uma requisição, como um navegador) e guarda o título, o
canal, a data, a duração e os endereços da descrição. Marca como candidata a transcrição a
descrição que cita "transcript" ou que aponta para a página do episódio num site de podcast. A
faixa de legendas do próprio YouTube não é usada: exige verificação contra robôs.
"""

import csv
import json
import re
import sys
import time
import urllib.request
from typing import Dict, List

CABECALHOS: Dict[str, str] = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)", "Accept-Language": "en-US,en;q=0.9"}
ENDERECO: re.Pattern[str] = re.compile(r"https?://[^\s\"'<>)]+")


def main() -> None:
    codigos = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    candidatos = {c["codigo"]: c for c in csv.DictReader(open("../candidatos.csv", encoding="utf-8"))}
    with open(sys.argv[2], "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["codigo", "url", "titulo", "canal", "data", "duracao_s", "cita_transcricao", "enderecos"])
        for cod in codigos:
            url = candidatos[cod]["url"]
            try:
                html = urllib.request.urlopen(urllib.request.Request(url + "&hl=en", headers=CABECALHOS),
                                              timeout=30).read().decode("utf-8", "replace")
            except Exception as erro:
                escritor.writerow([cod, url, "", "", "", "", "", f"erro {type(erro).__name__}"])
                continue
            dados: Dict[str, str] = {}
            for chave, padrao in (("descricao", r'"shortDescription":"((?:[^"\\]|\\.)*)"'),
                                  ("titulo", r'"title":"((?:[^"\\]|\\.)*)","lengthSeconds"'),
                                  ("canal", r'"ownerChannelName":"((?:[^"\\]|\\.)*)"'),
                                  ("data", r'"publishDate":"([^"]+)"'),
                                  ("duracao", r'"lengthSeconds":"(\d+)"')):
                achado = re.search(padrao, html)
                dados[chave] = json.loads(f'"{achado.group(1)}"') if achado and chave in ("descricao", "titulo", "canal") \
                    else (achado.group(1) if achado else "")
            descricao = dados.get("descricao", "")
            enderecos: List[str] = sorted(set(ENDERECO.findall(descricao)))
            cita = "transcript" in descricao.lower() or "transcrição" in descricao.lower()
            escritor.writerow([cod, url, dados.get("titulo", ""), dados.get("canal", ""), dados.get("data", "")[:10],
                               dados.get("duracao", ""), int(cita), " ".join(enderecos)])
            f.flush()
            time.sleep(2)


if __name__ == "__main__":
    main()
