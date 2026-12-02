# Versão corrigida do exemplo_copilot.py.
# O Copilot supôs que o resultados.json era uma lista e que estava na mesma pasta.
# Na verdade é um dicionário: as dúvidas ficam em "duvidas" e o caminho em "decisao" -> "caminho".
import json
from collections import Counter
from pathlib import Path

ARQUIVO = Path(__file__).parent.parent / "17-jev-e-laya-na-pratica" / "resultados.json"
CAMINHOS = ["pessoa", "agente_llm", "perguntar", "automatico"]

with open(ARQUIVO, encoding="utf-8") as f:
    resultados = json.load(f)

contagem = Counter(d["decisao"]["caminho"] for d in resultados["duvidas"])
total = sum(contagem.values())

for c in CAMINHOS:
    print(f"{c:<11} {contagem[c]:>2}  {contagem[c] / total:.0%}")
