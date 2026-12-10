---
name: revisando-acessibilidade
description: Revisa a acessibilidade de uma tela ou fluxo contra WCAG 2.2 nível AA, em web, iOS, Android ou desktop, combinando verificação automatizada, navegação só por teclado ou leitor de tela e checagem de contraste, tamanho de texto e alvos de toque, e devolve achados com o critério violado e a correção. Use ao revisar uma tela nova ou alterada, antes de uma release com interface, e quando alguém relata dificuldade de uso. Não use para fidelidade ao design (use conferindo-fidelidade-visual) nem para textos (use escrevendo-microcopy).
argument-hint: "<tela, fluxo ou componente>"
---

# Revisando acessibilidade

Acessibilidade é critério de aceite, não melhoria. Ferramenta automática pega só parte dos problemas; o resto exige usar a tela como a pessoa usaria.

## 1. Automático primeiro

Rode o verificador da plataforma e registre o comando como etapa (`a11y`) no `alicerce.toml` quando o projeto aceitar:

| Plataforma | Verificador |
|---|---|
| Web | axe-core (integrado ao teste e2e ou de componente), Lighthouse |
| Android | Accessibility Scanner; checagens de acessibilidade do Espresso ou do Compose |
| iOS | Accessibility Inspector (auditoria); `performAccessibilityAudit` em UI tests |
| Flutter | `meetsGuideline` (`textContrastGuideline`, `androidTapTargetGuideline`, `labeledTapTargetGuideline`) |
| Desktop | o inspetor de acessibilidade do sistema (Accessibility Insights, Accessibility Inspector, Accerciser) |

## 2. Manual, em cada tela

- [ ] **Só teclado** (web e desktop) ou **leitor de tela** (TalkBack, VoiceOver, NVDA): dá para completar o fluxo inteiro?
- [ ] Ordem de foco segue a ordem visual; foco **visível**; nada prende o foco; diálogo devolve o foco ao fechar.
- [ ] Todo controle tem nome acessível que diz a ação ("Excluir pedido 123", não "ícone lixeira"); imagem decorativa é ignorada pelo leitor.
- [ ] Papel e estado anunciados (botão, selecionado, expandido, desabilitado com motivo).
- [ ] Erro de formulário anunciado e ligado ao campo; não depende só de cor.
- [ ] Contraste: texto 4,5:1 (3:1 se grande); componentes e ícones informativos 3:1.
- [ ] Texto a 200 % (web) ou no maior tamanho do sistema (mobile) sem cortar nem sobrepor.
- [ ] Alvo de toque ou clique de pelo menos 24×24 px (WCAG 2.2); nas plataformas móveis, siga o mínimo delas (44 pt no iOS, 48 dp no Android).
- [ ] Movimento respeita "reduzir movimento"; nada pisca mais de 3 vezes por segundo.
- [ ] Mudança de conteúdo importante anunciada (região viva, anúncio de acessibilidade).
- [ ] Orientação e tamanho: funciona em retrato e paisagem, e com zoom.

## 3. Achados

No formato de `.alicerce/referencias/formato-de-achados.md`, com o critério WCAG (ex.: 1.4.3 Contraste) no título. Bloqueio do fluxo por teclado ou leitor de tela é **Alta**; contraste e nomes faltando em ação principal, **Média**.

## 4. Imposição

Problema que voltou duas vezes vira checagem: regra do verificador no teste, `[[padroes]]` (ex.: imagem sem descrição, ícone clicável sem rótulo), ou componente do sistema de design que já nasce acessível. Ver `corrigindo-recorrencia`.
