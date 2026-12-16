"""Núcleo do ARA 938: matriz de papéis/permissões, regras de aprovação,
detecção de conflitos e trilha de responsabilidade por decisão.

SIMULAÇÃO ROTULADA: tudo aqui é fictício — agentes, papéis e propostas vêm
do JSON que você informa (a demo usa um conselho inventado). Nada é
executado de verdade, nenhum agente real é governado e não há rede.
Serve para pensar a governança antes: quem pode executar, quem aprova,
onde falta aprovador, onde o quórum é impossível e onde alguém aprova a
própria ação (segregação de funções violada).

Formato de entrada (JSON):
{
  "papeis": ["presidente", "executor", "auditor"],
  "agentes": [{"nome": "Ada", "papeis": ["executor"]}, ...],
  "permissoes": {"executor": ["publicar_relatorio"]},
  "proibicoes": {"executor": ["gastar_orcamento"]},          (opcional)
  "regras": [{"tipo": "permite"|"proibe", "papel": ..., "acao": ...}],
                                                                 (opcional)
  "regras_aprovacao": [
    {"acao": "publicar_relatorio",
     "aprovadores": ["presidente", "auditor"], "quorum": 2}
  ],
  "propostas": [
    {"id": "P-01", "acao": "publicar_relatorio",
     "proponente": "Ada", "aprovacoes": ["Marina", "Cora"]}
  ]
}
"""

from __future__ import annotations

import copy
from xml.sax.saxutils import escape

AVISO = (
    "Simulação rotulada: conselho, agentes e propostas fictícios — "
    "não governa agente real nenhum, não executa ação nenhuma, sem rede."
)

CONSELHO_DEMO = {
    "papeis": ["presidente", "secretaria", "executor", "auditor", "observador"],
    "agentes": [
        {"nome": "Marina", "papeis": ["presidente"]},
        {"nome": "Theo", "papeis": ["secretaria"]},
        {"nome": "Ada", "papeis": ["executor"]},
        {"nome": "Bento", "papeis": ["executor", "auditor"]},
        {"nome": "Cora", "papeis": ["auditor"]},
        {"nome": "Dario", "papeis": ["observador"]},
    ],
    "permissoes": {
        "presidente": ["convocar_sessao", "alterar_regra"],
        "secretaria": ["convocar_sessao", "arquivar_ata"],
        "executor": ["publicar_relatorio", "gastar_orcamento"],
        "auditor": ["auditar_contas"],
        "observador": [],
    },
    # Conflito plantado de propósito: o executor pode E não pode gastar.
    "proibicoes": {"executor": ["gastar_orcamento"]},
    "regras_aprovacao": [
        {"acao": "publicar_relatorio",
         "aprovadores": ["presidente", "auditor"], "quorum": 2},
        {"acao": "gastar_orcamento",
         "aprovadores": ["presidente", "auditor"], "quorum": 2},
        {"acao": "arquivar_ata",
         "aprovadores": ["presidente", "secretaria"], "quorum": 1},
        # Quórum plantado impossível: só há 4 agentes aprovadores possíveis.
        {"acao": "alterar_regra",
         "aprovadores": ["presidente", "secretaria", "auditor"], "quorum": 5},
        # convocar_sessao e auditar_contas ficam sem regra: sem aprovador.
    ],
    "propostas": [
        {"id": "P-01", "acao": "publicar_relatorio", "proponente": "Ada",
         "aprovacoes": ["Marina", "Cora"]},
        {"id": "P-02", "acao": "publicar_relatorio", "proponente": "Bento",
         "aprovacoes": ["Bento", "Marina"]},
        {"id": "P-03", "acao": "gastar_orcamento", "proponente": "Ada",
         "aprovacoes": ["Marina", "Cora"]},
        {"id": "P-04", "acao": "arquivar_ata", "proponente": "Theo",
         "aprovacoes": ["Marina"]},
        {"id": "P-05", "acao": "alterar_regra", "proponente": "Marina",
         "aprovacoes": ["Theo", "Cora", "Bento"]},
        {"id": "P-06", "acao": "publicar_relatorio", "proponente": "Dario",
         "aprovacoes": ["Marina", "Cora"]},
    ],
}


