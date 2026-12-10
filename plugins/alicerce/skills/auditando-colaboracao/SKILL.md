---
name: auditando-colaboracao
description: Audita o processo de colaboração no GitHub (proteção de branches, commits sem PR, PRs mesclados sem aprovação ou fora do padrão, mudanças de governança sem CODEOWNER, CI vermelho e alertas de segurança abertos) com um coletor somente leitura, confirmando cada alerta antes de relatar. Use periodicamente, antes de uma auditoria externa, ou quando a pessoa pergunta se o fluxo de trabalho está sendo seguido.
argument-hint: "[dias=14]"
allowed-tools: Read, Bash(bash *), Bash(gh *), Bash(git log *), Bash(jq *)
---

# Auditando a colaboração

Somente leitura: esta skill não altera o repositório, não comenta em PRs e não muda configurações.

## 1. Colete

```bash
bash <diretório desta skill>/scripts/coletar.sh "${1:-14}" > /tmp/colaboracao.json
```
O coletor usa `gh` e `jq`; o que não tiver permissão aparece como `"sem acesso"`.

## 2. Confirme cada alerta

Abra o PR, o commit ou a configuração e confirme o fato antes de relatar. Não relate como violação o que tem explicação registrada no próprio PR.

## 3. Classifique

| Severidade | Situações |
|---|---|
| Crítica | branch principal sem proteção; force push ou commit direto na principal; segredo exposto |
| Alta | PR para a principal fora de release/hotfix (quando o projeto usa branch de integração); mudança em governança sem aprovação de CODEOWNER; alerta de segurança aberto há mais de 7 dias |
| Média | PR mesclado sem aprovação quando há mais de um mantenedor; CI vermelho na principal; PR com mais de 800 linhas |
| Baixa | título fora do padrão; PR parado há mais de 14 dias |

## Saída

```markdown
## Colaboração: últimos <n> dias
**Métricas:** PRs mesclados · % com aprovação · commits sem PR · tempo com CI vermelho na principal · alertas abertos
| # | Severidade | Situação | Evidência (link) | Recomendação |
|---|---|---|---|---|
**Não verificado:** <o que o token não pôde ler>
```
Se a pessoa pedir para publicar o relatório, mostre o texto e peça confirmação antes.
