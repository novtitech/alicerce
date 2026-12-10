# Alicerce: instruções para agentes

Este repositório **é** o pack. Ele usa a si mesmo (`alicerce.toml` na raiz).

## Mapa

| Caminho | Conteúdo |
|---|---|
| `plugins/alicerce/` | plugin núcleo: `agents/`, `skills/`, `hooks/`, `regras/`, `referencias/`, `ferramentas/alicerce.py`, `perfis/`, `modelos/` |
| `plugins/alicerce-dominios/` | plugin de domínios |
| `acoes/verificar/` | ação composta do gate |
| `.github/workflows/` | CI própria e workflows reutilizáveis |
| `testes/` | testes da ferramenta e dos hooks (unittest) |
| `exemplos/projeto-python/` | projeto adotante de exemplo |
| `docs/` | documentação; `docs/decisoes/` são as ADRs |

## Gate

```bash
python3 plugins/alicerce/ferramentas/alicerce.py verificar
```

Rode antes de dizer que terminou. Testes isolados: `python3 -m unittest discover -s testes -t testes`.

## Regras do repositório

- Python ≥ 3.11, só biblioteca padrão, na ferramenta e nos hooks. Hooks falham abertos (erro interno não bloqueia o usuário).
- Mudança em hook ou na ferramenta vem com teste.
- Nada específico de uma stack no núcleo; stack vai para `perfis/`.
- Sem nomes de pessoas, clientes ou sistemas internos: o repositório é público.
- Fixtures de segredo nos testes são montadas por concatenação, para não dispararem varreduras.
- Actions fixadas por SHA com a versão em comentário.
- Texto em português do Brasil ([ADR 0006](docs/decisoes/0006-portugues-do-brasil.md)).
- Chave nova no `alicerce.toml` atualiza `PADRAO` na ferramenta e [docs/configuracao.md](docs/configuracao.md).
- Agente ou skill novo atualiza [docs/catalogo.md](docs/catalogo.md).
