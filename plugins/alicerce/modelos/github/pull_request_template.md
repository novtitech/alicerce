## Resumo

<!-- 2 a 4 frases sobre o efeito da mudança, não a repetição do título. -->

## Mudanças principais

-

## Como testar

1.

## Riscos e impactos

- [ ] Toca dados (esquema, migração, retenção)
- [ ] Toca permissões ou autenticação
- [ ] Toca contrato público (API, eventos, configuração) — ver `docs/governanca/contratos.md`
- [ ] Toca mensageria, jobs ou integrações externas
- [ ] Mudança incompatível (título com `!`, nota de migração e ADR)

## Verificação

<!-- Cole o relato da skill verificando-pronto: comandos executados e resultados. -->

```
```

## Achados da revisão

<!-- Confirmados e corrigidos; "Não provado" com uma resposta para cada um. -->

## Checklist

- [ ] Base correta e título em Conventional Commits
- [ ] Teste que falharia sem a mudança (ou motivo de não ter)
- [ ] Gate verde (`python3 .alicerce/alicerce.py verificar`)
- [ ] Documentação atualizada no mesmo PR
- [ ] Nenhum segredo, dado real ou código de depuração
