---
name: cuidando-do-sistema-de-design
description: Mantém o sistema de design do projeto (tokens de cor, espaço, raio, tipografia e movimento; componentes base; temas claro e escuro), audita o uso de valores soltos fora dos tokens e de componentes duplicados, e instala uma catraca no alicerce.toml para que a dívida só diminua, em qualquer plataforma. Use ao criar ou mudar tokens e componentes base, ao auditar a consistência visual, ao adotar tema escuro e quando aparecem cores ou espaçamentos mágicos. Não use para uma tela específica (use o agente designer-produto).
argument-hint: "[auditar | token <nome> | componente <nome>]"
---

# Cuidando do sistema de design

## Fonte única

Tokens num lugar só, gerados para cada plataforma a partir de uma fonte (JSON de tokens, Style Dictionary ou equivalente) quando há mais de uma plataforma. Nomes por **função**, não por valor: `cor-texto-secundario`, não `cinza-600`. Tema escuro é outro mapa dos mesmos nomes. Mudança de token segue `registrando-decisao` se afetar mais de um produto.

| Plataforma | Onde os tokens costumam morar |
|---|---|
| Web | variáveis CSS, tema do framework de estilo |
| Flutter | `ThemeData` e `ThemeExtension` |
| iOS | catálogo de cores e uma enumeração de espaçamentos e fontes |
| Android | `MaterialTheme` (Compose) ou `res/values` |
| Desktop | dicionário de recursos ou tema do toolkit |

## Auditar

1. Conte valores soltos por tipo (cor literal, espaçamento numérico, tamanho de fonte) e por pasta.
2. Liste componentes que reimplementam um componente base (botão, campo, diálogo).
3. Para cada um: substituir por token ou componente, ou justificar a exceção.

Entregue a contagem antes e depois; números medidos, não impressões.

## Catraca

Sem reescrever tudo de uma vez: bloqueie o valor solto **novo** e reduza o antigo aos poucos. Exemplos de `[[padroes]]`, a ajustar à stack:

```toml
[[padroes]]
nome = "cor-fora-do-token"
arquivos = ["src/**/*.{css,scss,tsx,vue}"]
exceto = ["src/tema/**"]
regex = "#[0-9a-fA-F]{3,8}\\b"
mensagem = "use um token de cor do tema."
modo = "bloqueio"

[[padroes]]
nome = "cor-solta-flutter"
arquivos = ["lib/**/*.dart"]
exceto = ["lib/tema/**"]
regex = "Color\\(0x[0-9a-fA-F]{8}\\)"
mensagem = "use Theme.of(context) ou a extensão de tokens."
modo = "bloqueio"
```

Para Swift e Kotlin, o mesmo para `Color(red:` / `UIColor(red:` e `Color(0x`. Registre cada catraca em `docs/governanca/imposicao.md`.

## Componentes

Componente base nasce com: todos os estados (normal, foco, pressionado, desabilitado, erro, carregando), acessibilidade (ver `revisando-acessibilidade`), temas claro e escuro, e captura de referência (ver `conferindo-fidelidade-visual`).
