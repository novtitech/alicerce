# Origem

O alicerce consolida o material de agentes, skills, regras e hooks que a equipe mantinha em cinco repositórios internos, de stacks diferentes (Rust, TypeScript, Python, mobile). Cada um tinha sua própria versão das mesmas ideias, com graus diferentes de maturidade.

## O que foi mantido

| Ideia | Por quê |
|---|---|
| Revisores somente leitura com formato de achados comum | permite revisão em paralelo e consolidação mecânica |
| Validador que reproduz o achado (quem acusa não executa) | corta falsos positivos sem perder os reais |
| Escala de evidência com nível exigido por severidade | "Não provado" separado de "confirmado" |
| Escada de imposição e tabela de imposição | regra que só existe em texto envelhece |
| Teste primeiro; reproduzir antes de corrigir | prova que o teste cobre o comportamento |
| Servidor impõe regras; isolamento de tenant; trilha imutável | falhas silenciosas recorrentes |
| Hooks de proteção (git, rm, segredos) | erros caros e fáceis de bloquear |
| Gate antes de "pronto" | "pronto" sem evidência era o erro mais comum |
| Aprender com a sessão | correções da pessoa viravam memória solta |

## O que mudou

| Antes | Agora | Motivo |
|---|---|---|
| Agentes e regras escritos para uma stack | agnósticos; a stack entra pelo `alicerce.toml` e pelos perfis | reuso entre projetos |
| Comandos de verificação repetidos em CLAUDE.md, hook e CI | uma lista no `alicerce.toml` lida por todos | listas paralelas divergiam |
| Agentes sem restrição de ferramentas, todos no modelo maior | privilégio mínimo e escada de modelos | custo e risco |
| Hooks em shell com regex sobre a linha inteira | Python, tokenização, testes automatizados | falsos positivos e falsos negativos |
| Instruções com `applyTo:` | regras com `paths:` | `applyTo` é de outra ferramenta e era ignorado |
| Orquestração por convenção | skills de orquestração com pipelines explícitos | fluxo reproduzível |
| Revisão por IA no CI executando testes com a chave disponível | job com chave não executa código do PR | código não confiável perto de segredo |
| Sem validação da própria governança | `validar-pack`, links, referências, frontmatter | a governança quebrava em silêncio |

## O que ficou de fora

| Material | Motivo |
|---|---|
| Conhecimento de domínio de cada produto (regras fiscais específicas, telas, integrações nomeadas) | não generaliza; o plugin `alicerce-dominios` mantém só o método |
| Nomes de pessoas, clientes, servidores e caminhos internos | repositório público |
| Memórias de agentes dos projetos | eram sobre os projetos, não sobre o método |
| Comandos que duplicavam skills | uma forma de chamar cada coisa |
| Regras sem mecanismo nem razão registrada | sem dono, sem como verificar |

## Créditos

Partes do método de evidência, de avaliação de impacto e da escada de imposição derivam do pstack (MIT). Ver [THIRD_PARTY_NOTICES](../plugins/alicerce/THIRD_PARTY_NOTICES.md).
