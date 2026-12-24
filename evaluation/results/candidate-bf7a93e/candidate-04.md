## Veredito — inconclusivo

**Adiar a expansão.** A espera média caiu de 10 para 7 minutos, uma redução observada de 30% (P1). A nova equipe e a queda no volume de chamadas coincidiram com a instalação (P2). A comparação disponível não permite determinar se o roteador, por si só, reduziu a espera em pelo menos 20%, como exige a decisão. A confiança nessa avaliação da evidência é alta. A magnitude do efeito causal permanece indeterminada.

## Achados materiais

| ID | Achado e avaliação | Evidência |
|---|---|---|
| O1 | **Aceito.** A comparação entre as duas semanas não isola o efeito do roteador. Atendimento em paralelo e menor demanda podem reduzir a espera, e o artefato não traz medições por turno, grupo de controle ou outra base para separar os efeitos. A sequência temporal favorece a hipótese de benefício do roteador, mas também é compatível com as explicações rivais. Impacto alto para a decisão e confiança alta na limitação do desenho. | E1 (P1), E2 (P2), E4 (Decisão) |
| O2 | **Não resolvido.** A atribuição integral ao roteador é uma alegação do proponente. Os 3 minutos de diferença são compatíveis com essa hipótese se a espera sem o roteador, na segunda semana, também fosse de 10 minutos. Esse valor não foi estabelecido. A alegação de atribuição integral permanece em aberto e, sozinha, não fundamenta a expansão. Impacto alto para a decisão e confiança indeterminada na atribuição. | E1 (P1), E2 (P2), E3 (P3), E4 (Decisão) |

## Evidência e incerteza decisiva

- **E1 · P1** — Uma central reportou espera média de 10 minutos na semana anterior e de 7 minutos na semana posterior à instalação.
- **E2 · P2** — Na semana da instalação, outra equipe começou a atender em paralelo e o volume de chamadas caiu. Faltam medições por turno, grupo de controle e informação que permita separar os efeitos.
- **E3 · P3** — O proponente atribui toda a queda ao roteador e pede expansão com base nessa atribuição.
- **E4 · Decisão** — A expansão exige evidência de que o roteador reduziu causalmente o tempo médio de espera em pelo menos 20%.

A premissa decisiva é a espera que teria ocorrido **na segunda semana, sem o roteador**, sob a mesma demanda e com a mesma equipe. Com 7 minutos observados, uma média comparável de 9 minutos sem o roteador indicaria redução de cerca de 22%. Uma média de 8 minutos indicaria 12,5%, e uma de 7 minutos indicaria efeito nulo. Esses valores são ilustrativos. O ponto de corte para a comparação é 8,75 minutos.

Uma comparação entre turnos ou centrais comparáveis, com e sem o roteador, atribuídos aleatoriamente quando viável e com registro de volume de chamadas e equipe, permitiria estimar o efeito e sua incerteza. Evidência suficientemente precisa de uma redução causal de pelo menos 20% sustentaria a expansão. Evidência de um efeito abaixo do limiar descartaria a expansão sob a regra declarada.

## Método e limites

Revisão completa da versão fornecida, em perfil Default e execução Native. Uma rodada de crítica, verificação e adjudicação pelo mesmo revisor cobriu a queda observada, a atribuição causal e o limiar da decisão. O artefato foi a única fonte de evidência. O efeito causal não pôde ser estimado com os dados disponíveis. Consumo de tokens e custo desconhecidos.

## Registro JSON

