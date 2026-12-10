# Catálogo

Gerado a partir do frontmatter. A descrição completa (quando usar e quando não usar) está em cada arquivo.

## Sumário

- [Agentes do núcleo](#agentes-do-núcleo)
- [Skills do núcleo](#skills-do-núcleo)
- [Regras](#regras)
- [Plugin alicerce-dominios](#plugin-alicerce-dominios)

## Agentes do núcleo

| Agente | Modelo | Ferramentas | O que faz |
|---|---|---|---|
| [`auditor-dependencias`](../plugins/alicerce/agents/auditor-dependencias.md) | sonnet | Read, Grep, Glob, Bash | Audita a cadeia de suprimentos da mudança (dependências novas ou atualizadas, licenças, advisories, scripts de instalação, lockfile e actions de CI) com as ferramentas da stack, sem alterar manifestos. |
| [`auditor-seguranca`](../plugins/alicerce/agents/auditor-seguranca.md) | opus | Read, Grep, Glob, Bash | Audita mudanças e superfícies do sistema contra OWASP ASVS 5.0 e Top 10:2025, padrões inseguros, vazamento de informação, negação de serviço, injeção, autorização e riscos de IA (prompt injection, ferramentas usadas contra o usuário). |
| [`curador-conhecimento`](../plugins/alicerce/agents/curador-conhecimento.md) | sonnet | Read, Grep, Glob, Bash, Edit, Write | Mantém a governança verdadeira, conferindo no código cada afirmação de CLAUDE.md, AGENTS.md, regras, skills e da tabela de imposição, corrigindo o texto (não o código), eliminando duplicação e propondo subir de degrau as regras que só existem em texto. |
| [`designer-produto`](../plugins/alicerce/agents/designer-produto.md) | sonnet | Read, Grep, Glob, Bash, Edit, Write | Desenha e revisa a experiência em web, mobile ou desktop (fluxo, hierarquia, estados de tela, microcopy, acessibilidade e fidelidade ao design aprovado), tratando divergência de comportamento como pergunta e não como decisão própria. |
| [`engenheiro-performance`](../plugins/alicerce/agents/engenheiro-performance.md) | sonnet | Read, Grep, Glob, Bash, Edit, Write | Mede antes de otimizar, perfila, propõe a mudança com seu custo em legibilidade, mede de novo no mesmo cenário e deixa um teste ou orçamento que impede a regressão. |
| [`engenheiro-testes`](../plugins/alicerce/agents/engenheiro-testes.md) | sonnet | Read, Grep, Glob, Bash, Edit, Write | Encontra lacunas de teste no comportamento alterado e, quando pedido, escreve testes que falhariam sem a mudança, confirmando a falha e a passagem. |
| [`especialista-qa`](../plugins/alicerce/agents/especialista-qa.md) | sonnet | Read, Grep, Glob, Bash | Desenha e audita a estratégia de testes do projeto (pirâmide por camada, coberturas obrigatórias de falhas silenciosas, e2e dos fluxos críticos, dados de teste, ambientes descartáveis e gates de CI) e investiga instabilidade. |
| [`guardiao-arquitetura`](../plugins/alicerce/agents/guardiao-arquitetura.md) | opus | Read, Grep, Glob, Bash | Avalia se uma mudança se encaixa no desenho do sistema, se o contrato público continua estável, se a ergonomia serve a humanos e a agentes e se existe solução mais simples, recomendando ADR quando a decisão é estruturante. |
| [`guardiao-estrutura`](../plugins/alicerce/agents/guardiao-estrutura.md) | sonnet | Read, Grep, Glob, Bash | Audita tamanho de arquivos e funções, onde cada coisa mora, direção de dependências e duplicação, sempre com números medidos e um plano de divisão concreto, usando catraca para que a dívida só diminua. |
| [`guardiao-servidor`](../plugins/alicerce/agents/guardiao-servidor.md) | sonnet | Read, Grep, Glob, Bash | Audita se toda regra de negócio visível na interface é imposta no servidor (validação, cálculo, autorização, políticas e o que a resposta expõe), seguindo o fluxo entrada, validação, autorização, regra, persistência e resposta. |
| [`implementador`](../plugins/alicerce/agents/implementador.md) | sonnet | Read, Grep, Glob, Bash, Edit, Write | Implementa uma unidade de trabalho bem delimitada com teste primeiro e a menor mudança que faz o teste passar, e devolve a evidência da verificação. |
| [`planejador`](../plugins/alicerce/agents/planejador.md) | opus | Read, Grep, Glob, Bash | Transforma um pedido, issue ou spec num plano executável com predicado de pronto, contratos afetados, unidades verificáveis e o agente certo para cada uma. |
| [`revisor-codigo`](../plugins/alicerce/agents/revisor-codigo.md) | sonnet | Read, Grep, Glob, Bash | Revisa o código alterado em busca de problemas reais de corretude, robustez, concorrência, tratamento de erros e desvio das regras escritas do projeto, usando o checklist da linguagem em .alicerce/revisao.md. |
| [`revisor-documentacao`](../plugins/alicerce/agents/revisor-documentacao.md) | sonnet | Read, Grep, Glob, Bash | Confere se a documentação alterada ou afetada diz a verdade sobre o código, se os exemplos usam a API real, se links e âncoras resolvem e se o texto é claro e sem marcas de texto gerado. |
| [`sre-operacao`](../plugins/alicerce/agents/sre-operacao.md) | sonnet | Read, Grep, Glob, Bash, Edit, Write | Cuida de entrega e operação (pipelines de CI/CD, imagens, deploy, configuração por ambiente, observabilidade, alertas, runbooks, backup e restauração) com produção tocada só por pedido explícito. |
| [`validador-achados`](../plugins/alicerce/agents/validador-achados.md) | sonnet | Read, Grep, Glob, Bash | Tenta refutar, no código e executando testes numa worktree temporária, os achados de outros revisores, levando cada um ao nível de evidência exigido e atribuindo veredito e confiança final. |

## Skills do núcleo

### Orquestração

| Skill | O que faz |
|---|---|
| [`orquestrando-feature`](../plugins/alicerce/skills/orquestrando-feature/SKILL.md) | Conduz uma funcionalidade do pedido ao PR com vários agentes, passando por triagem, spec quando necessária, gate humano, plano, unidades com teste primeiro (em paralelo quando independentes), verificação, impacto, revisão em paralelo com validação dos achados e um ciclo limitado de correção. |
| [`orquestrando-correcao`](../plugins/alicerce/skills/orquestrando-correcao/SKILL.md) | Conduz a correção de um bug de ponta a ponta, reproduzindo com teste falhando antes de tocar no código, corrigindo a causa raiz, verificando, revisando a correção e checando se o erro é recorrente e merece subir de degrau. |
| [`revisando-pr`](../plugins/alicerce/skills/revisando-pr/SKILL.md) | Revisa um PR ou o diff local com revisores especialistas em paralelo, escolhidos por roteamento determinístico dos arquivos, valida os achados executando reproduções e entrega um relatório consolidado com veredito, provas e o que não foi verificado. |
| [`auditando-seguranca`](../plugins/alicerce/skills/auditando-seguranca/SKILL.md) | Faz uma auditoria de segurança completa do projeto ou de uma área, com inventário de superfícies, STRIDE por superfície, auditores em paralelo, cadeia de suprimentos, CI e repositório, validação dos achados e plano de correção. |
| [`executando-autonomo`](../plugins/alicerce/skills/executando-autonomo/SKILL.md) | Executa uma tarefa longa sem supervisão até um predicado verificável, iterando com a menor mudança justificada, registrando decisões num log só por acréscimo e deixando um arquivo de retomada para pausar e continuar entre sessões. |
| [`preparando-release`](../plugins/alicerce/skills/preparando-release/SKILL.md) | Prepara uma release SemVer (versão calculada a partir dos commits, changelog no formato Keep a Changelog, gate, auditoria de dependências e PR de release), deixando a publicação para um humano. |

### Método

| Skill | O que faz |
|---|---|
| [`principios-de-engenharia`](../plugins/alicerce/skills/principios-de-engenharia/SKILL.md) | Princípios de decisão para engenharia assistida por agentes, cobrindo prova no artefato real com escala de evidência, causa raiz, ataque à premissa, teste de comportamento, unidades verificáveis, modelagem do domínio, idempotência, subtrair antes de somar e autonomia com freio. |
| [`especificando`](../plugins/alicerce/skills/especificando/SKILL.md) | Escreve e mantém specs vivas sincronizadas com o código, com decisões numeradas, contratos, topologia, critério de aceite demonstrável, perguntas abertas com recomendação e um gate humano antes de codar, além da passada final de conferência entre spec e código. |
| [`implementando-funcionalidade`](../plugins/alicerce/skills/implementando-funcionalidade/SKILL.md) | Método em seis fases para implementar uma funcionalidade numa única sessão (entender, planejar, teste primeiro, implementar, revisar e verificar, documentar e entregar) sem pular para o código antes da hora. |
| [`reproduzindo-bug`](../plugins/alicerce/skills/reproduzindo-bug/SKILL.md) | Reproduz um bug com um teste que falha, sem corrigi-lo, escolhendo a camada certa de teste, formulando a hipótese de causa raiz com arquivo e linha e classificando a confiança da reprodução. |
| [`avaliando-impacto`](../plugins/alicerce/skills/avaliando-impacto/SKILL.md) | Avalia o que uma mudança pode quebrar fora do diff, achando o fato de que a segurança da mudança depende e provando-o executando código, em vez de listar chamadores. |
| [`verificando-pronto`](../plugins/alicerce/skills/verificando-pronto/SKILL.md) | Definição de pronto com evidência, que roda o gate único do projeto, confere contratos tocados e o diff e relata só o que foi executado nesta sessão. |
| [`registrando-decisao`](../plugins/alicerce/skills/registrando-decisao/SKILL.md) | Registra uma decisão de arquitetura ou de processo como ADR numerada, com contexto, decisão, alternativas rejeitadas, consequências, custo de reversão e como conferir a conformidade, sem nunca apagar ADRs antigas. |
| [`triando-issue`](../plugins/alicerce/skills/triando-issue/SKILL.md) | Tria issues do GitHub (lê com comentários, procura duplicatas, tenta reproduzir, identifica vulnerabilidades e classifica tipo, área, prioridade e esforço), entregando rascunhos de resposta sem alterar nada. |
| [`preparando-pr`](../plugins/alicerce/skills/preparando-pr/SKILL.md) | Prepara commits em Conventional Commits e abre um pull request em rascunho com título padronizado e corpo estruturado (resumo, mudanças, como testar, riscos, verificação com comandos, achados e checklist). |

### QA

| Skill | O que faz |
|---|---|
| [`planejando-testes`](../plugins/alicerce/skills/planejando-testes/SKILL.md) | Planeja os testes de uma iniciativa ou audita os de um módulo por risco, cobrindo a matriz comportamento × camada, as falhas silenciosas obrigatórias, os fluxos críticos de e2e, os dados de teste e o que entra no gate. |
| [`escrevendo-teste-e2e`](../plugins/alicerce/skills/escrevendo-teste-e2e/SKILL.md) | Escreve testes ponta a ponta dos fluxos críticos com ambiente isolado e descartável, provedores externos falsos, seletores estáveis, espera por condição e artefatos de diagnóstico, integrando-os ao CI por filtro de caminhos. |
| [`investigando-teste-instavel`](../plugins/alicerce/skills/investigando-teste-instavel/SKILL.md) | Investiga um teste instável até a causa (sincronização por sleep, estado compartilhado, ordem, relógio, rede, recurso) usando repetição controlada e bisseção, e corrige a causa em vez de adicionar retry ou desligar o teste. |

### Design (web, mobile e desktop)

| Skill | O que faz |
|---|---|
| [`conferindo-fidelidade-visual`](../plugins/alicerce/skills/conferindo-fidelidade-visual/SKILL.md) | Confere a fidelidade de uma tela implementada ao design aprovado, em web, mobile ou desktop, com capturas automatizadas em dois temas e dois tamanhos, comparação lado a lado e por sobreposição, lista das medidas que mais erram e bloqueio mecânico de valores fora dos tokens. |
| [`revisando-acessibilidade`](../plugins/alicerce/skills/revisando-acessibilidade/SKILL.md) | Revisa a acessibilidade de uma tela ou fluxo contra WCAG 2.2 nível AA, em web, iOS, Android ou desktop, combinando verificação automatizada, navegação só por teclado ou leitor de tela e checagem de contraste, tamanho de texto e alvos de toque, e devolve achados com o critério violado e a correção. |
| [`escrevendo-microcopy`](../plugins/alicerce/skills/escrevendo-microcopy/SKILL.md) | Escreve ou revisa os textos de interface (botões, rótulos, mensagens de erro, estados vazios, confirmações, notificações) seguindo um glossário do produto, com a ação no início, o próximo passo explícito e o tom do produto, e mantém o glossário em docs/design/GLOSSARIO.md. |
| [`cuidando-do-sistema-de-design`](../plugins/alicerce/skills/cuidando-do-sistema-de-design/SKILL.md) | Mantém o sistema de design do projeto (tokens de cor, espaço, raio, tipografia e movimento; componentes base; temas claro e escuro), audita o uso de valores soltos fora dos tokens e de componentes duplicados, e instala uma catraca no alicerce.toml para que a dívida só diminua, em qualquer plataforma. |

### Governança e adoção

| Skill | O que faz |
|---|---|
| [`aprendendo-com-a-sessao`](../plugins/alicerce/skills/aprendendo-com-a-sessao/SKILL.md) | Colhe as lições de uma sessão, sprint ou iniciativa (correções da pessoa, armadilhas do ambiente, o que custou tempo, decisões tomadas) e leva cada uma ao lugar certo, seja regra, skill, contexto do projeto, invariante, ADR, runbook, memória de agente ou checagem automática. |
| [`corrigindo-recorrencia`](../plugins/alicerce/skills/corrigindo-recorrencia/SKILL.md) | Transforma um erro que se repete numa checagem que falha sozinha (arquitetura, tipo, lint, gate ou teste), provando que a checagem pega o erro real, atualizando a tabela de imposição e enxugando o texto que ela substitui. |
| [`cuidando-da-governanca`](../plugins/alicerce/skills/cuidando-da-governanca/SKILL.md) | Checa a saúde da governança de agentes do projeto (frontmatter, nomes, links, regras de caminho sem alvo, descrições sobrepostas, hooks, tabela de imposição, mecanismos prometidos que nada aciona e memória de agentes) com scripts e corrige o que for texto. |
| [`criando-skill`](../plugins/alicerce/skills/criando-skill/SKILL.md) | Cria ou melhora skills, agentes e regras do projeto seguindo o padrão Agent Skills, decidindo antes onde o conhecimento deve morar (checagem, regra de caminho, skill, agente ou AGENTS.md), escrevendo a descrição que dispara no momento certo e testando o gatilho. |
| [`adotando-alicerce`](../plugins/alicerce/skills/adotando-alicerce/SKILL.md) | Instala e configura o alicerce num projeto, detectando a stack, escolhendo o perfil, instalando regras, modelos e a ferramenta com lock, preenchendo os comandos do gate no alicerce.toml, ativando git hooks e montando a tabela de imposição inicial. |
| [`configurando-ci`](../plugins/alicerce/skills/configurando-ci/SKILL.md) | Configura o CI do projeto com os workflows reutilizáveis do alicerce, cobrindo gate único, varredura de segredos, regras de PR, segurança (dependency review, CodeQL, zizmor, Scorecard) e revisão por IA com separação entre código não confiável e segredos, além de orientar a proteção de branch. |
| [`auditando-colaboracao`](../plugins/alicerce/skills/auditando-colaboracao/SKILL.md) | Audita o processo de colaboração no GitHub (proteção de branches, commits sem PR, PRs mesclados sem aprovação ou fora do padrão, mudanças de governança sem CODEOWNER, CI vermelho e alertas de segurança abertos) com um coletor somente leitura, confirmando cada alerta antes de relatar. |

## Regras

Instaladas em `.claude/rules/alicerce-<nome>.md`. As com `paths:` carregam só quando o agente toca arquivos que casam.

| Regra | Carrega | Assunto |
|---|---|---|
| [`00-invariantes`](../plugins/alicerce/regras/00-invariantes.md) | sempre | Invariantes (valem para todo arquivo) |
| [`arquitetura-e-estrutura`](../plugins/alicerce/regras/arquitetura-e-estrutura.md) | por caminho | Arquitetura e estrutura |
| [`ci-github`](../plugins/alicerce/regras/ci-github.md) | por caminho | CI no GitHub |
| [`colaboracao-git`](../plugins/alicerce/regras/colaboracao-git.md) | sempre | Colaboração e git |
| [`dependencias`](../plugins/alicerce/regras/dependencias.md) | por caminho | Dependências |
| [`documentacao`](../plugins/alicerce/regras/documentacao.md) | por caminho | Documentação |
| [`governanca-de-agentes`](../plugins/alicerce/regras/governanca-de-agentes.md) | por caminho | Governança de agentes |
| [`interface-e-estado`](../plugins/alicerce/regras/interface-e-estado.md) | por caminho | Interface e estado |
| [`migracoes-e-dados`](../plugins/alicerce/regras/migracoes-e-dados.md) | por caminho | Migrações e dados |
| [`operacao-e-observabilidade`](../plugins/alicerce/regras/operacao-e-observabilidade.md) | por caminho | Operação e observabilidade |
| [`seguranca`](../plugins/alicerce/regras/seguranca.md) | sempre | Segurança |
| [`servidor-impoe-regras`](../plugins/alicerce/regras/servidor-impoe-regras.md) | por caminho | O servidor impõe as regras |
| [`testes`](../plugins/alicerce/regras/testes.md) | por caminho | Testes |

## Plugin alicerce-dominios

## Agentes de domínio

| Agente | Modelo | Ferramentas | O que faz |
|---|---|---|---|
| [`especialista-api-externa`](../plugins/alicerce-dominios/agents/especialista-api-externa.md) | sonnet | Read, Grep, Glob, Bash, WebFetch | Diagnostica e desenha integrações com APIs de terceiros (ERP, pagamentos, mensageria, CRM) a partir de um catálogo versionado gerado da especificação oficial, reproduzindo com chamada de controle antes de levantar hipóteses e separando código de configuração. |
| [`especialista-dominio-regulado`](../plugins/alicerce-dominios/agents/especialista-dominio-regulado.md) | opus | Read, Grep, Glob, Bash, WebFetch, WebSearch | Diagnostica e revisa código de domínio regulado (fiscal, contábil, financeiro, saúde, telecom), ancorando cada afirmação em fonte oficial com versão, separando defeito de código de defeito de configuração e tratando correção como evento e não como edição. |
| [`especialista-privacidade`](../plugins/alicerce-dominios/agents/especialista-privacidade.md) | opus | Read, Grep, Glob, Bash, WebFetch, WebSearch | Analisa tratamento de dados pessoais contra a lei aplicável (LGPD, GDPR, CCPA ou a que o projeto declarar), cobrindo minimização, base legal, retenção, exclusão, logs, terceiros e titulares vulneráveis, e responde no formato norma, obrigação, onde o código cumpre e lacuna. |
| [`vigia-regulatorio`](../plugins/alicerce-dominios/agents/vigia-regulatorio.md) | opus | Read, Grep, Glob, Bash, Edit, WebFetch, WebSearch | Agente periódico que varre fontes oficiais de normas que afetam o produto, atualiza um único documento de calendário regulatório que só cresce e audita o código contra ele, escalando prazos próximos sem item no roadmap. |

## Skills de domínio

### Domínios

| Skill | O que faz |
|---|---|
| [`avaliando-ia-no-produto`](../plugins/alicerce-dominios/skills/avaliando-ia-no-produto/SKILL.md) | Desenha, protege e avalia funcionalidades com LLM ou modelos de ML no produto, cobrindo caminho assíncrono, saída versionada, ferramentas isoladas, prompt injection, decisão humana sobre pessoas e um conjunto de avaliação com categorias de alucinação comparado antes e depois. |
| [`integrando-servico-externo`](../plugins/alicerce-dominios/skills/integrando-servico-externo/SKILL.md) | Desenha e implementa conectores com sistemas externos (ERP, CRM, pagamentos, lojas) mantendo o esquema do produto como fonte da verdade, com tabela de mapeamento por conector, identificador interno anulável, precedência por campo, webhooks idempotentes e catálogo versionado do provedor. |
| [`isolando-tenants`](../plugins/alicerce-dominios/skills/isolando-tenants/SKILL.md) | Garante isolamento entre clientes (tenants) num sistema multitenant em três camadas (aplicação, banco com políticas de linha e mensageria/cache), com os padrões de política, o teste com dois tenants reais e as armadilhas que viram vazamento ou lista vazia. |
| [`protegendo-dados-pessoais`](../plugins/alicerce-dominios/skills/protegendo-dados-pessoais/SKILL.md) | Checklist prático de privacidade para quem implementa (minimização, logs, exclusão de conta, retenção, consentimento, terceiros, titular vulnerável e dado de teste), com os testes que provam cada item. |
| [`protegendo-endpoints`](../plugins/alicerce-dominios/skills/protegendo-endpoints/SKILL.md) | Protege cada endpoint com autenticação, permissão por escopo específico, acesso a dados com escopo de dono ou tenant e validação de entrada, seguindo uma árvore de decisão para endpoints públicos e autenticados e a convenção recurso:operação. |
