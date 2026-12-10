# Checklist de revisão: Go

- Todo `error` tratado; `fmt.Errorf("...: %w", err)` para manter a causa; `errors.Is/As` para comparar.
- `context.Context` como primeiro parâmetro em I/O, com timeout; nunca guardado em struct.
- Goroutines com dono e término (`errgroup`); canais fechados por quem escreve; `-race` limpo.
- `defer` para liberar recursos, atento a `defer` dentro de laço.
- Sem `panic` em caminho de requisição; `recover` só na borda.
- Mapas não são seguros para escrita concorrente.
- SQL parametrizado; `exec.Command` sem shell com entrada externa.
- `slog` com atributos estruturados, sem segredo.
