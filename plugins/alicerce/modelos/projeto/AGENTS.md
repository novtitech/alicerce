# <Nome do projeto>

<Uma ou duas frases: o que o produto faz e para quem.>

Idioma do código, dos commits e da documentação: <pt-BR>.

## Mapa

| Pasta | O que vive lá |
|---|---|
| `<src/...>` | <...> |
| `docs/decisoes/` | ADRs |
| `docs/governanca/` | `imposicao.md` (regra → o que a impõe) e `contratos.md` (contratos públicos) |

Fluxo de uma requisição: <entrada> → <validação> → <caso de uso> → <persistência> → <resposta>.

## Comandos

```bash
python3 .alicerce/alicerce.py verificar            # gate completo (o mesmo do CI)
python3 .alicerce/alicerce.py verificar --conjunto rapido
python3 .alicerce/alicerce.py rotear --base origin/main   # revisores para o diff
<comando para subir o ambiente de desenvolvimento>
```

## Como trabalhamos

- Governança: invariantes e regras em `.claude/rules/` (carregadas por caminho), agentes e skills do plugin alicerce.
- Antes de dizer "pronto": skill `verificando-pronto`. Sem evidência não há pronto.
- Funcionalidade de ponta a ponta: `/alicerce:orquestrando-feature`. Bug: `/alicerce:orquestrando-correcao`. Revisão: `/alicerce:revisando-pr`.
- Mudança que atravessa módulos nasce numa spec (`docs/specs/`); decisão estruturante vira ADR.
- Erro corrigido pela segunda vez? Não acrescente texto: `/alicerce:corrigindo-recorrencia`.

## Regras do projeto

Curtas e numeradas, para serem citadas como "AGENTS.md (n)" na tabela de imposição.

1. <regra que vale sempre neste projeto>
2. <...>

## O que este projeto não faz

- <não-objetivo> (ver ADR NNNN)
