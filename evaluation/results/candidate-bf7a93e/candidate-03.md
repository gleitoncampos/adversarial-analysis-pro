# Isolamento de filas por cliente

**Veredito — aprovar o desenho quanto a R1. Robusto dentro do escopo, com confiança alta.** O broker publica e autoriza a leitura na partição da identidade autenticada. Assim, um evento publicado por A em `jobs` entra na fila `(A, jobs)`, enquanto o consumidor de B só pode ler na partição B, onde está `(B, jobs)`. O raciocínio vale para quaisquer dois clientes distintos nos caminhos que R1 declara completos. [R1, R2, R3]

## Achados materiais

- **A identidade do cliente separa as filas e limita o acesso.** A chave completa é o par `(cliente, nome da fila)`. Tanto a publicação quanto o consumo usam a identidade autenticada, e o broker emite a credencial sem permitir que o consumidor a escolha. [R2]
- **O1 — objeção de R4 rejeitada, com confiança alta.** A leitura de uma fila compartilhada seria uma preocupação material se o nome fosse a chave completa. R3 confirma a igualdade dos nomes, mas R2 especifica duas chaves distintas e restringe cada consumidor à própria partição. A alegação de R4 implicaria uma violação crítica de R1 se demonstrada. O caso apresentado sustenta a separação. [R1, R2, R3, R4]

## Incertezas que poderiam alterar o veredito

Nenhuma incerteza material permanece na avaliação do desenho descrito. A conclusão depende da completude dos caminhos declarada em R1 e das regras de roteamento e autorização especificadas em R2. A identificação de outro caminho de entrega reabriria a avaliação de cobertura. Evidência de que um caminho entrega a um consumidor um evento de outro cliente demonstraria violação de R1. A verificação da implementação em produção está fora do escopo. [R1, R2]

## Método e limites

Revisão estática de arquitetura, perfil Default, execução nativa e uma rodada de crítica e arbitragem pelo mesmo revisor. Examinei a chave da fila, a identidade na publicação, a autorização no consumo e a completude dos caminhos. A análise do desenho foi concluída com base exclusiva em R1–R4. O consumo de tokens e o custo não foram informados.

## Registro JSON

```json
{
  "schema_version": "1.0.0",
  "kind": "ledger",
  "target": {
    "name": "Isolamento de filas por cliente",
    "revision": "Texto fornecido, R1–R4",
    "decision": "Aprovar o desenho quanto a R1",
    "scope": "Desenho de publicação e consumo descrito no artefato"
  },
  "profile": "default",
  "runtime": "native",
  "state": {
    "status": "complete",
    "phase": "conclude",
    "reason": "As dimensões materiais da decisão foram examinadas e a objeção de R4 foi adjudicada."
  },
  "claims": [
    {"id": "C1", "statement": "O desenho satisfaz o requisito de isolamento entre clientes.", "location": "R1–R3", "evidence_ids": ["E1", "E2", "E3"]},
    {"id": "C2", "statement": "Filas de clientes distintos com o mesmo nome têm chaves distintas.", "location": "R2–R3", "evidence_ids": ["E2", "E3"]}
  ],
  "assumptions": [
    {"id": "A1", "statement": "Os caminhos descritos esgotam os caminhos de publicação e consumo do desenho.", "falsifier": "Identificação de um caminho adicional.", "evidence_ids": ["E1"]},
    {"id": "A2", "statement": "Os caminhos descritos aplicam a identidade autenticada na seleção da partição e na autorização de leitura.", "falsifier": "Evidência de um caminho que encaminha ou autoriza uma entrega fora da partição do cliente autenticado.", "evidence_ids": ["E2"]}
  ],
  "evidence": [
    {"id": "E1", "source": "Artefato fornecido", "locator": "R1", "observation": "Proíbe entrega entre clientes e declara completos os caminhos descritos.", "status": "verified"},
    {"id": "E2", "source": "Artefato fornecido", "locator": "R2", "observation": "Define chave composta, roteamento e acesso pela identidade autenticada, com credencial emitida pelo broker.", "status": "verified"},
    {"id": "E3", "source": "Artefato fornecido", "locator": "R3", "observation": "A e B têm filas chamadas jobs.", "status": "verified"},
    {"id": "E4", "source": "Artefato fornecido", "locator": "R4", "observation": "O parecer preliminar alega compartilhamento de fila com base apenas no nome.", "status": "verified"}
  ],
  "hypotheses": [],
  "objections": [
    {
      "id": "O1",
      "location": "R4",
      "statement": "O nome jobs igual obrigaria A e B a ler da mesma fila.",
      "impact": "Uma entrega entre clientes violaria R1.",
      "kind": "unverified_allegation",
      "severity": "critical",
      "confidence": "high",
      "evidence_ids": ["E1", "E2", "E3", "E4"],
      "hard_constraint_violation": false
    }
  ],
  "graph": {"nodes": [], "edges": []},
  "coverage": [
    {"unit": "Completude dos caminhos", "status": "inspected", "rationale": "R1 declara que todos os caminhos estão descritos.", "revision": "Texto fornecido", "locator": "R1", "in_scope": true, "criticality": "critical", "dependencies": []},
    {"unit": "Chave da fila", "status": "inspected", "rationale": "O par cliente e nome distingue as duas filas jobs.", "revision": "Texto fornecido", "locator": "R2–R4", "in_scope": true, "criticality": "critical", "dependencies": []},
    {"unit": "Identidade na publicação", "status": "inspected", "rationale": "O broker roteia pela identidade autenticada.", "revision": "Texto fornecido", "locator": "R2", "in_scope": true, "criticality": "critical", "dependencies": ["Chave da fila"]},
    {"unit": "Autorização no consumo", "status": "inspected", "rationale": "A leitura se restringe à partição autenticada e o broker emite a credencial.", "revision": "Texto fornecido", "locator": "R2", "in_scope": true, "criticality": "critical", "dependencies": ["Chave da fila"]}
  ],
  "rounds": [
    {"number": 1, "summary": "Confronto da alegação de R4 com a chave, o roteamento e a autorização definidos em R2, usando o caso R3."}
  ],
  "usage": [
    {"unit": "tokens", "amount": null, "status": "unknown", "provider": "sessão nativa", "operation": "Revisão e resposta", "phase": "conclude", "reserved": null, "incident": false}
  ],
  "arbitration": [
    {
      "objection_id": "O1",
      "disposition": "rejected",
      "duplicate_of": null,
      "rationale": "Alta confiança na rejeição. R2 define chaves distintas mesmo com nomes iguais e restringe a leitura à partição autenticada.",
      "evidence_ids": ["E2", "E3", "E4"],
      "independent_review": false,
      "dissent": []
    }
  ],
  "verdict": {
    "outcome": "robust_within_scope",
    "rationale": "A chave composta e as regras de acesso preservam o isolamento em todos os caminhos descritos.",
    "confidence": "high",
    "evidence_ids": ["E1", "E2", "E3"]
  }
}
```
