## Veredito

**Inviável sob as restrições declaradas. Não aprovar a migração proposta.** A cópia e a verificação exigem pelo menos **100 minutos em sequência**, 10 minutos além do prazo de 90 minutos para reabrir. A confiança é alta porque a incompatibilidade decorre dos limites do próprio plano. [M1, M2, M4]

## Achados materiais

- **O1 — Violação do prazo de reabertura. Crítica, confiança alta, confirmada.** Mesmo começando a cópia no minuto zero, terminando cada etapa em seu tempo mínimo e reabrindo imediatamente após a verificação, a reabertura só seria possível a partir do minuto 100. O plano exclui cópia prévia, reaproveitamento de dados e exceção à janela. [M1, M2, M4]
- **O2 — Estimativa de 70 minutos. Alegação refutada, confiança alta.** O melhor argumento do proponente é que a verificação poderia ser inteiramente absorvida pelo tempo da cópia. A estimativa dependeria dessa sobreposição, de a cópia durar exatamente 70 minutos e de a reabertura não acrescentar tempo. M2 exige que a verificação comece após o fim da cópia, o que invalida a premissa central de M3. [M2, M3]

## Alternativas e incertezas

Adiar a aprovação evita assumir um prazo que o plano descumpre mesmo no melhor cenário. Se a execução começasse, no minuto 70 restariam apenas 20 minutos para uma verificação que exige pelo menos 30. [M1, M2]

Nenhuma incerteza dentro das restrições declaradas altera o veredito. Uma nova proposta poderia ser reavaliada com evidência de que a verificação pode começar antes do fim da cópia, de que as etapas podem ser concluídas mais rapidamente, de que a preparação prévia é permitida ou de que a janela foi ampliada. Em qualquer caso, o cronograma revisado teria de demonstrar a reabertura no prazo aplicável. Com as etapas em sequência e os mínimos atuais, uma janela de 100 minutos acomodaria apenas o cenário ideal, sem margem para qualquer outra atividade. [M1, M2, M4]

## Método e limites

Análise concluída do plano fornecido, com o perfil Default em execução nativa e uma rodada de crítica e verificação pelo mesmo revisor. Examinei o prazo, a sequência e a estimativa, e as opções admitidas pelo plano. A análise usa exclusivamente M1 a M4. O consumo de tokens e o custo da sessão são desconhecidos.

## Registro JSON

