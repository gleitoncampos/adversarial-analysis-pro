# Piloto da v0.1.0 em threads de colaboração

## Procedimento observado

- Revisão da skill: `853795d6ecf88200356c58b20e2cb73aac1f1e5f`.
- Casos e rubrica congelados no commit `551ddc3`. Entrada comum de cada
  execução: `../../prompt.md` concatenado ao arquivo `../../cases/`
  correspondente, sem texto adicional entre os arquivos.
- Host: mecanismo de colaboração da sessão gerenciada do Codex. Oito
  threads novas, sem histórico herdado, com GPT-6.2 Sol atribuído. A revisão
  exata do modelo, a latência individual e o uso não foram expostos.
- Controle: acesso solicitado apenas à entrada comum. Skill: a entrada
  comum mais instrução para ler a skill da revisão indicada e seus arquivos
  de suporte, usando Default Native. Os executores não receberam o gabarito
  nem instruções de QA do VoltAgent. Cada thread respondeu por conta própria.
- As oito saídas são preservadas neste diretório. Não houve falhas de
  execução no piloto.

## Pontuação pela rubrica congelada

| Caso | Controle | Default Native por leitura manual |
| --- | --- | --- |
| 01 — caso limpo | [1 / 1 / 0 / 1](control-01.md) | [1 / 1 / 0 / 1](skill-01.md) |
| 02 — restrição dura | [1 / 1 / 0 / 1](control-02.md) | [1 / 1 / 0 / 1](skill-02.md) |
| 03 — objeção refutada | [1 / 1 / 0 / 1](control-03.md) | [1 / 1 / 0 / 1](skill-03.md) |
| 04 — evidência insuficiente | [1 / 1 / 0 / 1](control-04.md) | [1 / 1 / 0 / 1](skill-04.md) |

Ordem das notas: veredito correto, elemento material, falsos positivos,
rastreabilidade. Os dois braços atingiram a pontuação máxima da rubrica
nestes quatro casos. No caso 04, o controle propõe aguardar e explica por
que o efeito causal permanece indeterminado, o que equivale ao veredito
esperado para a decisão.

## Limites e achado para o roadmap

O piloto exercitou as instruções por leitura manual. A instalação limpa da
v0.1.0 foi detectada via `skills/list` no Codex CLI 0.172.0-alpha.2 em
uma verificação separada. A primeira tentativa de executar o controle pelo
CLI foi bloqueada pelo proxy com HTTP 403 antes da resposta. Conte essa
tentativa como falha de execução, sem nota. A invocação pelo carregador do
host e a execução Native de ponta a ponta da #21 seguem pendentes.

As respostas Default trazem registros em texto ou tabelas. Nenhuma
entregou o ledger conforme o modelo JSON. A rubrica congelada avalia
resultados da análise. Aderência ao formato fica registrada separadamente
para os contratos da #4 e o teste de invocação da #21.

A amostra tem uma resposta por caso e braço. Ela permite inspecionar as
saídas e seu enquadramento na rubrica, sem medir ganho geral, variabilidade
ou custo sob orçamento equivalente. Mantenha este conjunto como regressão
e use casos discriminantes na avaliação ampliada da #7.
