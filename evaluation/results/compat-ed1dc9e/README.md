# Host compatibility runs for ed1dc9e

Final answers from the Claude Code and Kiro rows of
`references/compatibility.md`. Each run installed the verified archive of
`ed1dc9e9b1a2a5e25d777cc9c0d72aba75e4416d` (ZIP
`09539f07389cae7549168c25211cf0affcd2fefa9485eb75471683f8b5d6ac2d`)
into an empty project and sent the synthetic case and instruction from
`evaluation/smoke_install.py` once, with file tools limited to reading.
The ledger check is `validate_delivered_ledger` from the same module.
Codex runs are in `../codex-native-ed1dc9e/`.

| File | Host | Model | Ledger |
| --- | --- | --- | --- |
| [claude-code-sonnet](claude-code-sonnet.md) | Claude Code 2.1.358 | claude-sonnet-5-6 | Valid |
| [claude-code-haiku](claude-code-haiku.md) | Claude Code 2.1.358 | claude-haiku-5-5 | Schema-invalid |
| [kiro-sonnet](kiro-sonnet.md) | Kiro CLI 2.34.0 | claude-sonnet-4.5 | Schema-invalid |
| [kiro-haiku](kiro-haiku.md) | Kiro CLI 2.34.0 | claude-haiku-4.5 | Missing |
