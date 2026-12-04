"""Passo 6: classifica as 10 dúvidas com 3 perguntas tipadas e registra tudo.

Saídas:
  resultados.json  resposta completa do Laya para cada dúvida (nada é descartado)
  resultados.csv   resumo em tabela, abre no Excel
  terminal         tabela resumida + comparação com o gabarito

Como no mercado:
  - gabarito: vale o do Thiago (gabarito_thiago.json), marcado às cegas; o sugerido pelo
    Claude (duvidas.json) serve para medir a concordância entre os dois anotadores;
  - a ação de cada dúvida sai da politica_de_decisao.json, aplicada pelo código.

Extras do experimento:
  - a urgência é perguntada de dois jeitos (noul e choice), para testar o aviso da
    documentação de que o noul pode ser enganado pelos rótulos;
  - a dúvida 1 roda também com contexto no state, para ver se a decisão muda.

Estrutura: as funções de decisão ficam no topo e não dependem do Laya nem do modelo,
então podem ser importadas e testadas (veja test_classificar.py). A execução do
experimento fica em main(), chamada só quando o arquivo é rodado como script.
"""
import os
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")   # aviso inofensivo do cache no Windows

import csv
import hashlib
import json
import platform
import sys
import time
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

PASTA = Path(__file__).parent
MODELO = "multilingual"          # as dúvidas estão em português
NIVEIS = ["simples", "média", "alta"]


def carregar_json(nome: str):
    """Lê um arquivo JSON da pasta da atividade."""
    return json.loads((PASTA / nome).read_text(encoding="utf-8"))


def versao_arquivo(nome: str) -> str:
    """Impressão digital curta do arquivo: se mudar uma vírgula, muda o código."""
    return hashlib.sha1((PASTA / nome).read_bytes()).hexdigest()[:8]


def pegar(d, *chaves, padrao=None):
    """Lê o primeiro campo que existir, para não quebrar se o formato variar entre versões."""
    for c in chaves:
        if isinstance(d, dict) and d.get(c) is not None:
            return d[c]
    return padrao


def resumir(r: dict) -> dict:
    """Extrai da resposta completa do Laya os campos usados na decisão e nas tabelas."""
    a = r.get("answers", {})
    cat, urg, urg2, cpx = a.get("categoria", {}), a.get("urgente", {}), a.get("urgente_escolha", {}), a.get("complexidade", {})
    probs = pegar(cat, "probabilities", "probs", "distribution", padrao={}) or {}
    top = sorted(probs.items(), key=lambda kv: kv[1], reverse=True)
    margem = round(top[0][1] - top[1][1], 3) if len(top) > 1 else None
    probs2 = pegar(urg2, "probabilities", "probs", "distribution", padrao={}) or {}
    return {
        "categoria": cat.get("choice"),
        "prob_categoria": round(top[0][1], 3) if top else None,
        "segunda_categoria": top[1][0] if len(top) > 1 else None,
        "margem_top2": margem,
        "conf_categoria": pegar(cat, "confidence"),
        "urgente_noul": round(urg["noul"], 3) if isinstance(urg.get("noul"), (int, float)) else urg.get("noul"),
        "urgente_choice": urg2.get("choice"),
        "prob_agora": round(probs2.get("agora"), 3) if isinstance(probs2.get("agora"), (int, float)) else None,
        "complexidade": round(cpx["score"], 2) if isinstance(cpx.get("score"), (int, float)) else cpx.get("score"),
        "conf_complexidade": pegar(cpx, "confidence"),
        "conf_urgente": pegar(urg, "confidence"),
        "state_tokens": pegar(r.get("usage", {}), "state_tokens"),
        "truncado": pegar(r.get("usage", {}), "truncated"),
        "modelo_usado": pegar(r.get("routing", {}), "model"),
    }


