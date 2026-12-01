"""Texto dos vídeos com transcrição ou versão escrita publicada fora do player (I3; protocolo, seção 11).

    <python com pypdf, beautifulsoup4 e playwright> transcricoes.py

Lê decisoes/transcricoes.csv (código e endereço da transcrição, achados pela descrição do vídeo e pelo
site do podcast ou do canal), obtém o texto como textos.py e grava em ~/tcc-revisao-textos/videos.
Os demais vídeos que passaram na triagem saem pelo I3, em decisoes/fase3-videos.csv.
"""

import csv
import os
import time

from textos import obter

RAIZ: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA: str = os.path.expanduser("~/tcc-revisao-textos/videos")


def main() -> None:
    os.makedirs(SAIDA, exist_ok=True)
    achados = list(csv.DictReader(open(os.path.join(RAIZ, "decisoes", "transcricoes.csv"), encoding="utf-8")))
    obtidos = set()
    with open(os.path.join(SAIDA, "textos.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["codigo", "resultado", "endereco", "caracteres", "data"])
        for a in achados:
            texto, como = obter(a["endereco"])
            data = time.strftime("%Y-%m-%d")
            if texto:
                obtidos.add(a["codigo"])
                with open(os.path.join(SAIDA, f"{a['codigo']}.txt"), "w", encoding="utf-8") as t:
                    t.write(f"FONTE: {a['endereco']} | ACESSO: {data} | OBTIDO: {como} (transcrição)\n\n{texto}")
            escritor.writerow([a["codigo"], como if texto else f"falha: {como}", a["endereco"], len(texto or ""), data])
            print(a["codigo"], como, len(texto or ""), flush=True)
    videos = [l.strip() for l in open(os.path.expanduser("~/tcc-revisao-trabalho/videos-incluidos.txt"), encoding="utf-8")
              if l.strip()]
    with open(os.path.join(RAIZ, "decisoes", "fase3-videos.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["codigo", "decisao", "criterio", "justificativa"])
        for cod in videos:
            if cod in obtidos:
                escritor.writerow([cod, "segue", "", "transcrição publicada fora do player"])
            else:
                escritor.writerow([cod, "excluir", "I3", "sem transcrição ou versão escrita publicada fora do player"])


if __name__ == "__main__":
    main()
