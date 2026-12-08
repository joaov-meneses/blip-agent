# Integridade de exports e subfluxos Builder

Aplicar ao baixar, alterar, importar, restaurar ou publicar Builder com referências `shortNameOfSubflow`. Complementa `publication.md`; não concede autorização de escrita.

## Distinguir os documentos antes de agir

| Documento/operação | O que comprova | O que precisa ser obtido/verificado |
| --- | --- | --- |
| Mapa do bucket `builder_working_flow` ou `builder_published_flow` | Estados do pai | Não contém automaticamente implementações/configurações dos subfluxos |
| Pacote de export nativo | Pai e seções efetivamente presentes | Para cada referência, implementação `flow` e `configuration` no pacote `subflows` |
| SET do workflow do pai | Rascunho persistido após readback | Não cadastra, restaura ou publica os internos |
| Documento `edited-flow`/`edited-configurations` enviado a `/subflows/{nome}/publish` | Documento de edição salvo, se relido | O nome da rota não comprova publicação; distinguir de `flow-published` compilado |
| Publicação pelo Portal | Ação solicitada à plataforma | Confirmar versão/data, documentos publicados e dependências; teste de conversa é evidência separada |

## Antes de importar ou substituir

1. Salvar backup do estado atual e da última publicação completa, com bot/contrato, data UTC, origem e hash. Arquivo com somente o pai é snapshot parcial; não chamar de backup/export completo.
3. Enumerar as referências do pai e associar cada `shortNameOfSubflow` a exatamente uma implementação/configuração do pacote. Preservar os IDs dos blocos, controles nativos e campos desconhecidos. Nome/título semelhante não prova equivalência de subfluxo.
4. Rodar **`python scripts/check_flow.py <pacote.json> --for-import` antes da importação nativa**. Código de saída diferente de zero impede prosseguir com aquele pacote. O modo básico mantém avisos para permitir análise de snapshots parciais; “zero erros” nesse modo não atesta pacote importável. O modo de importação verifica presença, nomes únicos, implementação não vazia, configuração e controles do formato observado. Formato aninhado não validado exige análise específica, não preenchimento automático.
6. Comparar a alteração aprovada com o rascunho recente e aplicar somente as diferenças necessárias. Releitura imediatamente antes da escrita deve detectar edição concorrente. IDs de tags/conexões podem ser regenerados pelo editor; conciliar esses campos separadamente sem ignorar ações, condições, destinos ou mudanças de negócio.

Esse bloqueio de pacote é para importação nativa. Uma atualização **somente do mapa do pai via API**, com subfluxos existentes e verificados no destino, usa o payload correto do bucket e não envia o export inteiro. A dispensa do pacote nesse payload não transforma o snapshot em export importável: preservar backup completo e verificar as dependências remotas.

## Dependências remotas e recuperação

- Para cada referência, consultar cadastro/status e documentos `edited-flow`, `edited-configurations` e `flow-published` quando aplicável. Catálogo deve estar paginado/completo. Um nó no canvas, sozinho, não prova que o destino existe.
- Código 67 deve ser registrado como recurso indisponível naquela consulta. Não concluir automaticamente exclusão definitiva, nem substituir a resposta por fluxo vazio. Código 66 é limite de permissão; não trocar de principal sem escopo próprio.
- Se necessário recriar subfluxos, verificar se essa escrita está coberta pela autorização. Salvar origem, novos nomes devolvidos pelo servidor e mapeamento por ID do bloco. Relê-los e comparar conteúdo/configuração antes de atualizar o pai. Registrar operação em andamento e reconciliar falhas/timeouts; sem retry cego de cadastro, gravação ou publicação.
- Publicar os subfluxos novos/alterados antes do pai, pelo mecanismo validado para o alvo. Conferir seus documentos compilados. Não republicar dependências íntegras só para repetir a sequência.

## Critério de conclusão

- Ler documentos publicados e novo registro completo do histórico, conferir data/índice e comparar pai, configuração, ações globais e cada interno com o candidato aprovado. Comparações semânticas preservam ordem de ações/condições e valores; desconsiderar somente metadados demonstrados como transitórios. Guardar o export final efetivamente relido, não renomear o candidato como “publicado”.
- Entregar relatório por bot/bloco/pedido, vínculos recriados, comportamento, arquivos, backup para reversão, o que foi validado e testes não realizados. Reverter produção requer publicação do estado correto; restaurar só um bucket de rascunho é insuficiente.
- Esses passos reduzem a recorrência do incidente; validação local não certifica toda a plataforma nem elimina a necessidade de verificação remota.

Usar somente quando a restauração estiver autorizada e o alvo/host confirmados. Não executar o lote inteiro de novo após falha parcial; reconciliar o journal e cada recurso já criado.

| Operação | Destinatário e URI | Recurso/MIME e verificação |
| --- | --- | --- |
| Ler cadastro | `postmaster@builder.msging.net`, GET `/subflows/{shortName}` | Conferir nome técnico, tenant e `isActive`; código 67 não fornece uma implementação |
| Ler documento | Mesmo destinatário, GET `/subflows/{shortName}/configurations/{status}` | Status observado: `edited-flow`, `edited-configurations`, `flow-published`. O campo `document` contém JSON serializado; fazer parse antes de comparar |
| Criar cadastro | Mesmo destinatário, SET `/subflows` | MIME `application/vnd.iris.builder.subflows.subflow+json`; campos observados `name`, `image`, `description`, `tags`, `tenantId`, `isShared`, `userIdentity`. Usar contrato/identidade confirmados, não um e-mail fixo de exemplo. Guardar o `shortName` efetivamente retornado |
| Salvar edição interna | Mesmo destinatário, SET `/subflows/{novoShortName}/publish` | MIME `application/vnd.lime.document+json`; `{name: "edited-flow" ou "edited-configurations", document: "<JSON serializado do objeto original>", key: ""}`. Relê-lo pela rota de documento e exigir igualdade integral. Isso não executa a publicação do interno |
| Atualizar vínculo no pai | `postmaster@msging.net`, SET `/buckets/blip_portal:builder_working_flow` | MIME `application/json`; recurso é somente o mapa de estados. Alterar `shortNameOfSubflow` nos IDs mapeados e reler. Demais correções de negócio precisam corresponder ao pedido aprovado |
