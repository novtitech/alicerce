# Checklist de revisão: Rust

- Sem `unwrap`, `expect`, `panic!`, indexação ou aritmética que possa estourar em caminho alcançável por entrada externa; use `?`, `get`, `checked_*`.
- `Result` nunca ignorado (`let _ =` só com motivo).
- Erros tipados (`thiserror` ou equivalente) com código estável; `anyhow` só em binários.
- Async: nada bloqueante no runtime (`spawn_blocking`), guard de lock não atravessa `.await`, toda task tem dono (`JoinSet`), cancelamento seguro.
- `unsafe` só isolado, com comentário `// SAFETY:` explicando o invariante.
- Exceções de lint com `#[expect(..., reason = "...")]`, não `#[allow]`.
- Tipos novos (newtype, enum) em vez de `bool`/`String` para decisões e identificadores; `Debug` de tipos sensíveis mascarado.
- `tracing` com campos estruturados, sem segredo.
