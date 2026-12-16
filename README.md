<p align="center"><img src="assets/demo.gif" alt="ARA 938 em ação: a ata é lida linha a linha na sala de conselho" width="820"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 938: mesa oval de conselho com seis cadeiras nomeadas" width="150"></p>

# ARA 938 — Governança de Agentes

**Quem pode o quê, quem aprova o quê — e quem responde por cada decisão, com a ata aberta.**

> ⚠️ **Simulação rotulada:** conselho, agentes e propostas são fictícios e vêm do JSON que você informa. O ARA 938 **não governa agente real nenhum, não executa ação nenhuma** e não usa rede. É uma sala de conselho de brinquedo para pensar a governança antes de ela virar problema.

Ferramenta local e privada da família ARA (9xx Inteligência & Pesquisa): só biblioteca padrão de Python, servidor apenas em `127.0.0.1:9380`, sem CDN, sem telemetria, sem dependências.

## O que faz

Você descreve um ecossistema de agentes fictício em JSON — papéis, agentes e seus papéis, permissões por papel, proibições, regras de aprovação (ação → papéis que aprovam + quórum) e propostas/decisões — e o motor devolve:

- **Matriz papel × ação**: ✓ permitido, ✗ proibido, ! permite e proíbe, — sem regra.
- **Quem pode o quê**: para cada ação, quais agentes executam, quais aprovam e qual é o quórum.
- **Conflitos detectados**: segregação violada (o mesmo agente propõe/executa e aprova a própria ação), regra que permite e proíbe a mesma coisa, ação sem aprovador, quórum impossível, regra de aprovação duplicada divergente e agente sem papel.
- **Ata — trilha de responsabilidade**: por proposta, quem propôs (e com quais papéis), aprovações válidas e inválidas com o motivo, a regra aplicada e o veredito (aprovada, pendente ou rejeitada).

Na interface web, isso vira uma **sala de conselho**: mesa oval de mogno vista de cima sobre tapete verde, cadeiras nomeadas com o papel de cada agente (vermelha para quem está citado num conflito ou proposta rejeitada), ata pautada ao lado com carimbo de veredito, matriz em quadro emoldurado e conflitos como bilhetes pregados na parede.

## Exemplo conferido (saída real da demo)

A demo é um conselho fictício de 6 agentes e 5 papéis, com conflitos plantados de propósito (o executor pode e não pode gastar, um quórum impossível, uma autoaprovação):

```console
$ ./bin/ara938 demo
ARA 938 — Governança de Agentes (sala de conselho)
Simulação rotulada: conselho, agentes e propostas fictícios — não governa agente real nenhum, não executa ação nenhuma, sem rede.

papeis: 5 (presidente, secretaria, executor, auditor, observador)
agentes: 6
  Marina: presidente
  Theo: secretaria
  Ada: executor
  Bento: executor, auditor
  Cora: auditor
  Dario: observador
acoes: 6 (alterar_regra, arquivar_ata, auditar_contas, convocar_sessao, gastar_orcamento, publicar_relatorio)

matriz papel x acao (✓ permitido · ✗ proibido · ! permite e proíbe · — sem regra):
                 alterar_regra        arquivar_ata      auditar_contas     convocar_sessao    gastar_orcamento  publicar_relatorio
  presidente                  ✓                   —                   —                   ✓                   —                   —
  secretaria                  —                   ✓                   —                   ✓                   —                   —
  executor                    —                   —                   —                   —                   !                   ✓
  auditor                     —                   —                   ✓                   —                   —                   —
  observador                  —                   —                   —                   —                   —                   —

quem pode o que:
  alterar_regra: executa [Marina] · aprova [Marina, Theo, Bento, Cora] · quórum 5
  arquivar_ata: executa [Theo] · aprova [Marina, Theo] · quórum 1
  auditar_contas: executa [Bento, Cora] · aprova [ninguém] · quórum —
  convocar_sessao: executa [Marina, Theo] · aprova [ninguém] · quórum —
  gastar_orcamento: executa [ninguém] · aprova [Marina, Bento, Cora] · quórum 2
  publicar_relatorio: executa [Ada, Bento] · aprova [Marina, Bento, Cora] · quórum 2

conflitos: 5
  [acao_sem_aprovador] ação 'auditar_contas' não tem regra/papel aprovador
  [acao_sem_aprovador] ação 'convocar_sessao' não tem regra/papel aprovador
  [permite_e_proibe] regra permite e proíbe 'gastar_orcamento' para o papel 'executor'
  [quorum_impossivel] ação 'alterar_regra' exige quórum 5, mas só 4 agente(s) podem aprovar
  [segregacao_violada] Bento executa/propõe e aprova a própria ação 'publicar_relatorio' na proposta P-02

ata — trilha de responsabilidade:
  P-01 publicar_relatorio: proponente Ada · aprovações válidas [Marina, Cora] · regra (aprovadores presidente, auditor, quórum 2) · veredito aprovada
      quórum atingido: 2/2 aprovações válidas
  P-02 publicar_relatorio: proponente Bento · aprovações válidas [Marina] · regra (aprovadores presidente, auditor, quórum 2) · veredito pendente
      aprovação inválida de Bento: segregação violada: aprova a própria ação
      quórum não atingido: 1/2 aprovações válidas
  P-03 gastar_orcamento: proponente Ada · aprovações válidas [Marina, Cora] · regra (aprovadores presidente, auditor, quórum 2) · veredito rejeitada
      regra contraditória (permite e proíbe) para executor
  P-04 arquivar_ata: proponente Theo · aprovações válidas [Marina] · regra (aprovadores presidente, secretaria, quórum 1) · veredito aprovada
      quórum atingido: 1/1 aprovações válidas
  P-05 alterar_regra: proponente Marina · aprovações válidas [Theo, Cora, Bento] · regra (aprovadores presidente, secretaria, auditor, quórum 5) · veredito pendente
      quórum não atingido: 3/5 aprovações válidas
      quórum impossível sem o proponente: só 3 elegível(is)
  P-06 publicar_relatorio: proponente Dario · aprovações válidas [Marina, Cora] · regra (aprovadores presidente, auditor, quórum 2) · veredito rejeitada
      Dario não tem permissão para executar 'publicar_relatorio'

propostas: 6
propostas_aprovadas: 2
propostas_pendentes: 2
propostas_rejeitadas: 2
```

