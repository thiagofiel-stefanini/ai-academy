import json

import pytest

from analise_caminhos import CAMINHOS, contar_caminhos


def _escrever(tmp_path, caminhos):
    duvidas = [
        {"id": i, "texto": f"dúvida {i}", "decisao": {"caminho": c}}
        for i, c in enumerate(caminhos, start=1)
    ]
    arquivo = tmp_path / "resultados.json"
    arquivo.write_text(
        json.dumps({"ambiente": {}, "duvidas": duvidas}, ensure_ascii=False),
        encoding="utf-8",
    )
    return arquivo


def test_caso_normal(tmp_path):
    arquivo = _escrever(
        tmp_path, ["pessoa", "pessoa", "agente_llm", "perguntar"]
    )

    resultado = contar_caminhos(arquivo)

    assert resultado["pessoa"] == {"quantidade": 2, "fracao": 0.5}
    assert resultado["agente_llm"] == {"quantidade": 1, "fracao": 0.25}
    assert resultado["perguntar"] == {"quantidade": 1, "fracao": 0.25}
    assert resultado["automatico"] == {"quantidade": 0, "fracao": 0.0}


def test_arquivo_sem_duvidas(tmp_path):
    arquivo = _escrever(tmp_path, [])

    resultado = contar_caminhos(arquivo)

    assert set(resultado) == {*CAMINHOS, "desconhecido"}
    assert all(v == {"quantidade": 0, "fracao": 0.0} for v in resultado.values())


def test_caminho_desconhecido(tmp_path):
    arquivo = _escrever(tmp_path, ["pessoa", "Pessoa", "teletransporte"])

    resultado = contar_caminhos(arquivo)

    assert set(resultado) == {*CAMINHOS, "desconhecido"}
    assert resultado["pessoa"] == {"quantidade": 1, "fracao": pytest.approx(1 / 3)}
    assert resultado["desconhecido"] == {
        "quantidade": 2,
        "fracao": pytest.approx(2 / 3),
    }
    assert resultado["automatico"] == {"quantidade": 0, "fracao": 0.0}
    assert sum(v["fracao"] for v in resultado.values()) == pytest.approx(1.0)


@pytest.mark.parametrize(
    "duvida_incompleta",
    [{"id": 2}, {"id": 2, "decisao": {}}, {"id": 2, "decisao": None}],
)
def test_duvida_sem_decisao(tmp_path, duvida_incompleta):
    arquivo = tmp_path / "resultados.json"
    arquivo.write_text(
        json.dumps(
            {"duvidas": [{"id": 1, "decisao": {"caminho": "pessoa"}}, duvida_incompleta]}
        ),
        encoding="utf-8",
    )

    resultado = contar_caminhos(arquivo)

    assert resultado["pessoa"] == {"quantidade": 1, "fracao": 0.5}
    assert resultado["desconhecido"] == {"quantidade": 1, "fracao": 0.5}
