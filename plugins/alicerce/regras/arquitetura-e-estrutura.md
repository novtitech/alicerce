---
paths:
  - "**/*.{ts,tsx,js,jsx,mjs,py,go,rs,java,kt,rb,php,cs,ex,exs,scala,swift,dart,vue,svelte}"
---

# Arquitetura e estrutura

- **Camadas:** adaptador → aplicação (casos de uso) → domínio. O domínio não faz I/O nem conhece framework. A porta é declarada por quem consome e nomeada pela necessidade.
- **Fatias verticais** por funcionalidade; a tela ou o handler só carrega e compõe; regra pura em módulo próprio com teste.
- **Direção de dependências:** nada importa a pasta privada de outra fatia; biblioteca pura não importa interface; pacote não importa app.
- **Tamanho** (o projeto pode apertar): arquivo com alvo ~300 e teto ~500 linhas de código; função até ~80 linhas e até 4 parâmetros. Acima do teto, quem toca extrai pelo menos o que acrescentou.
- **Reaproveitar antes de criar:** ~15 linhas iguais em dois lugares viram extração; copiar e ajustar é proibido, parametrize. Componente compartilhado nasce no segundo uso.
- **Estados inválidos irrepresentáveis:** enum ou união discriminada em vez de `bool` combinados; tipo próprio em vez de `string` para identificadores e valores com regra.
- **Erros com código estável** (contrato), mensagem exibível e identificador de rastreio. Mudar o texto é livre; mudar o código quebra cliente.
- **Toda tarefa assíncrona tem dono; todo I/O externo tem timeout; fan-out tem limite.**
- **Estado em memória do processo** limita a uma réplica: documente, ou mova para fora antes de escalar.
- **Idempotência no efeito** (chave e restrição única); outbox na mesma transação da escrita de negócio.
- Separar serviço exige ganho medido; prefira o que cabe no monólito atual.