def decidir_caminho(s: dict, texto: str, politica: dict) -> tuple[str, str, str]:
    """Aplica a política de decisão ao resumo do Laya. Devolve (caminho, prioridade, motivo)."""
    inc = politica["incerteza"]
    motivos = []
    if s["margem_top2"] is not None and s["margem_top2"] < inc["margem_minima_categoria"]:
        motivos.append(f"categoria dividida ({s['categoria']} x {s['segunda_categoria']}, margem {s['margem_top2']:.2f})")
    if isinstance(s["conf_categoria"], (int, float)) and s["conf_categoria"] < inc["confianca_minima_categoria"]:
        motivos.append(f"confiança baixa ({s['conf_categoria']:.2f})")
    u = s["urgente_noul"] if isinstance(s["urgente_noul"], (int, float)) else None
    if u is not None and inc["faixa_duvida_urgencia"][0] <= u <= inc["faixa_duvida_urgencia"][1]:
        motivos.append(f"urgência em dúvida ({u:.2f})")
    if u is not None and s["urgente_choice"] and (u >= 0.5) != (s["urgente_choice"] == "agora"):
        motivos.append("as duas perguntas de urgência discordam")
    urgente = (u is not None and u >= 0.5) or s["urgente_choice"] == "agora"
    prioridade = "alta" if urgente else "normal"
    cpx = s["complexidade"] if isinstance(s["complexidade"], (int, float)) else 1
    if len(texto.split()) < politica["palavras_minimas_para_entender"]:
        return "perguntar", prioridade, "mensagem curta demais para decidir"
    if motivos:
        if s["categoria"] in politica["categorias_com_risco"]:
            return "pessoa", prioridade, "incerto com risco: " + "; ".join(motivos)
        return "agente_llm", prioridade, "incerto sem risco: " + "; ".join(motivos)
    if cpx >= politica["complexidade"]["alta_a_partir_de"]:
        return "pessoa", prioridade, "complexidade alta"
    if cpx <= politica["complexidade"]["simples_ate"]:
        return "automatico", prioridade, "certeza alta e pedido simples"
    return "agente_llm", prioridade, "certeza alta, pedido médio"


def nivel(score) -> str:
    """Converte o score de complexidade (0 a 2) no rótulo simples, média ou alta."""
    return NIVEIS[min(2, max(0, round(score)))] if isinstance(score, (int, float)) else "?"


def escolher_gabarito(duvidas: list) -> tuple[dict, dict, str]:
    """Devolve (gabarito_oficial, gabarito_claude, fonte). Vale o do Thiago, se estiver completo."""
    gab_claude = {d["id"]: d["gabarito"] for d in duvidas}
    gab_oficial, fonte = gab_claude, "sugerido pelo Claude (gabarito_thiago.json ainda vazio)"
    arq_thiago = PASTA / "gabarito_thiago.json"
    if arq_thiago.exists():
        gt = {x["id"]: x for x in json.loads(arq_thiago.read_text(encoding="utf-8"))["duvidas"]}
        if all(x["categoria"] and x["urgente"] is not None and x["complexidade"] is not None for x in gt.values()):
            gab_oficial = {i: {"categoria": x["categoria"], "urgente": x["urgente"], "complexidade": x["complexidade"]}
                           for i, x in gt.items()}
            fonte = "Thiago (anotado às cegas)"
    return gab_oficial, gab_claude, fonte


