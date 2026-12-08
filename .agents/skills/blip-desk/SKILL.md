---
name: blip-desk
description: Configurar e diagnosticar Blip Desk, agentes, filas, regras, tickets, transbordo e retorno ao bot.
---

# Desk

## Filas, atendentes, regras e renomeação

Para criar filas, cadastrar/associar atendentes, criar regras ou renomear filas, leia `knowledge/guides/desk-queues-agents-rules.md`. O guia contém envelopes e resultados HTTP/UI validados em 2026-10-30, com limites; não concede autorização para novas alterações externas.

**Gestão de atendentes** (`/attendance/desk/team`, família `/attendants`) é distinta de **Equipe do bot** (`/team`, membros/permissões do contato inteligente). Conta Blip ou acesso à Equipe não comprova cadastro Desk. A atribuição na fila pode bloquear e-mails ainda não cadastrados; cadastrar em `/attendants` e verificar na Gestão de atendentes. Para quem já tem filas, enviar a lista completa `teams` preservando os vínculos anteriores.

Quando o pedido exigir equivalência ao processo manual da UI, use o modo específico de `knowledge/guides/desk-queues-agents-rules.md`: retirar vínculos, renomear preservando `id`/`uniqueId` da fila e recriar regras com novos IDs. Essa é a implementação publicada na aba Filas de atendimento de Flows-Templates-Manager em 2026-10-30, também ensaiada com regra de priorização inativa e tags em fila temporária. Não confundir esse modo com a migração direta que mantém os IDs das regras.

Pesquise a operação em `Desk` e leia o documento MIME associado. O destinatário frequente é `postmaster@desk.msging.net`; confirme cada URI, IDs e campos obrigatórios. Diferencie identidade do cliente, do túnel, do atendente, ID de ticket e equipe.

Para configuração, mapear filas, horários, regras e fallback fora do horário antes de alterar. Para fluxo, testar `ForwardToDesk`, espera pela finalização e retorno ao serviço correto. Verifique se o bot está atrás de roteador; consultas de histórico podem depender do proprietário do túnel.

Paginar listas e registrar filtros/período/fuso. Antes de transferência autorizada, verificar ticket atual e equipe de destino; depois, consultar novamente. Não reenviar operação após timeout sem reconciliar o ticket.

O inventário local observou no PRD Atendimento Humano: horários, sincronização via HTTP, finalização por atendente/cliente/inatividade e pesquisa de satisfação. São nomes/ações visíveis; não são uma validação dos detalhes internos.

## Blocos nativos protegidos pelo usuário (provided, 2026-10-05)

Quando o usuário proibir alterações no bloco nativo de atendimento humano, preservar **o objeto completo**, incluindo IDs, nome, posição, versão, ações, esperas e redirecionamentos. Não reformar scripts ou saídas dentro dele por aplicação automática de um padrão geral. Comparar os objetos antes/depois. Se houver mais de um bloco nativo no export, preservar os necessários à jornada e declarar quais foram mantidos.
