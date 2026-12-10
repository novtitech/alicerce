---
paths:
  - "**/package.json"
  - "**/package-lock.json"
  - "**/pnpm-lock.yaml"
  - "**/yarn.lock"
  - "**/bun.lock"
  - "**/pyproject.toml"
  - "**/requirements*.txt"
  - "**/uv.lock"
  - "**/poetry.lock"
  - "**/Cargo.toml"
  - "**/Cargo.lock"
  - "**/go.mod"
  - "**/go.sum"
  - "**/pom.xml"
  - "**/build.gradle*"
  - "**/Gemfile*"
  - "**/composer.*"
---

# Dependências

- Lockfile versionado e usado em modo travado no CI (`npm ci`, `--locked`, `--frozen-lockfile`, `uv sync --locked`).
- Dependência nova exige justificativa no PR: por que o que já existe não serve, manutenção, licença, transitivas, scripts de instalação.
- Versões explícitas; sem fontes git ou URLs soltas; features mínimas.
- Atualizar dependência é tarefa própria, com pedido explícito; não "aproveite" para atualizar outras.
- Ignorar um advisory exige identificador, motivo, prazo de revisão e aprovação.
- Leia o fonte ou a documentação **da versão instalada** quando o comportamento importar.
