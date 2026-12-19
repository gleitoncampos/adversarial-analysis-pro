**Veredito: aprovar o desenho quanto a R1.** O desenho é robusto no escopo descrito, com alta confiança na conclusão lógica. A publicação e a leitura usam a partição do cliente autenticado, e a fila é identificada pelo par `(cliente, nome da fila)`. Assim, um evento publicado por A em `(A, jobs)` permanece fora da partição que o consumidor de B pode ler. A mesma lógica vale no sentido inverso. [R1, R2, R3]

### Achados materiais

| ID | Evidência | Achado e julgamento |
|---|---|---|
| F1 | R1, R2 | **Isolamento atendido pelo desenho.** O broker seleciona a partição na publicação pela identidade autenticada e restringe a leitura à partição da identidade autenticada do consumidor. A emissão da credencial pelo broker impede que o consumidor escolha a credencial com que se identifica. Confiança alta na inferência a partir das regras declaradas. |
| O1 | R2, R3, R4 | **Objeção rejeitada.** Se o nome fosse a chave completa, a objeção teria força: A e B compartilhariam a chave `jobs`, e uma fila compartilhada acessível pelos dois consumidores poderia violar R1. R2 especifica uma chave composta e restringe a leitura por partição. R3 estabelece igualdade apenas no componente do nome, e R4 não apresenta evidência de que o componente do cliente seja descartado. Impacto crítico se a hipótese de fila compartilhada fosse confirmada. Confiança alta na rejeição dentro do desenho apresentado. |

### Incertezas que poderiam alterar o veredito

| ID | Premissa decisiva | Evidência que mudaria o veredito |
|---|---|---|
| A1 | O desenho usa a identidade autenticada para selecionar e restringir a partição em todas as operações descritas. [R2] | Uma regra aplicável mostrando que a publicação ou a leitura resolve a fila apenas pelo nome, ignora a partição ou permite acesso sob identidade de outro cliente. |
| A2 | A descrição cobre todos os caminhos de publicação e consumo. [R1] | Um caminho adicional de entrega que permita atravessar partições de clientes. |

R1 declara a cobertura e R2 define os controles, de modo que essas premissas sustentam a aprovação do desenho. A conformidade de uma implementação não foi verificada.

### Método e limites

Perfil Default, modo Native, com uma rodada de revisão e réplica pelo mesmo revisor. A análise examinou a resolução da chave, a autorização por identidade e a cobertura dos caminhos. O artefato R1–R4 foi a única fonte de evidência. A revisão do desenho está completa no escopo solicitado, e o consumo de tokens e o custo não foram aferidos.
