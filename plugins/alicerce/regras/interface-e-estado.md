---
paths:
  - "**/*.{tsx,jsx,vue,svelte,astro,html}"
  - "**/*.{css,scss,sass,less}"
  - "**/*.dart"
  - "**/*.swift"
  - "**/*.kt"
  - "**/res/{layout,values,drawable,navigation}/**"
  - "**/*.{xaml,axaml,razor}"
  - "**/*.{qml,ui}"
  - "**/{components,screens,views,widgets,pages,ui}/**"
---

# Interface e estado

Vale para web, mobile e desktop. "Tela" é qualquer superfície que a pessoa usa: página, tela de app, janela, diálogo.

- **"Funciona depois de recarregar" é defeito.** Uma fonte de verdade por dado; nada de copiar prop mutável para estado local.
- **Onde mora o estado:** dá para representar na rota (URL ou deep link) → rota; preferência do usuário → store persistido; efêmero com um consumidor → estado local. Estado do servidor ≠ estado de evento ≠ estado de interface.
- Mutação revalida o que mostrou; otimista sempre com rollback e falha visível com "tentar de novo". Sem atualização dupla.
- Formulário não perde o que foi digitado quando o servidor recusa; o erro aparece no campo.
- **Estados de toda tela:** carregando, vazio (aponta o próximo passo), erro (diz o que fazer), sem permissão. Ação indisponível fica desabilitada com o motivo, não oculta. Dado ausente aparece como "—".
- **Tokens do sistema de design** para cor, espaço, raio e tipografia; valor solto é exceção justificada (skill `cuidando-do-sistema-de-design`).
- **Acessibilidade é critério de aceite:** contraste AA, foco visível, teclado ou navegação equivalente, rótulos para leitor de tela, texto que escala com a preferência do sistema, nada que dependa só de cor. Detalhe na skill `revisando-acessibilidade`.
- Nunca renderize HTML ou markup fornecido pelo usuário sem sanitização (inclui WebView).
- Texto de interface segue o glossário do produto (skill `escrevendo-microcopy`); sem texto fixo onde o projeto tem internacionalização.
- Data e número no fuso e no formato do usuário, por uma função central de formatação.
- Leia a documentação da versão instalada do framework antes de usar APIs que mudam entre versões.
