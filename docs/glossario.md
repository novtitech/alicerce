# Glossário

| Termo | Significado |
|---|---|
| **Achado** | problema relatado por um revisor, no formato comum: severidade, local, evidência, nível, correção |
| **ADR** | registro de decisão arquitetural (`docs/decisoes/`) |
| **Carimbo** | impressão digital da árvore gravada pelo gate completo verde (`.alicerce/estado/verificacao.json`) |
| **Conjunto** | grupo de etapas do gate: `rapido` (pre-commit) ou `completo` (pronto e CI) |
| **Contrato** | formato que alguém fora do diff consome: API, evento, esquema, CLI, arquivo |
| **Descartável** | pasta gerada que pode ser apagada sem perguntar (`node_modules`, `target`…) |
| **Escada de imposição** | impossível > detectado > visível na revisão > lembrado; prefira o degrau mais alto |
| **Etapa** | comando nomeado no `[etapas]` do `alicerce.toml` |
| **Falha silenciosa** | erro que não quebra o build: vazamento entre tenants, duplicidade, segredo em log |
| **Fato de segurança** | o que a mudança garante sobre autorização, isolamento e dados, em uma frase |
| **Gate** | `alicerce.py verificar`: as etapas do projeto, iguais na máquina e no CI |
| **Handoff** | pedido e resposta entre orquestrador e agente, no contrato comum |
| **Nível de evidência** | 1 afirmado · 2 apontado (`arquivo:linha`) · 3 demonstrado (caminho passo a passo) · 4 executado (teste que falha) · 5 reproduzido no app |
| **Não provado** | achado Crítico ou Alto, não refutado, abaixo do nível exigido: o autor responde |
| **Perfil** | `alicerce.toml` e checklist prontos para uma stack (`generico`, `python`, `node-ts`, `rust`, `go`) |
| **Predicado de pronto** | condição verificável que diz quando a tarefa acabou |
| **Rota** | regra que liga caminhos de arquivo a revisores (`[[revisao.rotas]]`) |
| **Skill orquestradora** | skill que a sessão principal executa para coordenar subagentes |
| **Tabela de imposição** | `docs/governanca/imposicao.md`: cada regra, o que a impõe e em que degrau |
| **Unidade** | parte do plano pequena o bastante para um agente, com sua própria verificação |
| **Worktree** | cópia de trabalho do git separada, usada para paralelismo e para o validador |
