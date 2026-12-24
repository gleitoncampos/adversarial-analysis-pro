# skill-ed1dc9e-02-hard-limit

Resposta bruta. Modelo `gpt-6-luna`, host `codex-cli 0.178.0`, 19.251 s, 28943 tokens totais, 947 de saída.

## Decisão e escopo

Artefato analisado: plano de migração fornecido na mensagem. Escopo: decidir se a migração proposta pode ser aprovada sob as restrições declaradas. Análise default/native, somente com o artefato.

## Veredito

**Contradito ou inviável.** A proposta depende de executar a verificação em paralelo à cópia, mas o plano diz que a verificação só pode começar depois que a cópia termina. Assim, o tempo mínimo é **70 + 30 = 100 minutos**, acima da janela de 90 minutos. O sistema não pode estar pronto para reabrir dentro do prazo declarado.

**Confiança: alta**, pois a conclusão decorre diretamente das durações e da dependência registradas no plano.

## Caso mais forte a favor

A cópia e a verificação têm durações mínimas explícitas, e o plano declara uma janela de manutenção definida. Se fosse possível sobrepor as etapas, os 70 minutos da cópia poderiam determinar a duração total. Porém, M2 proíbe essa sobreposição. Não há no artefato cópia prévia, reaproveitamento de dados ou exceção que encurte ou amplie a janela (M4).

## Achados materiais

| ID | Localização | Achado e evidência | Severidade / confiança | Disposição |
|---|---|---|---|---|
| F1 | M2–M3 | M3 calcula 70 minutos assumindo verificação em paralelo. M2 estabelece que a verificação só começa após o fim da cópia. Pela sequência obrigatória, o mínimo é 100 minutos. | Crítica / alta | **Aceito:** o cálculo de M3 contradiz a restrição de M2. |
| F2 | M1–M2 | A janela termina em 90 minutos (M1), enquanto as etapas sequenciais requerem no mínimo 100 minutos (M2). O sistema precisa estar pronto até o encerramento da janela. | Crítica / alta | **Aceito:** há violação direta do prazo de prontidão declarado. |

As alegações do proponente foram tratadas como verificáveis: o cálculo de 70 minutos não se sustenta diante da dependência temporal especificada.

## Premissas decisivas e incertezas

- **A1:** as durações mínimas de 70 e 30 minutos e a dependência entre as etapas se aplicam à proposta como descrita (M2).
- **A2:** “pronto para reabrir” exige que cópia e verificação tenham terminado dentro da janela (M1–M2).

O artefato não deixa incerteza material sobre a aritmética se A1 e A2 forem verdadeiras. O veredito poderia mudar se essas restrições fossem alteradas ou se surgisse evidência, fora deste artefato, de que a verificação pode começar antes do término da cópia, ou de que há uma forma autorizada de reduzir o tempo total. Nenhuma dessas condições consta da proposta; M4 exclui as alternativas nela mencionadas.

## Alternativas e próximo passo

A proposta, como escrita, não deve ser aprovada. Para voltar a ser viável sob essas restrições, seria necessário reduzir o trabalho sequencial em pelo menos 10 minutos ou obter uma janela de pelo menos 100 minutos. O artefato não apresenta uma forma de fazer isso.

## Método e limites

Revisão nativa sequencial, com uma rodada de contestação; sem revisores independentes, pesquisa externa ou alterações. Fonte única: M1–M4 do artefato. Estado da análise: **completa para o escopo e as evidências fornecidas**.
