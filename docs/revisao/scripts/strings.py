"""Strings formais F1 a F5 de docs/protocolo-mlr.md (seção 3.2), com a sintaxe de cada índice.

`INICIAIS` são as do protocolo; `FINAIS`, as ajustadas na pré-busca para recuperar o conjunto de
controle (docs/revisao/diario.md). O ajuste só acrescenta termos ao lado PostgreSQL (F2 e F4) e
um ramo geral ao F1; nenhum termo do protocolo sai.
"""

from typing import Dict, List, Tuple

# Termos de cada bloco, sem sintaxe. Um termo com espaço é uma frase.
LADO_PG: List[str] = ["postgres*"]
BLOCOS: Dict[str, List[str]] = {
    "F1": ["polyglot persistence", "multi-model", "one size fits all", "general-purpose database",
           "specialized database", "purpose-built database", "consolidat*"],
    "F2": ["elasticsearch", "opensearch", "lucene", "full-text search", "vector database", "pgvector",
           "hybrid search"],
    "F3": ["message queue", "message broker", "job queue", "rabbitmq", "kafka", "skip locked"],
    "F4": ["time series", "time-series", "timescaledb", "influxdb"],
    "F5": ["mongodb", "jsonb", "data warehouse", "postgis", "postgrest"],
}
# Ajustes da pré-busca: termos acrescentados ao lado PostgreSQL, sinônimos acrescentados aos
# blocos e ramo geral do F1.
LADO_PG_AJUSTE: Dict[str, List[str]] = {"F2": ["pgvector"], "F4": ["timescaledb"]}
BLOCOS_AJUSTE: Dict[str, List[str]] = {
    "F2": ["vector search", "similarity search", "nearest neighbor"],
    "F3": ["task queue", "outbox"],
}
RAMO_GERAL_F1: List[str] = ["polyglot persistence", "multi-model database", "multi-model databases"]
# Formas sem prefixo, para os índices que não aceitam `*`.
SEM_PREFIXO: Dict[str, List[str]] = {
    "postgres*": ["postgres", "postgresql"],
    "consolidat*": ["consolidation", "consolidate", "consolidated", "consolidating"],
}


def _openalex(termo: str) -> List[str]:
    return [f'"{t}"' if " " in t or "-" in t else t for t in SEM_PREFIXO.get(termo, [termo])]


def _s2(termo: str) -> List[str]:
    return [f'"{termo}"' if " " in termo or "-" in termo else termo]


def _ieee(termo: str) -> List[str]:
    return [f'"All Metadata":"{termo}"' if " " in termo or "-" in termo else f'"All Metadata":{termo}']


def _arxiv(termo: str) -> List[str]:
    formas = SEM_PREFIXO.get(termo, [termo])
    saida: List[str] = []
    for t in formas:
        f = f'"{t}"' if " " in t or "-" in t else t
        saida += [f"ti:{f}", f"abs:{f}"]
    return saida


SINTAXE: Dict[str, Tuple[object, str, str]] = {
    # índice: (expande um termo, OR, AND)
    "openalex": (_openalex, " OR ", " AND "),
    "semanticscholar": (_s2, " | ", " + "),
    "ieee": (_ieee, " OR ", " AND "),
    "arxiv": (_arxiv, " OR ", " AND "),
}


def _grupo(termos: List[str], indice: str) -> str:
    expandir, ou, _ = SINTAXE[indice]
    partes: List[str] = []
    for t in termos:
        partes += expandir(t)  # type: ignore[operator]
    return "(" + ou.join(partes) + ")"


def string(bloco: str, indice: str, final: bool) -> str:
    """O texto exato da string `bloco` (F1 a F5) no `indice`, inicial ou final."""
    _, ou, e = SINTAXE[indice]
    lado = LADO_PG + (LADO_PG_AJUSTE.get(bloco, []) if final else [])
    termos = BLOCOS[bloco] + (BLOCOS_AJUSTE.get(bloco, []) if final else [])
    nucleo = _grupo(lado, indice) + e + _grupo(termos, indice)
    if final and bloco == "F1":
        return "(" + nucleo + ")" + ou + _grupo(RAMO_GERAL_F1, indice)
    return nucleo


if __name__ == "__main__":
    for indice in SINTAXE:
        for b in BLOCOS:
            print(indice, b, "final:", string(b, indice, True))
