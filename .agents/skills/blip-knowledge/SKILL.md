---
name: blip-knowledge
description: Localizar capacidades, receitas e evidências Blip e ampliar a base por descoberta dirigida, sem carregar toda a documentação ou depender de CLI externa.
---

# Localizar e atualizar conhecimento

Comece em `knowledge/INDEX.md`. Para pedido operacional, use `python scripts/resolve_task.py "pedido" --limit 3`, leia a skill principal e execute pelo procedimento `knowledge/guides/operation-workflow.md`. O catálogo sugere caminhos, não autoriza ou executa operações.

Busque trechos com `python scripts/search_knowledge.py "termos" --limit 6`. Use o nome inglês do recurso ou `--source official|postman|local` quando útil. Abra apenas as fontes necessárias; a collection original contém segredos e não deve ser despejada no contexto.

Se não houver receita, busque documentação atual e inspecione a superfície autorizada com `blip-portal`/`blip-websocket`; prepare um helper local quando houver uso repetível. Não encerrar com “não suportado” apenas porque uma skill/script não enumera o recurso. Também não inventar capacidade ou promover hipótese a validação.

Atualize guias de domínio com aprendizado reutilizável e observações com data UTC, alvo, principal, operação, transporte, resultado e limite. Centralize controles comuns, não copie o mesmo procedimento para cada skill. Mantenha links e catálogo de operações coerentes.

Para criar ou atualizar o índice com o conteúdo sanitizado existente, use `python scripts/reindex_knowledge.py`, que não acessa a rede nem relê a collection privada. Se o snapshot/índices de origem estiverem ausentes, `scripts/build_knowledge.py` pode reconstruí-los a partir da documentação e da collection privada. `--refresh` baixa documentação oficial; não use para simples reindexação de notas.
