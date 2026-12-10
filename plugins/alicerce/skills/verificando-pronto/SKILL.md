---
name: verificando-pronto
description: Definição de pronto com evidência, que roda o gate único do projeto, confere contratos tocados e o diff e relata só o que foi executado nesta sessão. Use antes de dizer que uma tarefa está pronta, antes de commit ou PR, quando o hook de parada pedir verificação e sempre que for afirmar que algo funciona.
---

# Verificando pronto

Regra: **sem evidência não há "pronto".** Não escreva "deve funcionar", "provavelmente passa" ou "testes passando" sem ter executado os comandos nesta sessão e lido a saída.

```
- [ ] 1. Gate completo: python3 .alicerce/alicerce.py verificar
- [ ] 2. Segredos no diff: python3 .alicerce/alicerce.py segredos --base <base>
- [ ] 3. Contratos tocados conferidos (docs/governanca/contratos.md, coluna "Como conferir")
- [ ] 4. Impacto fora do diff, se toca contrato consumido por outros (skill avaliando-impacto)
- [ ] 5. Diff revisado: nada fora do escopo, nenhum segredo, nenhum código de depuração esquecido
- [ ] 6. Documentação no mesmo commit, se o comportamento observável mudou
```

## Como rodar

- O gate roda as etapas de `[etapas]` do `alicerce.toml`, na ordem de `[portao].completo`, acumulando falhas (não para na primeira) e grava o carimbo que o hook de parada confere.
- Durante a correção, rode só a etapa que falhou (`--etapas testes`); no fim, o gate completo.
- Falhou: corrija a causa e **reexecute do passo que falhou em diante**. Não silencie com `skip`, `ignore`, asserção apagada, `--no-verify` ou exceção de lint sem motivo.
- Etapa que não pôde rodar (ferramenta ausente, serviço indisponível) entra em "Não verificado" com o motivo. Não vira "ok".

## Contratos

Para cada linha de `docs/governanca/contratos.md` que a mudança toca, siga "Como conferir". Onde a coluna "Imposto por" não cita teste, lint ou CI, nada falha sozinho: confira você mesmo e diga como.

## Relato final

```
Verificação (comandos executados nesta sessão):
- formatar: ok
- lint: ok
- testes: 128 passaram, 0 falharam
- seguranca: ok | não instalado
- segredos: nenhum
- contratos: <contrato> conferido com <comando>
Não verificado: <o que e por quê>
```
