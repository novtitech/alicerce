---
name: isolando-tenants
description: Garante isolamento entre clientes (tenants) num sistema multitenant em três camadas (aplicação, banco com políticas de linha e mensageria/cache), com os padrões de política, o teste com dois tenants reais e as armadilhas que viram vazamento ou lista vazia. Use ao criar tabela, consulta, fila, cache ou endpoint num sistema multitenant, e ao auditar isolamento.
---

# Isolando tenants

O isolamento é a coluna vertebral de um SaaS: comece qualquer auditoria por ele.

## Três camadas

1. **Aplicação:** o tenant vem do token verificado, nunca do corpo ou da URL; todo acesso a dados passa por uma função que fixa o tenant na transação (ex.: `com_tenant(id, fn)`). Repositório nunca tem `buscar_por_id` que ignora o tenant.
2. **Banco:** política de linha (Row Level Security ou equivalente) **habilitada e forçada**, com a condição de leitura **e** de escrita. O papel da aplicação não pode ignorar a política. Acesso administrativo sem política só por função auditada com allowlist de chamadores.
3. **Mensageria e cache:** a chave de roteamento, de partição e de cache começa pelo tenant.

## Padrões de política

| Padrão | Quando |
|---|---|
| Isolamento total | dado do tenant |
| Tabela global sem política, só leitura | catálogo compartilhado; o motivo documentado |
| Dono + tenant | dado pessoal dentro do tenant |
| Só acréscimo | trilha de auditoria (sem UPDATE/DELETE) |
| Compartilhado no tenant | controle fino na aplicação |
| Exclusão lógica | com índice parcial |

## Armadilhas

- Política só com condição de leitura (escrita cruza tenants).
- Habilitar sem forçar (o dono da tabela ignora a política).
- Esquecer a permissão do papel da aplicação na tabela nova.
- JOIN com tabela sem política.
- Função com privilégio do dono (`SECURITY DEFINER`) sem filtro.
- **Sem o tenant fixado, a política devolve lista vazia, não erro:** o sintoma de esquecimento é "não aparece nada", não vazamento. Investigue lista vazia inesperada por aqui.

## Teste obrigatório

Dois tenants **reais** no banco de teste: o tenant B não lê, não altera, não apaga e não lista nada do A, por cada caminho de entrada (API, job, fila, exportação). Nunca com mock do acesso a dados. Um gate no CI lista tabelas sem política e falha.