# ---------------------------------------------------------------- validação

def _lista_textos(valor, campo: str) -> list[str]:
    if not isinstance(valor, list) or not all(
        isinstance(v, str) and v.strip() for v in valor
    ):
        raise ValueError(f"'{campo}' precisa ser uma lista de textos não vazios")
    if len(set(valor)) != len(valor):
        raise ValueError(f"'{campo}' tem itens repetidos")
    return list(valor)


def _mapa_papel_acoes(valor, campo: str, papeis: list[str]) -> dict[str, list[str]]:
    if valor is None:
        return {}
    if not isinstance(valor, dict):
        raise ValueError(f"'{campo}' precisa ser um objeto papel -> [ações]")
    saida = {}
    for papel, acoes in valor.items():
        if papel not in papeis:
            raise ValueError(f"'{campo}' cita papel desconhecido: {papel!r}")
        saida[papel] = _lista_textos(acoes, f"{campo}.{papel}")
    return saida


def validar(dados: dict | None) -> dict:
    """Valida e normaliza o conselho; erro claro se algo estiver fora."""
    if dados is None or dados == {}:
        dados = copy.deepcopy(CONSELHO_DEMO)
    if not isinstance(dados, dict):
        raise ValueError("entrada precisa ser um objeto JSON do conselho")

    papeis = _lista_textos(dados.get("papeis"), "papeis")
    if not papeis:
        raise ValueError("'papeis' não pode ser vazio")

    agentes_brutos = dados.get("agentes")
    if not isinstance(agentes_brutos, list) or not agentes_brutos:
        raise ValueError("'agentes' precisa ser uma lista não vazia")
    agentes, nomes = [], set()
    for item in agentes_brutos:
        if not isinstance(item, dict) or not isinstance(item.get("nome"), str) \
                or not item["nome"].strip():
            raise ValueError("cada agente precisa de 'nome' (texto não vazio)")
        nome = item["nome"]
        if nome in nomes:
            raise ValueError(f"agente repetido: {nome!r}")
        nomes.add(nome)
        papeis_agente = _lista_textos(item.get("papeis", []), f"agentes.{nome}.papeis")
        for papel in papeis_agente:
            if papel not in papeis:
                raise ValueError(f"agente {nome!r} cita papel desconhecido: {papel!r}")
        agentes.append({"nome": nome, "papeis": papeis_agente})

    permissoes = _mapa_papel_acoes(dados.get("permissoes", {}), "permissoes", papeis)
    proibicoes = _mapa_papel_acoes(dados.get("proibicoes", {}), "proibicoes", papeis)

    # Regras soltas permite/proibe somam-se aos mapas acima.
    regras = dados.get("regras", [])
    if not isinstance(regras, list):
        raise ValueError("'regras' precisa ser uma lista")
    for regra in regras:
        if not isinstance(regra, dict) or regra.get("tipo") not in ("permite", "proibe") \
                or not isinstance(regra.get("acao"), str) or not regra["acao"].strip():
            raise ValueError("cada regra precisa de tipo 'permite'/'proibe' e 'acao'")
        papel = regra.get("papel")
        if papel not in papeis:
            raise ValueError(f"regra cita papel desconhecido: {papel!r}")
        alvo = permissoes if regra["tipo"] == "permite" else proibicoes
        if regra["acao"] not in alvo.setdefault(papel, []):
            alvo[papel].append(regra["acao"])

    regras_aprovacao_brutas = dados.get("regras_aprovacao", [])
    if not isinstance(regras_aprovacao_brutas, list):
        raise ValueError("'regras_aprovacao' precisa ser uma lista")
    regras_aprovacao = []
    for regra in regras_aprovacao_brutas:
        if not isinstance(regra, dict) or not isinstance(regra.get("acao"), str) \
                or not regra["acao"].strip():
            raise ValueError("cada regra de aprovação precisa de 'acao'")
        aprovadores = _lista_textos(
            regra.get("aprovadores", []), f"regras_aprovacao.{regra['acao']}.aprovadores")
        for papel in aprovadores:
            if papel not in papeis:
                raise ValueError(
                    f"regra de {regra['acao']!r} cita aprovador desconhecido: {papel!r}")
        quorum = regra.get("quorum", 1)
        if isinstance(quorum, bool) or not isinstance(quorum, int) or quorum < 1:
            raise ValueError(f"quórum de {regra['acao']!r} precisa ser inteiro >= 1")
        regras_aprovacao.append(
            {"acao": regra["acao"], "aprovadores": aprovadores, "quorum": quorum})

    propostas_brutas = dados.get("propostas", [])
    if not isinstance(propostas_brutas, list):
        raise ValueError("'propostas' precisa ser uma lista")
    propostas, ids = [], set()
    for i, item in enumerate(propostas_brutas, 1):
        if not isinstance(item, dict) or not isinstance(item.get("acao"), str) \
                or not item["acao"].strip():
            raise ValueError("cada proposta precisa de 'acao'")
        pid = item.get("id", f"P-{i:02d}")
        if not isinstance(pid, str) or not pid.strip():
            raise ValueError("id de proposta precisa ser texto não vazio")
        if pid in ids:
            raise ValueError(f"proposta repetida: {pid!r}")
        ids.add(pid)
        proponente = item.get("proponente")
        if proponente not in nomes:
            raise ValueError(f"proposta {pid} cita proponente desconhecido: {proponente!r}")
        aprovacoes = item.get("aprovacoes", [])
        if not isinstance(aprovacoes, list) or not all(
                isinstance(a, str) for a in aprovacoes):
            raise ValueError(f"proposta {pid}: 'aprovacoes' precisa ser lista de nomes")
        for nome in aprovacoes:
            if nome not in nomes:
                raise ValueError(f"proposta {pid} cita aprovador desconhecido: {nome!r}")
        propostas.append({"id": pid, "acao": item["acao"],
                          "proponente": proponente, "aprovacoes": list(aprovacoes)})

    return {
        "papeis": papeis,
        "agentes": agentes,
        "permissoes": permissoes,
        "proibicoes": proibicoes,
        "regras_aprovacao": regras_aprovacao,
        "propostas": propostas,
    }