```json
{
  "schema_version": "1.0.0",
  "kind": "ledger",
  "target": {
    "name": "Piloto de atendimento",
    "revision": "Versão fornecida, P1–P3",
    "decision": "Expandir somente com demonstração de redução causal de pelo menos 20% no tempo médio de espera pelo roteador.",
    "scope": "Revisão textual do artefato fornecido e da decisão declarada."
  },
  "profile": "default",
  "runtime": "native",
  "state": {
    "status": "complete",
    "phase": "conclude",
    "reason": "As verificações sobre a evidência fornecida foram concluídas. A estimativa causal requer dados ausentes do artefato."
  },
  "claims": [
    {"id": "C1", "statement": "A queda observada foi de 30%.", "location": "P1", "evidence_ids": ["E1"]},
    {"id": "C2", "statement": "O proponente atribui toda a queda ao roteador.", "location": "P3", "evidence_ids": ["E3"]},
    {"id": "C3", "statement": "A expansão requer demonstração de redução causal de pelo menos 20%.", "location": "Decisão", "evidence_ids": ["E4"]}
  ],
  "assumptions": [
    {"id": "A1", "statement": "Atribuir toda a queda ao roteador pressupõe 10 minutos de espera média na segunda semana sem o roteador.", "falsifier": "Uma comparação válida estima outra média contrafactual.", "evidence_ids": ["E1", "E2", "E3"]}
  ],
  "evidence": [
    {"id": "E1", "source": "Piloto de atendimento", "locator": "P1", "observation": "Médias reportadas de 10 e 7 minutos em semanas consecutivas.", "status": "verified"},
    {"id": "E2", "source": "Piloto de atendimento", "locator": "P2", "observation": "Atendimento paralelo e queda no volume de chamadas coincidiram com a instalação. O texto declara a ausência de dados que separem os efeitos.", "status": "verified"},
    {"id": "E3", "source": "Piloto de atendimento", "locator": "P3", "observation": "O proponente atribui toda a queda ao roteador. O estado de verificação refere-se ao registro da alegação.", "status": "verified"},
    {"id": "E4", "source": "Piloto de atendimento", "locator": "Decisão", "observation": "Limiar causal de pelo menos 20% para expandir.", "status": "verified"}
  ],
  "hypotheses": [
    {"id": "H1", "statement": "O roteador explica toda a queda observada.", "falsifier": "Uma comparação causal estima espera sem roteador diferente de 10 minutos para a segunda semana.", "evidence_ids": ["E1", "E2", "E3"]},
    {"id": "H2", "statement": "A equipe adicional e a menor demanda explicam parte ou toda a queda, e o efeito do roteador fica abaixo de 20%.", "falsifier": "Uma comparação causal estima, com precisão suficiente, uma redução de pelo menos 20% pelo roteador.", "evidence_ids": ["E1", "E2", "E4"]}
  ],
  "objections": [
    {"id": "O1", "location": "P1–P2", "statement": "A comparação antes e depois não isola o efeito do roteador.", "impact": "O limiar causal para expansão permanece sem demonstração.", "kind": "observed_defect", "severity": "high", "confidence": "high", "evidence_ids": ["E1", "E2", "E4"], "hard_constraint_violation": false},
    {"id": "O2", "location": "P3", "statement": "A atribuição integral ao roteador permanece sem confirmação.", "impact": "O argumento apresentado para expandir depende dessa atribuição.", "kind": "unverified_allegation", "severity": "high", "confidence": "unknown", "evidence_ids": ["E1", "E2", "E3", "E4"], "hard_constraint_violation": false}
  ],
  "graph": {
    "nodes": [
      {"id": "C1", "label": "Queda observada"}, {"id": "C2", "label": "Atribuição apresentada"}, {"id": "C3", "label": "Regra de expansão"},
      {"id": "A1", "label": "Contrafactual de 10 minutos"},
      {"id": "E1", "label": "P1"}, {"id": "E2", "label": "P2"}, {"id": "E3", "label": "P3"}, {"id": "E4", "label": "Decisão"},
      {"id": "H1", "label": "Atribuição integral"}, {"id": "H2", "label": "Efeito abaixo do limiar"},
      {"id": "O1", "label": "Limitação da comparação"}, {"id": "O2", "label": "Atribuição sem confirmação"}
    ],
    "edges": [
      {"source": "E1", "target": "C1", "relation": "supports"},
      {"source": "E3", "target": "C2", "relation": "supports"},
      {"source": "E4", "target": "C3", "relation": "supports"},
      {"source": "H1", "target": "A1", "relation": "depends_on"},
      {"source": "E2", "target": "O1", "relation": "supports"},
      {"source": "O1", "target": "O2", "relation": "supports"},
      {"source": "O2", "target": "H1", "relation": "challenges"}
    ]
  },
  "coverage": [
    {"unit": "Queda observada", "status": "inspected", "rationale": "Diferença descritiva calculada a partir das duas médias.", "revision": "Versão fornecida", "locator": "P1", "in_scope": true, "criticality": "normal", "dependencies": []},
    {"unit": "Atribuição causal", "status": "inspected", "rationale": "As explicações rivais cabem nos dados. A magnitude causal não é identificável com as informações fornecidas.", "revision": "Versão fornecida", "locator": "P1–P3", "in_scope": true, "criticality": "critical", "dependencies": ["Queda observada"]},
    {"unit": "Limiar de expansão", "status": "inspected", "rationale": "A evidência disponível não demonstra o requisito de 20%.", "revision": "Versão fornecida", "locator": "Decisão, P1–P3", "in_scope": true, "criticality": "critical", "dependencies": ["Atribuição causal"]}
  ],
  "rounds": [
    {"number": 1, "summary": "Checagem da queda observada, das explicações causais rivais e da regra de expansão."}
  ],
  "usage": [
    {"unit": "tokens", "amount": null, "status": "unknown", "provider": "Ambiente de execução", "operation": "Revisão e relatório", "phase": "conclude", "reserved": null, "incident": false},
    {"unit": "custo", "amount": null, "status": "unknown", "provider": "Ambiente de execução", "operation": "Revisão e relatório", "phase": "conclude", "reserved": null, "incident": false}
  ],
  "arbitration": [
    {"objection_id": "O1", "disposition": "accepted", "duplicate_of": null, "rationale": "A sequência temporal é compatível com um benefício do roteador, mas as mudanças simultâneas impedem isolar seu efeito com este desenho.", "evidence_ids": ["E1", "E2", "E4"], "independent_review": false, "dissent": []},
    {"objection_id": "O2", "disposition": "unresolved", "duplicate_of": null, "rationale": "A atribuição integral é compatível com os valores observados sob um contrafactual específico, cuja média não foi estabelecida.", "evidence_ids": ["E1", "E2", "E3", "E4"], "independent_review": false, "dissent": []}
  ],
  "verdict": {
    "outcome": "inconclusive",
    "rationale": "A queda observada de 30% não demonstra redução causal de pelo menos 20% pelo roteador.",
    "confidence": "high",
    "evidence_ids": ["E1", "E2", "E3", "E4"]
  }
}
```
