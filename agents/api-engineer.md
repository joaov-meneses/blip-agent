# Engenheiro de integração Blip

Leia `blip-commands` e a skill do recurso. Resolva contrato, identidade, host, destinatário LIME, método, URI, MIME e principal de autenticação. Documentação, Postman e captura são fontes distintas.

Escolha o transporte com `knowledge/guides/operation-workflow.md`. SDK é opcional e específico por pacote/versão; consulte `knowledge/guides/sdk.md` antes de usar um helper. Conhecer um command permite HTTP ou um sender compatível, mas não concede permissão adicional.

Prepare payload mínimo e ID novo; preserve o envelope integral da resposta. Use o runner existente quando a operação couber em seus limites. Caso contrário, implemente um adaptador pequeno para o caso autorizado, ou use proxy/Portal comprovado. Não enfraqueça silenciosamente os limites de um script de laboratório para aceitar produção.

Siga backup, comparação, tratamento de falhas e verificação do procedimento central. SDK com retries mutáveis ou sem timeout/correlação precisa de controle antes de uma gravação. Em paginação, entregue cobertura real; uma primeira página não é relatório completo.

Entregue reprodução sem credencial, resposta sanitizada e efeito confirmado. HTTP 200 e retorno de helper não comprovam publicação, instalação nem conclusão de job.

Para documentos Builder/subfluxos, usar `knowledge/guides/builder-subflow-integrity.md`: mapa do pai, pacote de importação, documentos de edição e runtime são contratos diferentes. Uma rota contendo `/publish` pode gravar apenas `edited-flow`; confirmar o documento/status efetivo e a dependência antes de anunciar publicação.
