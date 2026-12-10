# Segurança

## Versões suportadas

Só a versão mais recente recebe correções.

## Auditorias

- [2026-12-10](docs/auditoria-seguranca-2026-12.md): auditoria de ponta a ponta antes da primeira versão pública. Corrigida na v0.2.0, exceto as pendências de configuração da organização listadas lá.

## Como relatar

Use o relato privado de vulnerabilidades do GitHub (aba **Security** → **Report a vulnerability**). Não abra issue pública.

Inclua o que é afetado (hook, ferramenta, workflow), como reproduzir e o impacto. Respondemos em até 5 dias úteis.

## Escopo

Em escopo:

- Formas de contornar os hooks de proteção (`guarda_bash`, `guarda_escrita`) que um agente usaria sem intenção maliciosa da pessoa.
- Workflows reutilizáveis que exponham segredos ou executem código não confiável com permissões elevadas.
- Injeção de comando na ferramenta `alicerce.py` a partir de conteúdo do repositório analisado.

Fora de escopo:

- Os hooks não são uma fronteira de segurança contra um agente ou pessoa deliberadamente maliciosos; são uma rede contra erros. Contornos que exigem intenção (ofuscação proposital, por exemplo) são bem-vindos como issue, não como vulnerabilidade.
- Comandos definidos pelo próprio projeto no `alicerce.toml` rodam com `shell=True` por desenho.
