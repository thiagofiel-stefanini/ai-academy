"""Testes da política de decisão do classificar.py (sem Laya e sem modelo)."""
import pytest

from classificar import decidir_caminho, nivel

POLITICA = {
    "incerteza": {
        "margem_minima_categoria": 0.30,
        "confianca_minima_categoria": 0.60,
        "faixa_duvida_urgencia": [0.35, 0.65],
    },
    "categorias_com_risco": ["fatura_pagamento", "cancelamento"],
    "palavras_minimas_para_entender": 4,
    "complexidade": {"simples_ate": 0.5, "alta_a_partir_de": 1.5},
}

TEXTO = "preciso da segunda via da minha fatura"   # 7 palavras, acima do mínimo


def montar_resumo(**alteracoes) -> dict:
    """Resumo base com certeza alta, sem urgência e complexidade média; sobrescreve o que for pedido."""
    resumo = {
        "categoria": "segunda_via",
        "segunda_categoria": "outros",
        "margem_top2": 0.80,
        "conf_categoria": 0.90,
        "urgente_noul": 0.10,
        "urgente_choice": "depois",
        "complexidade": 1.0,
    }
    resumo.update(alteracoes)
    return resumo


def test_mensagem_curta_vai_para_perguntar():
    caminho, _, motivo = decidir_caminho(montar_resumo(), "oi tudo bem", POLITICA)
    assert caminho == "perguntar"
    assert "curta demais" in motivo


def test_incerto_em_categoria_de_risco_vai_para_pessoa():
    resumo = montar_resumo(categoria="cancelamento", margem_top2=0.10)
    caminho, _, motivo = decidir_caminho(resumo, TEXTO, POLITICA)
    assert caminho == "pessoa"
    assert motivo.startswith("incerto com risco")


def test_incerto_sem_risco_vai_para_agente_llm():
    resumo = montar_resumo(categoria="segunda_via", margem_top2=0.10)
    caminho, _, motivo = decidir_caminho(resumo, TEXTO, POLITICA)
    assert caminho == "agente_llm"
    assert motivo.startswith("incerto sem risco")


def test_certeza_alta_e_complexidade_alta_vai_para_pessoa():
    caminho, _, motivo = decidir_caminho(montar_resumo(complexidade=1.8), TEXTO, POLITICA)
    assert caminho == "pessoa"
    assert motivo == "complexidade alta"


def test_certeza_alta_e_pedido_simples_vai_para_automatico():
    caminho, _, _ = decidir_caminho(montar_resumo(complexidade=0.3), TEXTO, POLITICA)
    assert caminho == "automatico"


def test_certeza_alta_e_pedido_medio_vai_para_agente_llm():
    caminho, _, motivo = decidir_caminho(montar_resumo(complexidade=1.0), TEXTO, POLITICA)
    assert caminho == "agente_llm"
    assert motivo == "certeza alta, pedido médio"


def test_urgencia_noul_alta_gera_prioridade_alta():
    resumo = montar_resumo(urgente_noul=0.90, urgente_choice="agora")
    _, prioridade, _ = decidir_caminho(resumo, TEXTO, POLITICA)
    assert prioridade == "alta"


def test_urgencia_choice_agora_basta_para_prioridade_alta():
    resumo = montar_resumo(urgente_noul=0.20, urgente_choice="agora")
    _, prioridade, _ = decidir_caminho(resumo, TEXTO, POLITICA)
    assert prioridade == "alta"


def test_sem_urgencia_prioridade_normal():
    _, prioridade, _ = decidir_caminho(montar_resumo(), TEXTO, POLITICA)
    assert prioridade == "normal"


def test_urgencia_na_faixa_de_duvida_torna_a_decisao_incerta():
    resumo = montar_resumo(urgente_noul=0.50, urgente_choice="agora")
    caminho, _, motivo = decidir_caminho(resumo, TEXTO, POLITICA)
    assert caminho == "agente_llm"
    assert "urgência em dúvida" in motivo


def test_perguntas_de_urgencia_que_discordam_tornam_a_decisao_incerta():
    resumo = montar_resumo(urgente_noul=0.20, urgente_choice="agora")
    _, _, motivo = decidir_caminho(resumo, TEXTO, POLITICA)
    assert "as duas perguntas de urgência discordam" in motivo


@pytest.mark.parametrize("score, esperado", [
    (0.0, "simples"),
    (1.0, "média"),
    (2.0, "alta"),
    (5.0, "alta"),      # acima do limite é cortado em "alta"
    (-1.0, "simples"),  # abaixo do limite é cortado em "simples"
    (None, "?"),
])
def test_nivel_converte_score_em_rotulo(score, esperado):
    assert nivel(score) == esperado
