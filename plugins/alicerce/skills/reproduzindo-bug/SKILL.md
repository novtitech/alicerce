---
name: reproduzindo-bug
description: Reproduz um bug com um teste que falha, sem corrigi-lo, escolhendo a camada certa de teste, formulando a hipótese de causa raiz com arquivo e linha e classificando a confiança da reprodução. Use quando um bug é reportado, quando um comportamento parece errado e antes de qualquer correção.
argument-hint: "<sintoma ou issue>"
---

# Reproduzindo um bug

**Não corrija nada nesta skill.** Sem reprodução, não há correção.

## Passos

1. **Sinais:** sintoma exato, área, passos, versão, ambiente, dono/tenant afetado, mensagem e código de erro. Se o projeto tem códigos de erro com explicação, comece por ela. Falta algo crítico? Pergunte antes de seguir.
2. **Camada certa de teste:**

   | O bug está em | Teste |
   |---|---|
   | lógica pura, cálculo, parsing | unitário |
   | acesso a dados, transação, isolamento, migração | integração com banco real em container |
   | contrato entre serviços, formato de mensagem | contrato |
   | fluxo de tela, navegação, estado do cliente | e2e de navegador ou componente |
   | serviço externo | integração com dublê do serviço (mock só do externo) |

3. **Localize:** `rg` pelo sintoma e pelo conceito, `git log -S`, `git blame` nas linhas suspeitas.
4. **Trace o caminho** da entrada ao efeito.
5. **Hipótese em uma frase:** "Quando `<entrada>`, o código faz `<errado>` porque `<causa raiz>`", com `arquivo:linha`.
6. **Reaproveite** fixtures e padrões de teste vizinhos.
7. **Escreva o teste** que falha mostrando o comportamento errado, **junto com o caminho feliz** no mesmo cenário (para provar que o setup está certo e a falha não é do teste).
8. **Classifique:**

   | Classe | Significado |
   |---|---|
   | CONFIRMED | o teste falha pelo motivo da hipótese |
   | LIKELY | falha, mas a causa não está isolada |
   | UNCONFIRMED | não foi possível fazer falhar |
   | SKIPPED | exige o que não está disponível (credencial real, volume, hardware, corrida rara) |
   | ALREADY_FIXED | o comportamento atual já está correto |

9. **No máximo 3 hipóteses distintas.** Depois de duas com a mesma premissa, ataque a premissa.

## Regras

Deixe o teste no repositório (ele vira a regressão). Não olhe PRs de correção existentes antes de formular a hipótese. Registre metadados, nunca conteúdo pessoal ou segredos.

## Saída

```markdown
## Reprodução: <sintoma>
**Classe:** CONFIRMED | LIKELY | UNCONFIRMED | SKIPPED | ALREADY_FIXED
**Causa raiz (hipótese):** Quando … faz … porque … (arquivo:linha)
**Teste falhando:** <arquivo::nome> · comando · trecho da saída
**Pista para a correção:** …
**Faltou para confirmar:** …
```
