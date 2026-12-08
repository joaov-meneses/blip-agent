---
name: blip-bucket
description: Consultar, listar e atualizar documentos em buckets Blip, com MIME, escopo, backup e distinção entre persistência e publicação.
---

# Bucket e persistência

Busque `Bucket` e a operação desejada. As URIs documentadas incluem `/buckets` e `/buckets/{document_key}`; destinatário usual `postmaster@msging.net`. Confirme o namespace do bot autenticado. Um bucket no roteador não equivale ao bucket de um sub-bot.

Para leitura, liste somente se não conhecer a chave. Respeite paginação e `total` quando documentados. Para escrita, leia antes, preserve MIME, salve backup e faça diff. O `resource` pode ser JSON, texto ou outro documento MIME; não converta tudo em string. O parâmetro `expiration` precisa da unidade e semântica da referência atual.

Chaves observadas na collection: `blip_portal:builder_working_flow`, `blip_portal:builder_published_flow`, `blip_portal:builder_latestpublications` e `blip_portal:builder_lock`. São detalhes de aplicação; não manipule lock para tomar edição de outra pessoa e não use buckets de publicado como endpoint de publicação.

O bucket de flow do Builder contém o pai; juntar flow/configuração/ações não recupera automaticamente os subfluxos. Para baixar backup/export completo ou restaurar dependências, aplicar `knowledge/guides/builder-subflow-integrity.md` e conferir o recurso completo do histórico.

Para conteúdo reutilizável do chatbot, avalie a extensão `Resources`, que possui contrato próprio; bucket e recurso de mensagem não são sinônimos. Confirme o efeito por GET após escrita. Nunca rode deletes em lote para exploração.
