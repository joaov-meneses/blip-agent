# Índice de trabalho

Leia este mapa e apenas a skill necessária para a próxima etapa. O mesmo agente percorre as skills conforme a tarefa avança; não precisa carregar todas nem executar outra CLI.

Comece com `python scripts/resolve_task.py "pedido do usuário" --limit 3`. O catálogo sugere procedimentos, não decide sozinho nem executa comandos. Para várias intenções, decomponha o pedido. Sem correspondência, use `blip-knowledge` para investigar o recurso.

Siga `knowledge/guides/operation-workflow.md` para alvo, fontes, escolha de transporte, execução e verificação. Consulte `AGENTS.md` e `config/environments.json` antes de acesso remoto.

| Pedido | Skill | Referência inicial |
|---|---|---|
| Localizar capacidade, atualizar base, operação ainda sem receita | `blip-knowledge` | busca local; `STATUS.md` |
| Construir, inspecionar, alterar ou comparar JSON Builder | `blip-builder` | `guides/builder-json.md`; `scripts/flow_tools.py` |
| UUIDs, organização, Go To, condições nativas e modelo de Exceções | `blip-builder` | `guides/builder-structured-navigation.md` |
| Tags técnicas coloridas do Blip Addons por ação/conteúdo | `blip-builder` + `blip-plugins` | `guides/builder-auto-tags.md` |
| Publicar, versionar e restaurar fluxo | `blip-publish` | `guides/publication.md` |
| Export completo, importação segura e integridade de subfluxos | `blip-builder` + `blip-publish` | `guides/builder-subflow-integrity.md`; `scripts/check_flow.py <pacote.json> --for-import` |
| Scripts 2.0, contexto, HTTP e erros de script | `blip-scripts` | `guides/scripts-2.md` |
| Figma → roteador e sub-bot por quadrante | `blip-figma` | `guides/figma-to-blip.md` |
| Roteadores, serviços, clone e redirecionamento | `blip-router` | guia de Portal e SDK |
| HTTP/LIME, SDK, credenciais e envelopes | `blip-commands` | `guides/transports.md`; `guides/sdk.md` |
| Portal, contrato, bots, permissões e canais | `blip-portal` | `guides/portal.md`; `guides/portal-permissions.md` |
| WebSocket, frames, operações ainda não documentadas | `blip-websocket` | `guides/websocket-capture.md` |
| Extensões iframe, proxy e plugins | `blip-plugins` | `guides/plugins.md` |
| Buckets e documentos persistidos | `blip-bucket` | buscar `Bucket`; `guides/publication.md` se for Builder |
| Relatórios personalizados, mensagens ativas, visão geral, jornada, exportações e Desk | `blip-analytics` | `guides/analytics.md`; `scripts/analytics_catalog.py` |
| Atendimento, tickets, filas e agentes humanos; criar/renomear filas, cadastrar atendentes e regras | `blip-desk` | `guides/desk-queues-agents-rules.md`; buscar `Desk` + operação |
| Finalização em massa por fila, situação, atendente, criação e última mensagem do cliente | `blip-desk` + `blip-plugins` | `guides/desk-bulk-finalization.md` |
| WhatsApp, templates, campanhas, número e WhatsApp Flows | `blip-whatsapp` | docs/registro Postman da operação; `guides/portal-permissions.md` para número |
| Integrar WhatsApp Flow ao Builder: abertura, telas, payload, metadata e token | `blip-whatsapp` + `blip-scripts` | `guides/whatsapp-flows-builder.md` |
| Instrumentação de tracking de jornada | `blip-builder` + `blip-scripts` | `guides/tracking-standard.md`; modelos em `examples/tracking/` |
| IA, intenções, entidades, modelo e assistentes | `blip-ai` | buscar `Artificial Intelligence` + recurso |

Caminhos da tabela relativos ao projeto quando começam por `scripts/`; demais referências relativas a `knowledge/`. Skills em `.agents/skills/<nome>/SKILL.md`.
## Busca e evidência

Rode **python scripts/reindex_knowledge.py** para criar o índice. Em seguida, use **python scripts/search_knowledge.py "termos" --limit 6** e abra apenas as referências pertinentes.

O índice consulta os guias locais e títulos com links para a documentação oficial. O [estado da base](STATUS.md) descreve as fontes de evidência. Mantenha capturas, coleções e exports reais no espaço privado do projeto.
