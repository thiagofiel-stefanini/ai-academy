# Lê o resultados.json da atividade 17 e calcula a fração de dúvidas por caminho (pessoa, agente_llm, perguntar, automatico)
import json 

with open("resultados.json", "r") as f:
    resultados = json.load(f)

caminhos = ["pessoa", "agente_llm", "perguntar", "automatico"]
contagem = {c: 0 for c in caminhos}

for resultado in resultados:
    for c in caminhos:
        if c in resultado:
            contagem[c] += 1

total = sum(contagem.values())
fracao = {c: contagem[c] / total for c in caminhos}

print(fracao)
