# Contratos

Fonte única dos contratos que uma mudança pode afetar. A skill `implementando-funcionalidade` usa esta tabela para planejar; a `verificando-pronto`, para conferir. A coluna **Imposto por** diz o que falha sozinho quando o contrato é quebrado; onde não há teste, lint ou CI, só uma pessoa ou um agente revisor pega o erro.

| Contrato | Onde | Regra | Imposto por | Como conferir |
|---|---|---|---|---|
| Códigos de erro | `<arquivo>` | únicos e estáveis; mudar o código quebra cliente | `<teste>` | `<comando>` |
| Configuração | `<arquivo>`, `.env.example` | toda chave documentada, com padrão seguro | `<teste>` | `<comando>` |
| API pública | `<openapi, rotas, pacote>` | incompatível só com marcação, migração e ADR | `<teste de contrato>` | `<comando>` |
| Formatos consumidos por máquina | `<eventos, JSON de saída, filas>` | campos só por acréscimo | `<teste>` | `<comando>` |
| Esquema do banco | `<migrações>` | reversível; destrutivo em duas etapas | `<teste de ida e volta>` | `<comando>` |
| Comportamento observável | `<app de referência>` | e2e dos fluxos críticos | `<job e2e>` | `<comando>` |
