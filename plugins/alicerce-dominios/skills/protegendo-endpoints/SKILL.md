---
name: protegendo-endpoints
description: Protege cada endpoint com autenticação, permissão por escopo específico, acesso a dados com escopo de dono ou tenant e validação de entrada, seguindo uma árvore de decisão para endpoints públicos e autenticados e a convenção recurso:operação. Use ao criar ou alterar rota, handler, server action, RPC ou webhook, e ao criar ou renomear permissões.
---

# Protegendo endpoints

## Árvore de decisão

**O endpoint é público?** (webhook, callback assinado, health check)
→ sem autenticação de usuário, **com** verificação de assinatura no handler e um comentário que justifica ser público.

**É autenticado?**
1. autenticar (token verificado);
2. exigir a permissão **mais específica** (`<recurso>:<operacao>`, com operação em `ler`, `escrever`, `apagar`, `publicar`);
3. acessar dados com escopo de dono/tenant;
4. validar corpo, parâmetros e query na fronteira.

A culpa de um handler sem gate é de quem o adicionou, não de quem revisou: o gate faz parte da definição do endpoint.

## Permissões

- Reaproveite antes de inventar. Permissão genérica demais (`admin`, `*:escrever`) é cheiro.
- Permissão nova = contrato: entra na lista de permissões, nos padrões por papel, na semente, é aplicada e documentada no PR. Renomear permissão quebra tokens já emitidos.
- Teste de autorização negativa por papel em todo endpoint novo.

## Defesa em profundidade

Mesmo com o gate no handler, o repositório filtra por dono/tenant, e a política do banco impõe o mesmo (skill `isolando-tenants`).
