# Checklist de revisão da linguagem (perfil genérico)

Lido pelo agente `revisor-codigo`. Substitua por um checklist da sua stack ou copie de outro perfil.

- Erros nunca engolidos: todo erro é tratado, propagado com contexto ou registrado com motivo.
- Nada de valor nulo/indefinido alcançável sem checagem na fronteira.
- Conversões numéricas sem truncar ou estourar em silêncio; dinheiro em tipo decimal ou inteiro de centavos.
- Comparação de igualdade com o tipo certo; datas sempre com fuso.
- Concorrência: estado compartilhado com dono claro; nada de bloqueio dentro de código assíncrono; toda tarefa tem dono e cancelamento.
- Recursos (arquivos, conexões, locks) sempre liberados, inclusive no caminho de erro.
- Nada de código morto, comentado ou de depuração.