# ------------------------------------------------------------------- motor

def auditar(dados: dict | None = None) -> dict:
    """Monta matriz, quem-pode, conflitos e trilha de responsabilidade."""
    c = validar(dados)
    papeis, agentes = c["papeis"], c["agentes"]
    papeis_de = {a["nome"]: a["papeis"] for a in agentes}

    acoes = sorted(
        {acao for lista in c["permissoes"].values() for acao in lista}
        | {acao for lista in c["proibicoes"].values() for acao in lista}
        | {r["acao"] for r in c["regras_aprovacao"]}
        | {p["acao"] for p in c["propostas"]}
    )

    # Matriz papel x ação: permitido / proibido / conflito / sem_regra.
    matriz: dict[str, dict[str, str]] = {}
    conflitos: list[dict] = []
    for papel in papeis:
        matriz[papel] = {}
        for acao in acoes:
            permite = acao in c["permissoes"].get(papel, [])
            proibe = acao in c["proibicoes"].get(papel, [])
            if permite and proibe:
                matriz[papel][acao] = "conflito"
                conflitos.append({
                    "tipo": "permite_e_proibe", "papel": papel, "acao": acao,
                    "detalhe": f"regra permite e proíbe '{acao}' para o papel '{papel}'",
                })
            elif permite:
                matriz[papel][acao] = "permitido"
            elif proibe:
                matriz[papel][acao] = "proibido"
            else:
                matriz[papel][acao] = "sem_regra"

    # Regras de aprovação: primeira vale; duplicada divergente é conflito.
    regra_de: dict[str, dict] = {}
    for regra in c["regras_aprovacao"]:
        anterior = regra_de.get(regra["acao"])
        if anterior is None:
            regra_de[regra["acao"]] = regra
        elif anterior != regra:
            conflitos.append({
                "tipo": "regra_duplicada", "acao": regra["acao"],
                "detalhe": f"duas regras de aprovação divergentes para '{regra['acao']}'",
            })

    def agentes_com(papeis_alvo: list[str]) -> list[str]:
        return [a["nome"] for a in agentes
                if any(p in papeis_alvo for p in a["papeis"])]

    quem_pode: dict[str, dict] = {}
    for acao in acoes:
        papeis_executores = [p for p in papeis if matriz[p][acao] == "permitido"]
        regra = regra_de.get(acao)
        papeis_aprovadores = list(regra["aprovadores"]) if regra else []
        aprovadores = agentes_com(papeis_aprovadores)
        quem_pode[acao] = {
            "papeis_executores": papeis_executores,
            "executar": agentes_com(papeis_executores),
            "papeis_aprovadores": papeis_aprovadores,
            "aprovar": aprovadores,
            "quorum": regra["quorum"] if regra else None,
        }
        if regra is None or not papeis_aprovadores:
            conflitos.append({
                "tipo": "acao_sem_aprovador", "acao": acao,
                "detalhe": f"ação '{acao}' não tem regra/papel aprovador",
            })
        elif not aprovadores:
            conflitos.append({
                "tipo": "acao_sem_aprovador", "acao": acao,
                "detalhe": f"ação '{acao}': papéis aprovadores sem nenhum agente",
            })
        elif regra["quorum"] > len(aprovadores):
            conflitos.append({
                "tipo": "quorum_impossivel", "acao": acao,
                "detalhe": (f"ação '{acao}' exige quórum {regra['quorum']}, mas só "
                            f"{len(aprovadores)} agente(s) podem aprovar"),
            })

    for agente in agentes:
        if not agente["papeis"]:
            conflitos.append({
                "tipo": "agente_sem_papel", "agente": agente["nome"],
                "detalhe": f"agente '{agente['nome']}' não tem papel nenhum",
            })

    # Trilha de responsabilidade, proposta a proposta.
    trilha = []
    for proposta in c["propostas"]:
        acao, proponente = proposta["acao"], proposta["proponente"]
        regra = regra_de.get(acao)
        motivos: list[str] = []
        validas: list[str] = []
        invalidas: list[dict] = []
        vistos: set[str] = set()
        for nome in proposta["aprovacoes"]:
            if nome in vistos:
                invalidas.append({"agente": nome, "motivo": "aprovação repetida"})
                continue
            vistos.add(nome)
            if nome == proponente:
                invalidas.append({"agente": nome,
                                  "motivo": "segregação violada: aprova a própria ação"})
                conflitos.append({
                    "tipo": "segregacao_violada", "acao": acao,
                    "agente": nome, "proposta": proposta["id"],
                    "detalhe": (f"{nome} executa/propõe e aprova a própria ação "
                                f"'{acao}' na proposta {proposta['id']}"),
                })
            elif regra is None or not any(
                    p in regra["aprovadores"] for p in papeis_de[nome]):
                invalidas.append({"agente": nome,
                                  "motivo": "papel sem poder de aprovar esta ação"})
            else:
                validas.append(nome)

        papeis_proponente = papeis_de[proponente]
        em_conflito = [p for p in papeis_proponente if matriz[p][acao] == "conflito"]
        pode_executar = proponente in quem_pode[acao]["executar"]
        if em_conflito:
            veredito = "rejeitada"
            motivos.append(
                f"regra contraditória (permite e proíbe) para {', '.join(em_conflito)}")
        elif not pode_executar:
            veredito = "rejeitada"
            motivos.append(f"{proponente} não tem permissão para executar '{acao}'")
        elif regra is None or not regra["aprovadores"]:
            veredito = "pendente"
            motivos.append("ação sem aprovador definido: ninguém pode aprovar")
        elif len(validas) >= regra["quorum"]:
            veredito = "aprovada"
            motivos.append(
                f"quórum atingido: {len(validas)}/{regra['quorum']} aprovações válidas")
        else:
            veredito = "pendente"
            motivos.append(
                f"quórum não atingido: {len(validas)}/{regra['quorum']} aprovações válidas")
            elegiveis = [n for n in quem_pode[acao]["aprovar"] if n != proponente]
            if regra["quorum"] > len(elegiveis):
                motivos.append(
                    f"quórum impossível sem o proponente: só {len(elegiveis)} elegível(is)")

        trilha.append({
            "id": proposta["id"], "acao": acao, "proponente": proponente,
            "papeis_proponente": papeis_proponente,
            "aprovacoes": proposta["aprovacoes"],
            "aprovacoes_validas": validas,
            "aprovacoes_invalidas": invalidas,
            "regra_aplicada": (
                {"aprovadores": regra["aprovadores"], "quorum": regra["quorum"]}
                if regra else None),
            "veredito": veredito,
            "motivos": motivos,
        })

    conflitos.sort(key=lambda x: (x["tipo"], x.get("acao", ""), x.get("detalhe", "")))
    contagem = {v: sum(1 for t in trilha if t["veredito"] == v)
                for v in ("aprovada", "pendente", "rejeitada")}
    return {
        "simulacao": True,
        "aviso": AVISO,
        "papeis": papeis,
        "agentes": agentes,
        "acoes": acoes,
        "matriz": matriz,
        "quem_pode": quem_pode,
        "conflitos": conflitos,
        "trilha": trilha,
        "resumo": {
            "n_papeis": len(papeis),
            "n_agentes": len(agentes),
            "n_acoes": len(acoes),
            "n_conflitos": len(conflitos),
            "n_propostas": len(trilha),
            "aprovadas": contagem["aprovada"],
            "pendentes": contagem["pendente"],
            "rejeitadas": contagem["rejeitada"],
        },
    }


