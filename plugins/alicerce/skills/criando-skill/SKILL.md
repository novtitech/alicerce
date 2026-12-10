---
name: criando-skill
description: Cria ou melhora skills, agentes e regras do projeto seguindo o padrão Agent Skills, decidindo antes onde o conhecimento deve morar (checagem, regra de caminho, skill, agente ou AGENTS.md), escrevendo a descrição que dispara no momento certo e testando o gatilho. Use quando a pessoa quer criar uma skill, um agente ou uma regra, ou quando uma tarefa se repetiu pela segunda vez.
argument-hint: "<o que a skill deve fazer>"
---

# Criando skills, agentes e regras

## 1. Onde mora

| Se é… | Vai para |
|---|---|
| mecânico (dá para checar com comando) | lint, teste, gate ou `[[padroes]]` (não é skill) |
| vale sempre, para qualquer arquivo | `AGENTS.md` (curto) |
| convenção de uma área do código | regra em `.claude/rules/<area>.md` com `paths:` |
| fluxo de trabalho repetível, acionado por pedido | skill |
| revisão ou especialidade que precisa de contexto isolado | agente fino que aponta para a skill |

Skills são para fluxos acionáveis, não para documentação geral nem tutorial de tecnologia conhecida.

## 2. Frontmatter primeiro

Se você não consegue escrever uma `description` clara, a skill está mal escopada.

- `name`: minúsculas com hífens, igual ao nome da pasta; prefira gerúndio (`revisando-pr`).
- `description`: terceira pessoa, começa com o que faz ("Revisa…", não "Ajuda com…"), termina com **"Use quando …"** usando as palavras que a pessoa realmente diria; até 1024 caracteres. Para evitar disputa com vizinhas, diga também quando **não** usar.
- `disable-model-invocation: true` para skills caras, com efeito externo ou que só fazem sentido por pedido explícito.
- `allowed-tools` quando a skill é só leitura.
- Agente: `tools` mínimas, `model` pela escada (`.alicerce/referencias/contrato-de-handoff.md`) e seção `## Saída`.

## 3. Corpo

- Menos de 500 linhas; detalhes em arquivos ao lado (`referencia.md`, `exemplos.md`, `scripts/`), linkados a um nível só.
- Passos numerados; checklist copiável para fluxos longos; um exemplo real, não fictício.
- Seções úteis: "O que você recusa", "Quando delegar", tabela "Proibido | Correto".
- Não duplique outra skill ou regra: aponte para ela.

## 4. Teste o gatilho

Escreva 3 pedidos que **devem** disparar e 3 parecidos que **não devem**, e confira, numa sessão nova, se a skill certa foi escolhida. Guarde-os em `testes/gatilhos/<skill>.md`.

## 5. Valide

`python3 .alicerce/alicerce.py validar-pack --raiz .claude`.
