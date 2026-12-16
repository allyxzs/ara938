"""CLI do ARA 938: demo, auditar, grafico, serve."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import AVISO, auditar, grafico_svg
from .server import PORTA_PADRAO, servir

_SIMBOLO = {"permitido": "✓", "proibido": "✗", "conflito": "!", "sem_regra": "—"}


def imprimir_resultado(r: dict) -> None:
    resumo = r["resumo"]
    print("ARA 938 — Governança de Agentes (sala de conselho)")
    print(AVISO)
    print()
    print(f"papeis: {resumo['n_papeis']} ({', '.join(r['papeis'])})")
    print(f"agentes: {resumo['n_agentes']}")
    for agente in r["agentes"]:
        print(f"  {agente['nome']}: {', '.join(agente['papeis']) or '(sem papel)'}")
    print(f"acoes: {resumo['n_acoes']} ({', '.join(r['acoes'])})")
    print()
    print("matriz papel x acao (✓ permitido · ✗ proibido · ! permite e proíbe · — sem regra):")
    largura = max(len(p) for p in r["papeis"])
    cabecalho = " " * (largura + 2) + "  ".join(f"{a[:18]:>18}" for a in r["acoes"])
    print(cabecalho)
    for papel in r["papeis"]:
        celulas = "  ".join(f"{_SIMBOLO[r['matriz'][papel][a]]:>18}" for a in r["acoes"])
        print(f"  {papel:<{largura}} {celulas}")
    print()
    print("quem pode o que:")
    for acao in r["acoes"]:
        q = r["quem_pode"][acao]
        quorum = q["quorum"] if q["quorum"] is not None else "—"
        print(f"  {acao}: executa [{', '.join(q['executar']) or 'ninguém'}] · "
              f"aprova [{', '.join(q['aprovar']) or 'ninguém'}] · quórum {quorum}")
    print()
    print(f"conflitos: {resumo['n_conflitos']}")
    for conflito in r["conflitos"]:
        print(f"  [{conflito['tipo']}] {conflito['detalhe']}")
    print()
    print("ata — trilha de responsabilidade:")
    for item in r["trilha"]:
        regra = item["regra_aplicada"]
        regra_txt = (f"aprovadores {', '.join(regra['aprovadores'])}, "
                      f"quórum {regra['quorum']}") if regra else "sem regra de aprovação"
        print(f"  {item['id']} {item['acao']}: proponente {item['proponente']} · "
              f"aprovações válidas [{', '.join(item['aprovacoes_validas']) or 'nenhuma'}] · "
              f"regra ({regra_txt}) · veredito {item['veredito']}")
        for invalida in item["aprovacoes_invalidas"]:
            print(f"      aprovação inválida de {invalida['agente']}: {invalida['motivo']}")
        for motivo in item["motivos"]:
            print(f"      {motivo}")
    print()
    print(f"propostas: {resumo['n_propostas']}")
    print(f"propostas_aprovadas: {resumo['aprovadas']}")
    print(f"propostas_pendentes: {resumo['pendentes']}")
    print(f"propostas_rejeitadas: {resumo['rejeitadas']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara938",
        description=(
            "ARA 938 — Governança de Agentes (sala de conselho). Matriz de "
            "papéis/permissões, quem aprova o quê, conflitos de regra e ata "
            "de responsabilidade. Simulação rotulada: conselho fictício, "
            "não governa agente real, sem rede."
        ),
    )
    parser.add_argument("--version", action="version", version=f"ara938 {__version__}")
    sub = parser.add_subparsers(dest="comando")

    sub.add_parser("demo", help="conselho fictício da demo (conflitos plantados)")

    p_aud = sub.add_parser(
        "auditar", help="audita um conselho de um arquivo JSON (veja exemplo/conselho.json)")
    p_aud.add_argument("arquivo", nargs="?", help="JSON do conselho; sem arquivo, a demo")

    p_graf = sub.add_parser("grafico", help="matriz papel x ação em SVG (demo)")
    p_graf.add_argument("arquivo", nargs="?", help="arquivo de saída (padrão: stdout)")

    p_serve = sub.add_parser("serve", help=f"sala de conselho web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando is None:
            parser.print_help()
            return 0
        if args.comando == "demo":
            imprimir_resultado(auditar())
        elif args.comando == "auditar":
            dados = None
            if args.arquivo:
                with open(args.arquivo, encoding="utf-8") as f:
                    dados = json.load(f)
                if not isinstance(dados, dict):
                    raise ValueError("arquivo precisa conter um objeto JSON do conselho")
            imprimir_resultado(auditar(dados))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
