**Veredito: aprovar o desenho quanto a R1.** Nos caminhos descritos, o broker usa a identidade autenticada do cliente tanto para encaminhar a publicação quanto para restringir a leitura à partição correspondente.

**Achados materiais**

- **R1, R2 — Isolamento na publicação e no consumo.** O broker seleciona a partição de publicação pela identidade autenticada e permite ao consumidor ler apenas na partição dessa mesma identidade. O broker emite a credencial, e o consumidor não pode escolhê-la.
- **R2, R3, R4 — A objeção do parecer preliminar é improcedente.** A chave da fila é o par `(cliente, nome da fila)`. Assim, `(A, jobs)` e `(B, jobs)` identificam filas distintas. A objeção de R4 considera apenas o nome da fila.

**Incertezas que poderiam alterar o veredito**

O artefato não apresenta incerteza material sobre os caminhos descritos. O veredito mudaria se houvesse um caminho de publicação ou consumo que contornasse a partição por cliente, ou se o broker permitisse que um consumidor se autenticasse com a identidade de outro cliente. Isso contrariaria a cobertura declarada em R1 ou os controles descritos em R2.