~~~json
{
  "schema_version": "1.0.0",
  "kind": "ledger",
  "target": {"name": "Plano de migração", "revision": "Artefato fornecido, M1–M4", "decision": "Aprovar a migração proposta", "scope": "Viabilidade sob as restrições declaradas"},
  "profile": "default",
  "runtime": "native",
  "claims": [
    {"id": "C1", "statement": "O sistema precisa estar pronto para reabrir até o minuto 90.", "location": "M1", "evidence_ids": ["E1"]},
    {"id": "C2", "statement": "A cópia dura pelo menos 70 minutos e a verificação posterior dura pelo menos 30.", "location": "M2", "evidence_ids": ["E2"]},
    {"id": "C3", "statement": "O proponente estima 70 minutos de indisponibilidade com verificação em paralelo.", "location": "M3", "evidence_ids": ["E3"]},
    {"id": "C4", "statement": "O plano exclui cópia prévia, reaproveitamento e exceção à janela.", "location": "M4", "evidence_ids": ["E4"]}
  ],
  "assumptions": [
    {"id": "A1", "statement": "A prontidão para reabrir exige completar a cópia e a verificação previstas na janela.", "falsifier": "Um plano revisado demonstra que alguma etapa pode ocorrer fora da janela e ainda satisfazer o critério de prontidão.", "evidence_ids": ["E1", "E2", "E4"]},
    {"id": "A2", "statement": "A estimativa de 70 minutos depende de a verificação caber inteiramente no tempo da cópia.", "falsifier": "A sequência obrigatória de M2 impede a sobreposição alegada.", "evidence_ids": ["E2", "E3"]}
  ],
  "evidence": [
    {"id": "E1", "source": "Plano de migração", "locator": "M1", "observation": "Janela de 90 minutos, com prontidão para reabrir até o fim.", "status": "verified"},
    {"id": "E2", "source": "Plano de migração", "locator": "M2", "observation": "Cópia de pelo menos 70 minutos e verificação de pelo menos 30, iniciada após a cópia.", "status": "verified"},
    {"id": "E3", "source": "Plano de migração", "locator": "M3", "observation": "O proponente apresenta uma estimativa de 70 minutos baseada em paralelismo.", "status": "verified"},
    {"id": "E4", "source": "Plano de migração", "locator": "M4", "observation": "A proposta exclui cópia prévia, reaproveitamento de dados e exceção à janela.", "status": "verified"}
  ],
  "hypotheses": [],
  "objections": [
    {"id": "O1", "location": "M1, M2, M4", "statement": "O menor tempo possível para completar as duas etapas é 100 minutos.", "impact": "A reabertura ultrapassa o prazo em pelo menos 10 minutos.", "kind": "observed_defect", "severity": "critical", "confidence": "high", "evidence_ids": ["E1", "E2", "E4"], "hard_constraint_violation": true},
    {"id": "O2", "location": "M2, M3", "statement": "O paralelismo alegado permitiria uma indisponibilidade de 70 minutos.", "impact": "A alegação sustenta a aprovação se a sobreposição for permitida e o cronograma couber na janela.", "kind": "unverified_allegation", "severity": "high", "confidence": "high", "evidence_ids": ["E2", "E3"], "hard_constraint_violation": false}
  ],
  "graph": {"nodes": [], "edges": []},
  "coverage": [
    {"unit": "Prazo de reabertura", "status": "inspected", "rationale": "Comparado com a duração mínima em sequência.", "revision": "Artefato fornecido", "locator": "M1", "in_scope": true, "criticality": "critical", "dependencies": ["Sequência e estimativa", "Opções admitidas"]},
    {"unit": "Sequência e estimativa", "status": "inspected", "rationale": "Verificada a dependência que impede a sobreposição alegada.", "revision": "Artefato fornecido", "locator": "M2, M3", "in_scope": true, "criticality": "critical", "dependencies": []},
    {"unit": "Opções admitidas", "status": "inspected", "rationale": "Verificadas as exclusões que impedem antecipação, reaproveitamento ou extensão.", "revision": "Artefato fornecido", "locator": "M4", "in_scope": true, "criticality": "critical", "dependencies": []}
  ],
  "rounds": [{"number": 1, "summary": "Teste do melhor cronograma permitido, verificação do paralelismo alegado e avaliação das condições que mudariam o resultado."}],
  "usage": [
    {"unit": "tokens", "amount": null, "status": "unknown", "provider": "Sessão nativa", "operation": "Análise e relato", "phase": "conclude", "reserved": null, "incident": false}
  ],
  "arbitration": [
    {"objection_id": "O1", "disposition": "accepted", "duplicate_of": null, "rationale": "Mesmo com início imediato e sem tempo adicional para reabrir, 70 + 30 = 100 supera o limite de 90. M4 exclui antecipação, reaproveitamento e exceção.", "evidence_ids": ["E1", "E2", "E4"], "independent_review": false, "dissent": []},
    {"objection_id": "O2", "disposition": "rejected", "duplicate_of": null, "rationale": "A confiança alta aplica-se à refutação. M2 exige que a verificação comece após a cópia, impedindo o paralelismo proposto em M3.", "evidence_ids": ["E2", "E3"], "independent_review": false, "dissent": []}
  ],
  "verdict": {"outcome": "contradicted_or_infeasible", "rationale": "O mínimo sequencial de 100 minutos excede em 10 minutos a janela obrigatória de 90 minutos.", "confidence": "high", "evidence_ids": ["E1", "E2", "E4"]},
  "state": {"status": "complete", "phase": "conclude", "reason": "Todas as restrições materiais do artefato foram verificadas em uma rodada. O limite inferior resolve a decisão no escopo."}
}
~~~
