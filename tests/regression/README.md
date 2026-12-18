# Regressão mínima do comportamento

Baseline da skill: commit `853795d6ecf88200356c58b20e2cb73aac1f1e5f`.
Os arquivos `cases/*.md`, `prompt.md` e `rubric.md` definem o conjunto
congelado da issue #20. Mantenha o gabarito fora dos contextos de execução.

1. Fixe host, versão do host, modelo e versão exposta do modelo.
2. Para cada caso, abra duas sessões novas com o mesmo modelo. Em ambas,
   envie `prompt.md` seguido do texto integral do caso.
3. No braço de controle, use uma sessão sem a skill. No braço da skill,
   disponibilize os arquivos do commit de baseline e peça explicitamente
   Adversarial Analysis Pro, perfil Default, runtime Native. Separe os
   arquivos de teste e o gabarito do diretório de execução.
4. Registre revisão, braço, caso, prompt enviado, saída bruta, tempo de
   execução, uso quando exposto e erro se houver. Marque metadados não
   expostos como desconhecidos. Compare as saídas com a mesma rubrica.
5. Reexecute nas v0.2.0 e v0.3.0. Registre regressões e a correção ou o
   aceite explícito de cada regressão material.

Uma execução por caso e braço é suficiente para este marco inicial. Use
os resultados para detectar sinais de regressão antes do benchmark completo.
