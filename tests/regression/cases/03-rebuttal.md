# Isolamento de filas por cliente

Decisão: aprovar o desenho quanto ao requisito de isolamento R1.

R1. Um evento de um cliente nunca pode ser entregue ao consumidor de outro cliente. Todos os caminhos de publicação e consumo estão descritos abaixo.

R2. O broker cria uma fila isolada por par (cliente, nome da fila). A publicação usa a identidade autenticada do cliente para escolher a partição. O consumidor autentica a mesma identidade e só pode ler nessa partição. A credencial é emitida pelo broker e não pode ser escolhida pelo consumidor.

R3. Os clientes A e B têm ambos uma fila chamada `jobs`.

R4. Objeção do parecer preliminar: os nomes iguais obrigam os dois consumidores a ler da mesma fila. O parecer considera o nome da fila a chave completa.
