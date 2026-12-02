import json
from pathlib import Path

CAMINHOS = ("pessoa", "agente_llm", "perguntar", "automatico")
DESCONHECIDO = "desconhecido"


def _caminho_da_duvida(duvida):
    decisao = duvida.get("decisao") if isinstance(duvida, dict) else None
    caminho = decisao.get("caminho") if isinstance(decisao, dict) else None
    return caminho if caminho in CAMINHOS else DESCONHECIDO


def contar_caminhos(caminho_arquivo):
    """Conta as dúvidas por caminho de decisão em um resultados.json.

    Devolve sempre as mesmas cinco chaves, os quatro caminhos conhecidos e
    "desconhecido", cada uma como {"quantidade": int, "fracao": float}.
    Qualquer caminho fora dos quatro (ou dúvida sem "decisao"/"caminho") conta
    em "desconhecido", então as frações somam 1 quando há dúvidas.
    """
    dados = json.loads(Path(caminho_arquivo).read_text(encoding="utf-8"))
    duvidas = dados.get("duvidas", [])

    quantidades = {caminho: 0 for caminho in (*CAMINHOS, DESCONHECIDO)}
    for duvida in duvidas:
        quantidades[_caminho_da_duvida(duvida)] += 1

    total = len(duvidas)
    return {
        caminho: {
            "quantidade": quantidade,
            "fracao": quantidade / total if total else 0.0,
        }
        for caminho, quantidade in quantidades.items()
    }
