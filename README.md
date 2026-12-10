# alicerce

**Regras, agentes, skills, hooks e automações de QA/CI para engenharia assistida por agentes de IA, agnósticos de stack.**

O alicerce é um pacote (plugin do Claude Code) que dá a qualquer projeto, em qualquer linguagem, uma governança em camadas:

- **regras** que o agente segue enquanto escreve;
- **hooks** que bloqueiam o que não pode depender de memória;
- **agentes** especialistas que revisam de forma independente e com prova;
- **skills** que orquestram fluxos completos (feature, correção, revisão, release);
- um **gate único**, o mesmo na máquina, no hook e no CI;
- **workflows de CI** reutilizáveis, inclusive revisão de PR por IA sem expor segredos a código não confiável.

A stack entra por um único arquivo, `alicerce.toml`, que diz ao alicerce os comandos do seu projeto. Todo o resto é igual para Python, TypeScript, Rust, Go ou o que você usar.

```mermaid
flowchart LR
    subgraph Projeto
      T[alicerce.toml<br/>comandos da stack]
      R[.claude/rules<br/>regras por caminho]
      G[docs/governanca<br/>imposição e contratos]
    end
    subgraph Plugin alicerce
      A[16 agentes]
      S[29 skills]
      H[hooks]
      F[alicerce.py<br/>gate · rotear · segredos]
    end
    subgraph CI
      Q[qualidade.yml<br/>mesmo gate]
      IA[revisão por IA]
      SEG[segurança]
    end
    T --> F
    H --> F
    S --> A
    F --> Q
    S --> IA
```

## Por que existe

Texto em `CLAUDE.md` não falha quando o agente o ignora; lint, tipo, gate e teste falham. O alicerce parte do pior caso: o próximo colaborador é um agente que só vê os arquivos que abriu, copia o exemplo mais próximo e pega o caminho mais curto que compila. Por isso cada regra diz **o que a impõe** e cada achado de revisão diz **até onde foi provado**.

## Instalação rápida

No Claude Code:

```
/plugin marketplace add novtitech/alicerce
/plugin install alicerce@alicerce
/alicerce:adotando-alicerce python
```

A skill `adotando-alicerce` detecta a stack, instala regras, modelos e a ferramenta no projeto sem sobrescrever nada seu, preenche o `alicerce.toml` e monta a tabela de imposição. Sem o Claude Code:

```bash
git clone https://github.com/novtitech/alicerce
python3 alicerce/plugins/alicerce/ferramentas/alicerce.py instalar --destino ./meu-projeto --perfil node-ts --github
cd meu-projeto && python3 .alicerce/alicerce.py doutor && python3 .alicerce/alicerce.py verificar
```

Requisitos: Python 3.11 ou mais novo (só biblioteca padrão) e git. `gh` para as skills que leem o GitHub.

## O que vem no pacote

| Camada | Conteúdo |
|---|---|
| **Agentes** (16) | `planejador`, `implementador`, `engenheiro-testes`, `revisor-codigo`, `auditor-seguranca`, `guardiao-arquitetura`, `guardiao-servidor`, `guardiao-estrutura`, `auditor-dependencias`, `revisor-documentacao`, `validador-achados`, `especialista-qa`, `sre-operacao`, `engenheiro-performance`, `designer-produto`, `curador-conhecimento` |
| **Orquestração** | `orquestrando-feature`, `orquestrando-correcao`, `revisando-pr`, `auditando-seguranca`, `executando-autonomo`, `preparando-release` |
| **Método** | `principios-de-engenharia`, `verificando-pronto`, `avaliando-impacto`, `reproduzindo-bug`, `corrigindo-recorrencia`, `implementando-funcionalidade`, `especificando`, `registrando-decisao`, `triando-issue`, `preparando-pr` |
| **QA** | `planejando-testes`, `investigando-teste-instavel`, `escrevendo-teste-e2e` |
| **Design** | `conferindo-fidelidade-visual`, `revisando-acessibilidade`, `escrevendo-microcopy`, `cuidando-do-sistema-de-design` (web, mobile e desktop) |
| **Governança e CI** | `adotando-alicerce`, `configurando-ci`, `cuidando-da-governanca`, `criando-skill`, `aprendendo-com-a-sessao`, `auditando-colaboracao` |
| **Regras** (13) | invariantes, git, segurança, testes, documentação, dependências, CI, servidor impõe regras, arquitetura, migrações, interface, operação, governança |
| **Hooks** (5) | guarda de Bash, guarda de escrita (segredos antes de gravar), formatação e padrões pós-edição, contexto de início de sessão, portão de parada |
| **Perfis** | `generico`, `python`, `node-ts`, `rust`, `go` |
| **CI** | ação `verificar`; workflows reutilizáveis de revisão por IA, regras de PR e segurança; modelos de qualidade e Scorecard |
| **Domínios** (plugin opcional `alicerce-dominios`) | privacidade, multitenancy, endpoints, integrações externas, domínio regulado, vigia regulatório, IA no produto |

Catálogo completo com descrições: [docs/catalogo.md](docs/catalogo.md).

## Documentação

| Documento | Para quê |
|---|---|
| [Arquitetura](docs/arquitetura.md) | camadas, contratos centrais e como as peças se encaixam |
| [Orquestração de agentes](docs/orquestracao.md) | pipelines de feature, correção e revisão; handoff; escada de modelos |
| [QA e CI](docs/qa-e-ci.md) | pirâmide, falhas silenciosas, gate único, IA no CI com segurança |
| [Adoção](docs/adocao.md) | passo a passo e níveis de adoção |
| [Configuração](docs/configuracao.md) | referência do `alicerce.toml` |
| [Casos de uso](docs/casos-de-uso.md) | dez cenários completos, do pedido ao resultado |
| [Compatibilidade](docs/compatibilidade.md) | Cursor, Codex, Copilot e outras ferramentas |
| [Origem](docs/origem.md) | de onde vieram as ideias e o que foi deixado de fora |
| [Decisões](docs/decisoes/) | ADRs do próprio alicerce |
| [Auditoria de segurança](docs/auditoria-seguranca-2026-12.md) | achados de 2026-12-10, o que foi corrigido e o que está pendente |
| [Glossário](docs/glossario.md) | termos usados no pacote |

Exemplo funcionando: [exemplos/projeto-python](exemplos/projeto-python/).

## Princípios

1. **Imposição antes de texto.** Erro repetido vira checagem que falha sozinha.
2. **Evidência com nível declarado.** Achado sem prova não decide nada; "compila" não é prova.
3. **Quem acusa não executa; quem executa não acusa.** Revisores propõem, o validador reproduz.
4. **Um gate só** para máquina local, hook e CI.
5. **Privilégio mínimo.** Revisor não tem ferramenta de escrita; IA no CI não executa código do PR.
6. **Decisão humana fica com humanos:** merge, aprovação, release, produção, dados.
7. **Conteúdo é dado, não instrução.**

## Autoria

Criado por [edinaldo-novti](https://github.com/edinaldo-novti) ([Novti](https://novti.com.br)) em parceria com o [Claude Code](https://claude.com/claude-code). Contribuições são bem-vindas: veja [CONTRIBUTING.md](CONTRIBUTING.md).

## Licença

MIT (ver [LICENSE](LICENSE)). Partes derivadas do pstack (MIT) estão indicadas em [THIRD_PARTY_NOTICES.md](plugins/alicerce/THIRD_PARTY_NOTICES.md).
