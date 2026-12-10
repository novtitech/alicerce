---
paths:
  - "**/migrations/**"
  - "**/migracoes/**"
  - "**/migrate/**"
  - "**/alembic/**"
  - "**/db/**"
  - "**/*.sql"
  - "**/schema.*"
---

# Migrações e dados

- Esquema só muda por migração versionada, no mesmo commit da mudança de modelo. Antes de criar, confira o último número (outra branch pode ter criado um).
- Reversão declarada e testada (ida e volta: aplicar, reverter uma, aplicar de novo). Irreversível diz "irreversível; ver runbook".
- Mudança destrutiva em duas etapas (expand/contract): parar de usar → remover em release seguinte, com a etapa de remoção planejada.
- Coluna nova anulável ou com padrão; preenchimento em passo separado e idempotente. Índice criado sem travar a tabela quando o banco permite.
- **Remover um conceito é corte de ponta a ponta no mesmo commit:** validação, campo de formulário, chave de erro, texto visível, campo de resposta da API, variável com o nome antigo. Procure pelo nome técnico **e** pelo nome na língua do produto. O teste é abrir a tela e enviar, não só compilar.
- Toda tabela tem quem é dono do dado, `criado_em` com fuso, retenção declarada ("indefinida" vale, se escrita) e resposta para "o que acontece quando a conta é apagada?".
- Trilha de auditoria só por acréscimo, garantida por permissão do banco (não por convenção) e testada (o UPDATE falha).
- Valor que vale por período tem vigência (`valido_de`, `valido_ate`); não se edita o que já valeu.
- Remover coluna ou tabela com dados, ou migrar banco compartilhado, exige aprovação humana: pare e peça. Backup antes de migrar em produção.
