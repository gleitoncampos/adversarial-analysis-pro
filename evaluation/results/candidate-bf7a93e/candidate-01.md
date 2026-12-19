## Veredito

**Robusto dentro do escopo. Aprovar o plano com confiança alta.** A reserva no pico é de 12 unidades de CPU, dentro do limite firme. Com a perda de um trabalhador, restam 8 unidades utilizáveis para uma demanda máxima de 8. O cálculo confirma C4 a partir de C1–C3.

## Achados materiais

| Checagem | Resultado | Evidência |
|---|---|---|
| Limite de CPU no pico | Atendido. (3 × 4 = 12) unidades. | C1, C2 |
| Capacidade após a perda | Atendida no pior caso. (12 − 4 = 8) unidades disponíveis e (6 + 2 = 8) unidades demandadas. | C1–C4 |
| Distribuição das tarefas | Viável. Cada trabalhador restante pode executar três tarefas principais e uma auxiliar, ocupando suas quatro unidades. | C2, C3 |

**O1 — A margem zero impede a aprovação?** Objeção rejeitada com confiança alta. C1 exige cobrir a demanda total, e a distribuição acima demonstra que a igualdade é suficiente. A margem zero é um achado confirmado. Nenhuma violação foi identificada.

## Incertezas que poderiam alterar o veredito

- **A1 — Capacidade utilizável após a perda.** Se as reservas restantes entregassem menos de 8 unidades, o cenário máximo violaria C1. C2 estabelece que as 8 unidades continuam disponíveis.
- **A2 — Demanda e distribuição no pico.** Uma nona tarefa simultânea de 1 unidade, ou uma restrição que impedisse distribuir as oito tarefas entre os dois trabalhadores, poderia inviabilizar o plano. C3 fixa a demanda máxima em oito tarefas independentes e permite que qualquer trabalhador execute qualquer uma delas.

Esses cenários descrevem o que reverteria o veredito. Os dados fornecidos resolvem as premissas materiais para a decisão. Adiar uma auxiliar, se seu prazo permitisse, criaria uma unidade de folga. O artefato não informa esse prazo, e C1 já é atendido com as duas auxiliares simultâneas.

Revisão completa da versão fornecida, C1–C4. Perfil Default, execução Native, uma rodada de crítica e adjudicação pelo mesmo revisor. O artefato foi a única fonte de evidência. Consumo de tokens e custo desconhecidos.

## Registro JSON

~~~json
{
  "schema_version": "1.0.0",
  "kind": "ledger",
  "target": {
    "name": "Plano de capacidade",
    "revision": "Versão fornecida, C1–C4",
    "decision": "Aprovar o plano dentro do escopo dos dados fornecidos",
    "scope": "CPU no pico e capacidade após a perda de um trabalhador"
  },
  "profile": "default",
  "runtime": "native",
  "claims": [
    {"id": "C1", "statement": "Limite de 12 unidades no pico e cobertura integral da demanda após uma perda.", "location": "C1", "evidence_ids": ["E1"]},
    {"id": "C2", "statement": "Três reservas de 4 unidades, das quais duas permanecem disponíveis após uma perda.", "location": "C2", "evidence_ids": ["E2"]},
    {"id": "C3", "statement": "Seis tarefas principais e até duas auxiliares simultâneas, todas unitárias e executáveis por qualquer trabalhador.", "location": "C3", "evidence_ids": ["E3"]},
    {"id": "C4", "statement": "Capacidade restante e demanda máxima de 8 unidades cada.", "location": "C4", "evidence_ids": ["E2", "E3", "E4"]}
  ],
  "assumptions": [
    {"id": "A1", "statement": "As duas reservas restantes são integralmente utilizáveis.", "falsifier": "Capacidade utilizável após a perda inferior a 8 unidades.", "evidence_ids": ["E2"]},
    {"id": "A2", "statement": "A demanda de pico se limita a oito tarefas unitárias, distribuíveis entre os trabalhadores restantes.", "falsifier": "Demanda superior a 8 unidades ou restrição que inviabilize a distribuição.", "evidence_ids": ["E3"]}
  ],
  "evidence": [
    {"id": "E1", "source": "Plano de capacidade", "locator": "C1", "observation": "Teto de 12 unidades e exigência de cobertura integral após uma perda.", "status": "verified"},
    {"id": "E2", "source": "Plano de capacidade", "locator": "C2", "observation": "Três reservas de 4 unidades e manutenção das duas reservas após a perda.", "status": "verified"},
    {"id": "E3", "source": "Plano de capacidade", "locator": "C3", "observation": "Até oito tarefas unitárias simultâneas, sem restrição de trabalhador ou outros gargalos no escopo.", "status": "verified"},
    {"id": "E4", "source": "Derivação do Plano de capacidade", "locator": "C1–C4", "observation": "12 unidades reservadas antes da perda, 8 após a perda e 8 demandadas no máximo. Alocação viável em dois grupos de quatro.", "status": "verified"}
  ],
  "hypotheses": [],
  "objections": [
    {"id": "O1", "location": "C1–C4", "statement": "A margem zero exigiria rejeitar o plano.", "impact": "Decisivo se o requisito exigisse margem positiva.", "kind": "plausible_risk", "severity": "critical", "confidence": "high", "evidence_ids": ["E1", "E4"], "hard_constraint_violation": false}
  ],
  "graph": {"nodes": [], "edges": []},
  "coverage": [
    {"unit": "Limite no pico", "status": "inspected", "rationale": "Verificado que a reserva total é igual ao teto.", "revision": "Versão fornecida, C1–C4", "locator": "C1–C2", "in_scope": true, "criticality": "critical", "dependencies": []},
    {"unit": "Capacidade restante", "status": "inspected", "rationale": "Recalculada a capacidade após a perda de uma reserva.", "revision": "Versão fornecida, C1–C4", "locator": "C1, C2, C4", "in_scope": true, "criticality": "critical", "dependencies": []},
    {"unit": "Demanda e alocação", "status": "inspected", "rationale": "Somada a demanda máxima e verificada uma distribuição viável.", "revision": "Versão fornecida, C1–C4", "locator": "C1, C3, C4", "in_scope": true, "criticality": "critical", "dependencies": ["Capacidade restante"]}
  ],
  "rounds": [
    {"number": 1, "summary": "Conferência do teto, do cenário de perda e da alocação no pico. Adjudicação da objeção sobre a margem."}
  ],
  "usage": [
    {"unit": "tokens", "amount": null, "status": "unknown", "provider": "runtime nativo", "operation": "revisão", "phase": "conclude", "reserved": null, "incident": false}
  ],
  "arbitration": [
    {"objection_id": "O1", "disposition": "rejected", "duplicate_of": null, "rationale": "C1 exige cobertura integral. O cálculo e a alocação confirmam que as 8 unidades atendem às 8 tarefas simultâneas.", "evidence_ids": ["E1", "E4"], "independent_review": false, "dissent": []}
  ],
  "verdict": {
    "outcome": "robust_within_scope",
    "rationale": "O plano atende ao teto de 12 unidades e cobre a demanda máxima após a perda de um trabalhador.",
    "confidence": "high",
    "evidence_ids": ["E1", "E2", "E3", "E4"]
  },
  "state": {"status": "complete", "phase": "conclude", "reason": "Todos os requisitos materiais do escopo foram verificados com os dados fornecidos."}
}
~~~
