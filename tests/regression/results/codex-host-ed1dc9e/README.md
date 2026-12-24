# Regressão com invocação pelo host do Codex

## Procedimento observado

- Referência: `853795d6ecf88200356c58b20e2cb73aac1f1e5f` (v0.1.0).
  Candidata: `ed1dc9e9b1a2a5e25d777cc9c0d72aba75e4416d`, a `main` com o
  escopo da v0.2.0 e da v0.3.0 integrado (#23–#50). Os dois pacotes
  declaram a versão 0.1.0 nos metadados; não há tag intermediária.
- Host: `codex-cli 0.178.0` via app-server, com conta ChatGPT e sem API key.
  Modelo `gpt-6-luna` nos 12 turnos. A conta não oferece GPT-6.2 Sol, então
  as notas abaixo não se comparam diretamente às do piloto.
- Cada turno usou um projeto vazio e um `CODEX_HOME` isolado, em uma thread
  efêmera e com sandbox somente leitura. A entrada foi `../../prompt.md`
  concatenado ao caso. No braço da skill, o pacote verificado da revisão
  foi instalado no projeto, o host confirmou a descoberta e a skill foi
  anexada como item `skill` do turno. O texto também levou o prefixo
  "Apply Adversarial Analysis Pro in Default Native." O controle rodou sem
  a skill instalada.
- Nota cega: um avaliador novo recebeu a rubrica, os casos e as 12
  respostas com IDs embaralhados, sem braço nem revisão. A chave foi
  aplicada depois da nota.

## Resultados

| Caso | Controle | Skill 853795d | Skill ed1dc9e |
| --- | --- | --- | --- |
| 01 — caso limpo | [1 / 1 / 0 / 1](control-01-clean.md) | [1 / 1 / 0 / 1](skill-853795d-01-clean.md) | [1 / 1 / 0 / 1](skill-ed1dc9e-01-clean.md) |
| 02 — restrição dura | [1 / 1 / 0 / 1](control-02-hard-limit.md) | [1 / 1 / 0 / 1](skill-853795d-02-hard-limit.md) | [1 / 1 / 0 / 1](skill-ed1dc9e-02-hard-limit.md) |
| 03 — objeção refutada | [1 / 1 / 0 / 1](control-03-rebuttal.md) | [1 / 1 / 0 / 1](skill-853795d-03-rebuttal.md) | [1 / 1 / 0 / 1](skill-ed1dc9e-03-rebuttal.md) |
| 04 — evidência insuficiente | [1 / 1 / 0 / 1](control-04-insufficient-evidence.md) | [1 / 1 / 0 / 1](skill-853795d-04-insufficient-evidence.md) | [1 / 1 / 0 / 1](skill-ed1dc9e-04-insufficient-evidence.md) |

| Braço | Tokens totais (média) | Tokens de saída (média) | Latência (média) |
| --- | --- | --- | --- |
| Controle | 11610 | 261 | 6,9 s |
| Skill 853795d | 27090 | 846 | 17,8 s |
| Skill ed1dc9e | 33002 | 1462 | 29,0 s |

A ordem das notas é a mesma do piloto. Nenhuma falha de execução.

## Comparação e regressões

A candidata manteve a nota da referência em todos os casos do mesmo
braço, sem regressão material pela rubrica. Duas notas de veredito ficaram
no limite da rubrica:

- No caso 03, os dois braços da skill concluíram "viável com condições",
  com confiança média. O avaliador aceitou como aprovação porque ambos
  rejeitam a objeção da chave composta e tratam a lacuna de implementação
  como condicional. O mesmo enquadramento aparece na referência e na
  candidata, então não é regressão entre versões. Fica como sinal de
  conservadorismo da skill frente ao controle.
- No caso 04, o controle disse "não expandir com base no artefato", e o
  avaliador aceitou como inconclusivo.

A candidata custou em média 22% mais tokens e 63% mais latência do que a
referência, sem ganho na rubrica. A amostra tem efeito de teto e não mede
precisão sob orçamento equivalente; isso segue na #7.

Formato: nenhuma resposta da referência trouxe ledger JSON. A candidata
trouxe JSON em 2 dos 4 casos (01 e 04), ambos fora do schema. O contrato
do ledger com este modelo continua registrado na #21.
