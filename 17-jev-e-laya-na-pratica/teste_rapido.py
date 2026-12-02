"""Passo 3: teste de fumaça. Confere se o Laya instalou e responde a UMA mensagem.
Imprime a resposta completa para conferirmos o formato antes da rodada das 10 dúvidas."""
import os
os.environ.setdefault("USE_TF", "0")   # evita o travamento conhecido do laya.load() (ver documentação)

import json
import platform
import sys
import time
from importlib.metadata import version

from laya import Router

print("Python:", sys.version.split()[0], "| Sistema:", platform.system(), "| laya:", version("laya"))

perguntas = {
    "categoria": {
        "type": "choice",
        "instructions": "Qual é o assunto principal da mensagem do cliente?",
        "criteria": {"fatura_pagamento": "Fatura, boleto, pagamento", "suporte_tecnico": "Internet, sinal, equipamento"},
    },
    "urgente": {"type": "noul", "instructions": "O cliente precisa de solução imediata?"},
}

router = Router()
inicio = time.perf_counter()
resultado = router.predict("Minha internet caiu e preciso trabalhar agora.", perguntas, model="multilingual")
print(f"Tempo (inclui carregar o modelo na primeira vez): {time.perf_counter() - inicio:.1f} s\n")
print(json.dumps(resultado, ensure_ascii=False, indent=2, default=str))
