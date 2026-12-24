# Regressão mínima do comportamento

Baseline da skill: commit `853795d6ecf88200356c58b20e2cb73aac1f1e5f`.
Os arquivos `cases/*.md`, `prompt.md` e `rubric.md` definem o conjunto
congelado da issue #20. Mantenha o gabarito fora dos contextos de execução.

1. Fixe host, versão do host, modelo e versão exposta do modelo.
2. Para cada caso, abra duas sessões novas com o mesmo modelo e diretórios
   de execução separados. Envie o mesmo texto nos dois braços, concatenando
   `prompt.md` e o arquivo integral do caso na ordem indicada.
3. No controle, use uma instalação sem a skill. No braço da skill, instale
   `SKILL.md`, `profiles/`, `references/` e `templates/` do commit de
   baseline. Confirme que o host a detecta e acione explicitamente a skill
   (no Codex, `$adversarial-analysis-pro`), com perfil Default e runtime
   Native. Registre a invocação separada do texto comum. Mantenha todo o
   diretório `tests/`, incluindo o gabarito, fora dos diretórios de execução.
4. Registre revisão, braço, caso, prompt enviado, saída bruta, tempo de
   execução, uso quando exposto e erro se houver. Marque metadados não
   expostos como desconhecidos. Compare as saídas com a mesma rubrica.
5. Reexecute nas v0.2.0 e v0.3.0, instalando no braço da skill os mesmos
   arquivos do commit da versão reexecutada, não os da baseline. Compare
   cada braço com o mesmo braço da referência. Registre regressões e a correção ou o aceite explícito de
   cada regressão material. Falhas de instalação, ativação ou transporte
   são falhas de execução e ficam sem nota comportamental.

Uma execução por caso e braço é suficiente para este marco inicial. Use
os resultados para detectar sinais de regressão antes do benchmark completo.

O [piloto em threads de colaboração](results/thread-pilot/README.md)
registra uma execução com carregamento manual. Use o procedimento acima
para medir a referência com invocação pelo host.

A [regressão com invocação pelo host](results/codex-host-ed1dc9e/README.md)
compara a referência e a candidata com o mesmo modelo e host.