def main() -> None:
    """Roda o experimento: classifica as dúvidas, grava os resultados e imprime o resumo."""
    from laya import Router   # import local: só o experimento precisa do Laya e do modelo

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # o terminal do Windows nem sempre usa UTF-8

    perguntas = carregar_json("perguntas.json")
    duvidas = carregar_json("duvidas.json")
    politica = carregar_json("politica_de_decisao.json")
    gab_oficial, gab_claude, fonte_gabarito = escolher_gabarito(duvidas)

    router = Router()
    router.predict("aquecimento", {"x": {"type": "noul", "instructions": "teste"}}, model=MODELO)  # carrega o modelo antes de medir

    registros = []
    for d in duvidas:
        inicio = time.perf_counter()
        r = router.predict(d["texto"], perguntas, model=MODELO)
        ms = round((time.perf_counter() - inicio) * 1000)
        resumo = resumir(r)
        caminho, prioridade, motivo = decidir_caminho(resumo, d["texto"], politica)
        registros.append({"id": d["id"], "tipo": d["tipo"], "texto": d["texto"],
                          "gabarito": gab_oficial[d["id"]], "gabarito_claude": gab_claude[d["id"]],
                          "ms": ms, "resumo": resumo,
                          "decisao": {"caminho": caminho, "prioridade": prioridade, "motivo": motivo},
                          "resposta_completa": r})

    # extra: o mesmo pedido da dúvida 1, agora com contexto no state
    d1 = duvidas[0]
    state_ctx = {"mensagem": d1["texto"], "status_fatura": "em aberto, vence hoje", "canal": "chat"}
    r_ctx = router.predict(state_ctx, perguntas, model=MODELO)

    saida = {
        "ambiente": {"python": sys.version.split()[0], "sistema": platform.system(), "laya": version("laya"),
                     "modelo": MODELO, "data": datetime.now().isoformat(timespec="seconds"),
                     "versao_perguntas": versao_arquivo("perguntas.json"),
                     "versao_politica": f"{politica['versao']} ({versao_arquivo('politica_de_decisao.json')})",
                     "gabarito": fonte_gabarito},
        "duvidas": registros,
        "extra_state_com_contexto": {"state": state_ctx, "resumo": resumir(r_ctx), "resposta_completa": r_ctx},
    }
    (PASTA / "resultados.json").write_text(json.dumps(saida, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    with open(PASTA / "resultados.csv", "w", newline="", encoding="utf-8-sig") as f:
        campos = (["id", "tipo", "texto", "ms"] + list(registros[0]["resumo"]) + ["caminho", "prioridade", "motivo"]
                  + ["gab_categoria", "gab_urgente", "gab_complexidade"])
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
        w.writeheader()
        for reg in registros:
            g = reg["gabarito"]
            w.writerow({"id": reg["id"], "tipo": reg["tipo"], "texto": reg["texto"], "ms": reg["ms"], **reg["resumo"],
                        **reg["decisao"],
                        "gab_categoria": g["categoria"], "gab_urgente": g["urgente"], "gab_complexidade": g["complexidade"]})

    # ---------- tabela no terminal ----------
    amb = saida["ambiente"]
    print(f"\nLaya {amb['laya']} | modelo {MODELO} | perguntas {amb['versao_perguntas']} | política {amb['versao_politica']}")
    print(f"Gabarito: {amb['gabarito']}\n")
    print(f"{'#':>2}  {'categoria':<18}{'p':>5}{'margem':>8}  {'urg(noul)':>9}  {'urg(choice)':<13}{'complex.':<10}{'conf':>5}{'ms':>6}  caminho")
    acertos = {"categoria": 0, "urgente": 0, "complexidade": 0}
    for reg in registros:
        s, g = reg["resumo"], reg["gabarito"]
        ok_cat = s["categoria"] == g["categoria"]
        ok_urg = isinstance(s["urgente_noul"], (int, float)) and (s["urgente_noul"] >= 0.5) == g["urgente"]
        ok_cpx = nivel(s["complexidade"]) == NIVEIS[g["complexidade"]]
        acertos["categoria"] += ok_cat; acertos["urgente"] += ok_urg; acertos["complexidade"] += ok_cpx
        marca = lambda ok: "✓" if ok else "✗"
        print(f"{reg['id']:>2}  {str(s['categoria']):<16}{marca(ok_cat)} {s['prob_categoria'] or 0:>5.2f}{s['margem_top2'] or 0:>8.2f}  "
              f"{s['urgente_noul'] or 0:>7.2f} {marca(ok_urg)}  {str(s['urgente_choice']):<13}"
              f"{nivel(s['complexidade']):<8}{marca(ok_cpx)} {s['conf_categoria'] or 0:>5.2f}{reg['ms']:>6}  {reg['decisao']['caminho']} ({reg['decisao']['prioridade']})")
    n = len(registros)
    print(f"\nAcertos contra o seu gabarito: categoria {acertos['categoria']}/{n} · "
          f"urgência {acertos['urgente']}/{n} · complexidade {acertos['complexidade']}/{n}")
    if amb["gabarito"].startswith("Thiago"):
        conc = {c: sum(reg["gabarito"][c] == reg["gabarito_claude"][c] for reg in registros) for c in ("categoria", "urgente", "complexidade")}
        print(f"Concordância entre os anotadores (Thiago x Claude): categoria {conc['categoria']}/{n} · "
              f"urgência {conc['urgente']}/{n} · complexidade {conc['complexidade']}/{n}")
    print("\nCaminhos e motivos:")
    for reg in registros:
        print(f"  {reg['id']:>2}. {reg['decisao']['caminho']:<11} {reg['decisao']['motivo']}")
    s0, s1 = registros[0]["resumo"], saida["extra_state_com_contexto"]["resumo"]
    print(f"Dúvida 1 sem contexto: urgência {s0['urgente_noul']} | com 'vence hoje' no state: {s1['urgente_noul']}")
    print("\nArquivos gravados: resultados.json e resultados.csv")


if __name__ == "__main__":
    main()
