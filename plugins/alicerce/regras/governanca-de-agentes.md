---
paths:
  - ".claude/**"
  - ".alicerce/**"
  - "AGENTS.md"
  - "CLAUDE.md"
  - "alicerce.toml"
  - "docs/governanca/**"
---

# Governança de agentes

- **Camadas com papéis distintos:** regras (o agente segue enquanto escreve) · hooks (bloqueiam sem depender de memória) · agentes (revisões independentes) · skills (fluxos repetíveis) · CI (auditoria que ninguém pula).
- `AGENTS.md` é a porta de entrada para qualquer ferramenta; `CLAUDE.md` só importa o `AGENTS.md`. Os dois carregam em toda sessão: só o que vale sempre.
- Regra nova é **verificável** (comando, lint, teste ou checklist objetivo) e diz o que a impõe em `docs/governanca/imposicao.md`. Prefira mecanismo a prosa (`.alicerce/referencias/escada-de-imposicao.md`).
- Fonte única: formato de achados, contratos e imposição têm um arquivo cada; o resto aponta para eles.
- Regras por caminho em `.claude/rules/` com `paths:` (não `applyTo:`, que é de outra ferramenta).
- Skills seguem o padrão Agent Skills: `name` igual à pasta, `description` em terceira pessoa com "Use quando…", corpo com menos de 500 linhas. Agentes declaram `tools` mínimas, `model` e seção `## Saída`.
- Depois de mudar governança: `python3 .alicerce/alicerce.py validar-pack --raiz .claude`.
- Mudanças em governança passam por CODEOWNERS.