<p align="center"><img src="assets/print.png" alt="Print da sala de conselho: mesa oval, cadeiras nomeadas e ata com vereditos" width="820"></p>

<p align="center"><img src="assets/grafico.svg" alt="Matriz papel x ação gerada pelo próprio código" width="820"></p>

## Como rodar

Requer Python 3.12+ (só biblioteca padrão).

```bash
./bin/ara938 demo                              # conselho fictício da demo
./bin/ara938 auditar exemplo/conselho.json     # audita o seu conselho (JSON)
./bin/ara938 grafico assets/grafico.svg        # matriz papel x ação em SVG
./bin/ara938 serve                             # sala de conselho em http://127.0.0.1:9380
./bin/ara938 --version
./bin/ara938 --help
```

Ou via Makefile: `make demo`, `make serve`, `make test`, `make check`, `make grafico`, `make assets`.

### Formato do conselho (JSON)

Veja [`exemplo/conselho.json`](exemplo/conselho.json). Resumo:

```json
{
  "papeis": ["presidente", "executor", "auditor"],
  "agentes": [{"nome": "Ada", "papeis": ["executor"]}],
  "permissoes": {"executor": ["publicar_relatorio"]},
  "proibicoes": {"executor": ["gastar_orcamento"]},
  "regras": [{"tipo": "permite", "papel": "auditor", "acao": "auditar_contas"}],
  "regras_aprovacao": [
    {"acao": "publicar_relatorio", "aprovadores": ["presidente", "auditor"], "quorum": 2}
  ],
  "propostas": [
    {"id": "P-01", "acao": "publicar_relatorio", "proponente": "Ada",
      "aprovacoes": ["Marina", "Cora"]}
  ]
}
```

`proibicoes` e `regras` são opcionais. Quem propõe nunca conta como aprovador da própria proposta (segregação de funções), aprovação repetida conta uma vez só, e aprovar sem o papel certo é registrado como aprovação inválida na ata.

## API JSON (só local)

Com `./bin/ara938 serve` no ar:

| Rota | O que devolve |
|---|---|
| `GET /` | a sala de conselho (HTML inline, sem CDN) |
| `GET /api/health` | `{"ok": true, "status": "ok", "agente": "ara938", "nome": "Governança de Agentes", "porta": 9380, "simulacao": true}` |
| `GET /api/demo` | auditoria completa do conselho fictício da demo |
| `POST /api/auditar` | corpo = JSON do conselho; devolve matriz, quem-pode, conflitos, ata e resumo (400 com `erro` se inválido) |

Toda resposta de auditoria traz `"simulacao": true` e o aviso de simulação.

## Testes

```bash
python3 -m unittest discover -s tests -v   # ou: make test
make check                                  # testes + gráfico byte a byte + demo + exemplo
```

São 22 testes cobrindo matriz e quem-pode, cada tipo de conflito (segregação, permite-e-proíbe, sem aprovador, quórum impossível, regra duplicada, agente sem papel), a trilha de responsabilidade e os vereditos, validação de entrada, determinismo da demo/gráfico e o servidor (health, demo, POST, página, erros 400/404).

## Privacidade

Tudo roda na sua máquina: o servidor escuta só em `127.0.0.1:9380`, não há chamadas de rede, CDN, telemetria nem dependências externas. O conselho que você auditar não sai do processo — e, sendo simulação, nem deveria descrever agentes reais com segredos dentro.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [`LICENSE`](LICENSE).
