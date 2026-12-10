---
paths:
  - "**/*.{tsx,jsx,vue,svelte,astro}"
  - "**/*.{css,scss}"
  - "**/components/**"
  - "**/app/**"
  - "**/pages/**"
---

# Interface e estado

- **"Funciona depois de recarregar" é defeito.** Uma fonte de verdade por dado; nada de copiar prop mutável para estado local.
- **Onde mora o estado:** dá para representar na URL → URL; preferência do usuário → store persistido; efêmero com um consumidor → estado local. Estado do servidor ≠ estado de evento ≠ estado de interface.
- Mutação revalida o que mostrou; otimista sempre com rollback e falha visível com "tentar de novo". Sem atualização dupla.
- Formulário não perde o que foi digitado quando o servidor recusa; o erro aparece no campo.
- **Estados de toda tela:** carregando, vazio (aponta o próximo passo), erro (diz o que fazer), sem permissão. Ação indisponível fica desabilitada com o motivo, não oculta. Dado ausente aparece como "—".
- **Tokens do sistema de design** para cor, espaço, raio e tipografia; valor solto é exceção justificada.
- **Acessibilidade é critério de aceite:** contraste AA, foco visível, teclado, rótulos, nada que dependa só de cor.
- Nunca renderize HTML fornecido pelo usuário sem sanitização.
- Data e número no fuso e no formato do usuário, por uma função central de formatação.
- Leia a documentação da versão instalada do framework antes de usar APIs que mudam entre versões.
