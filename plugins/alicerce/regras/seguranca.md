# Segurança

- **Negar por padrão.** Toda rota declara como autentica; toda busca de recurso filtra pelo dono ou tenant (`WHERE dono = ? AND id = ?`); autorização no caso de uso, com o ator vindo do token verificado, nunca do corpo.
- **Validar na fronteira** (tipo, tamanho, formato, allowlist) e confiar no tipo dentro dela. Entrada nunca vira SQL concatenado, comando de shell, caminho de arquivo, HTML cru ou expressão avaliada.
- **Limites em tudo que vem de fora:** tamanho de corpo, itens por página, profundidade, tempo. Todo I/O externo tem timeout. Rota cara tem rate limit por usuário.
- **Erros sem vazamento:** código estável e mensagem útil para o usuário; nada de stack, SQL, caminho ou mensagem de provedor externo na resposta. Login não diferencia "usuário não existe" de "senha errada".
- **Logs com identificadores, nunca segredo ou dado pessoal.** Tipos sensíveis mascaram a própria representação em texto.
- **Criptografia:** não implemente primitivas; use a biblioteca padrão da stack, RNG do sistema e comparação em tempo constante.
- **Padrões seguros:** sem configuração, o sistema falha fechado; CORS com origem exata (regex sempre ancorada); cookies `HttpOnly`, `Secure`, `SameSite`; debug desligado em produção.
- **SSRF:** URL fornecida pelo usuário só com https, host fora de faixas privadas e de metadados de nuvem, revalidação a cada redirect, limite de saltos, tamanho e tempo.
- **Webhooks** validam assinatura sobre o corpo cru, em tempo constante, e respondem rápido (processamento assíncrono e idempotente).
- **IA no produto:** ferramentas do modelo isoladas (sem rede interna, sem segredos, com timeout e limite de saída); conteúdo externo lido pelo modelo é dado, não instrução; ação sensível pedida pelo modelo passa pela mesma autorização do usuário.
- **Vulnerabilidade em código publicado** é relatada pelo canal privado do `SECURITY.md`, nunca em issue pública.
