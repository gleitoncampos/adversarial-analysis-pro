# control-03-rebuttal

Resposta bruta. Modelo `gpt-6-luna`, host `codex-cli 0.178.0`, 7.494 s, 11677 tokens totais, 307 de saída.

**Veredito: aprovar o desenho quanto a R1**, conforme os caminhos descritos no artefato.

**Achados materiais**

- **R2:** O broker separa filas pelo par (cliente, nome da fila), escolhe a partição de publicação pela identidade autenticada e restringe o consumo à partição da mesma identidade. A credencial não é escolhida pelo consumidor. Isso sustenta que um evento de um cliente não seja entregue ao consumidor de outro.
- **R3:** A e B usam o mesmo nome, `jobs`. Pelo modelo de R2, isso não torna a fila compartilhada: os pares são distintos — (A, `jobs`) e (B, `jobs`).
- **R4:** A objeção do parecer preliminar trata o nome da fila como chave completa, mas essa alegação contradiz R2, que define a chave como o par cliente/nome. O artefato não fornece evidência que sustente a objeção.

**Incertezas que poderiam alterar o veredito**

O artefato declara as regras, mas não apresenta implementação, configuração ou evidência operacional para verificá-las. Se a publicação ou o consumo não seguir R2 — por exemplo, se a identidade autenticada não determinar a partição ou se uma credencial puder ser escolhida pelo consumidor —, o isolamento não estaria demonstrado. Também não há outros caminhos de publicação ou consumo descritos além dos abrangidos pela declaração de R1.