# ------------------------------------------------------------------ gráfico

_SIMBOLO = {"permitido": "✓", "proibido": "✗", "conflito": "!", "sem_regra": "—"}
_COR = {"permitido": "#2e6f5e", "proibido": "#8a2f27",
        "conflito": "#b03a2e", "sem_regra": "#b9a888"}


def grafico_svg(resultado: dict | None = None) -> str:
    """Matriz papel x ação em SVG determinístico (demo por padrão)."""
    r = resultado or auditar()
    papeis, acoes = r["papeis"], r["acoes"]
    col, linha = 118, 34
    x0, y0 = 150, 108
    largura = x0 + col * len(acoes) + 24
    altura = y0 + linha * len(papeis) + 64
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#f7efdb"/>',
        '<text x="24" y="38" font-family="Georgia,serif" font-size="21" fill="#3d2a16">'
        "ARA 938 · Matriz de papéis × ações</text>",
        f'<text x="24" y="60" font-family="monospace" font-size="12" fill="#7a5c2e">'
        f"✓ permitido · ✗ proibido · ! permite e proíbe · — sem regra · "
        f"conflitos: {r['resumo']['n_conflitos']} · simulação, conselho fictício</text>",
    ]
    for j, acao in enumerate(acoes):
        x = x0 + j * col + col / 2
        partes.append(
            f'<text x="{x:.0f}" y="{y0 - 10}" font-family="monospace" font-size="10.5" '
            f'fill="#3d2a16" text-anchor="middle">{escape(acao)}</text>')
    for i, papel in enumerate(papeis):
        y = y0 + i * linha
        partes.append(
            f'<text x="{x0 - 10}" y="{y + 22}" font-family="Georgia,serif" font-size="13" '
            f'fill="#3d2a16" text-anchor="end">{escape(papel)}</text>')
        for j, acao in enumerate(acoes):
            estado = r["matriz"][papel][acao]
            x = x0 + j * col
            fundo = "#f3d9d4" if estado == "conflito" else "#fffaf0"
            partes.append(
                f'<rect x="{x + 2}" y="{y + 2}" width="{col - 4}" height="{linha - 4}" '
                f'fill="{fundo}" stroke="#c9b48a"/>')
            partes.append(
                f'<text x="{x + col / 2:.0f}" y="{y + 23}" font-family="monospace" '
                f'font-size="15" font-weight="bold" fill="{_COR[estado]}" '
                f'text-anchor="middle">{_SIMBOLO[estado]}</text>')
    partes.append(
        f'<text x="24" y="{altura - 18}" font-family="monospace" font-size="11" '
        f'fill="#7a5c2e">propostas: {r["resumo"]["aprovadas"]} aprovada(s) · '
        f'{r["resumo"]["pendentes"]} pendente(s) · {r["resumo"]["rejeitadas"]} '
        f'rejeitada(s) · nada aqui governa agente real</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
