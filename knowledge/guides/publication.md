# Publicação e restauração de Builder

Use este procedimento com `blip-publish` e o fluxo geral em `operation-workflow.md`. Estado revisto em 2026-10-20 UTC. Publicar deve confirmar persistência, runtime e, quando pedido, comportamento conversacional; não é uma única gravação de bucket.

Para qualquer fluxo com referências de subfluxo, aplicar primeiro `builder-subflow-integrity.md`. Importação nativa exige `check_flow.py <pacote.json> --for-import` sem erros; publicar internos novos/alterados antes do pai e reler o histórico completo no final. Essa verificação previne o uso de snapshots incompletos como pacotes de importação.

## Escolher o caminho pela evidência

| Situação | Caminho disponível | Evidência e limite |
|---|---|---|

## Documentos que precisam ser distinguidos

- **Editor:** `flow` com mapa de estados e campos `$contentActions`, `$conditionOutputs`, `$defaultOutput`, layout e IDs.
- **Export:** `{flow, configuration, globalActions}` e, quando o pai referencia subfluxos, `subflows` com suas implementações/configurações. Um arquivo só de estados não contém automaticamente os outros documentos.
- **Buckets:** famílias `blip_portal:builder_working_*` e `blip_portal:builder_published_*`, com flow, configuration e global_actions.
- **Runtime:** configuração da Application do host Builder. `settings.flow.states` é uma lista compilada com `inputActions`, `input`, `outputActions`, `afterStateChangedActions` e `outputs`.
- **Histórico:** índice `blip_portal:builder_latestpublications` e documentos numerados de versões. Nenhum dos dois substitui o runtime.

`set /buckets/blip_portal:builder_working_flow` é documentado como alteração que ainda requer publicação. A requisição Postman `pm-078` nomeada “Publish flow” grava rascunho. Fonte: [Change Builder flow](https://docs.blip.ai/#change-builder-flow).

## Receita de execução

1. Identifique bot de destino, principal, fluxo/versão desejados e escopo. Ler a skill não autoriza um alvo.
2. Salve cópia integral e hashes do rascunho, publicado, configuration, globalActions, Application compilada e histórico presentes. Registre ausência como ausência; não substitua por objeto vazio. Para clone, guarde origem e destino separadamente.
3. Inspecione/diff com `scripts/flow_tools.py`, verifique grafo com `scripts/check_flow.py` e revise scripts/configurações relevantes. Confira IDs, rotas entre serviços, variáveis, integração e campos desconhecidos.
4. Se houver compilação, use um caminho validado para os tipos de ação. Não envie o export como Application. Não reutilize runtime antigo para publicar alterações novas do editor.
5. Releia o alvo imediatamente antes da escrita para detectar mudanças desde o backup. Grave somente documentos previstos, com plano de reconciliação para falha parcial. Não pressupor transação nem repetir lote após timeout.
6. Publique pelo caminho escolhido. O Portal capturado enviou `set lime://builder.hosting@msging.net/configuration?caller=<bot>@msging.net` para `postmaster@msging.net`, MIME `application/json`, recurso `{Template:"builder", Application:"<JSON serializado>"}`. Isso é uma chamada observada, não um endpoint universal nem garantia de acesso para qualquer principal.
7. Confirme por leituras independentes: Application/runtime, três documentos publicados e versão/índice. Verifique rascunho e Desk somente quando fizerem parte da alteração. Compare semanticamente, preservando ordem de ações/condições; datas e metadados técnicos podem diferir.
8. Faça teste de conversa quando incluído no pedido/escopo. Registre resultado separado de publicação. Entregue bot/versão, diferenças, forma de retorno e limites.

A leitura HTTP própria de `builder.hosting` sem `caller` funcionou no laboratório; a variante GET com caller falhou com código 66. A escrita validada no clone usou caller. Não generalize a permissão entre GET/SET, destinatários ou identidades.

A captura do Portal inclui working, published, runtime, configuração Desk e histórico. Requisições/respostas concorrentes não definem ordem obrigatória. A implementação da extensão usada como evidência não vira dependência do agente; recrie apenas a operação necessária a partir da receita e dos envelopes comprovados.

## Reversão

Restaurar exige a versão completa e publicação pelo caminho escolhido. Uma cópia apenas de `flow` não restaura configuration/globalActions nem runtime. Em falha parcial, primeiro leia o estado efetivo; reconcilie com o plano autorizado. Não anuncie rollback completo sem readback das partes relevantes.

## Ferramentas e limites atuais

1. Com `BlipClient` e `HttpSender`, leia a aplicação exata pela conta de usuário e use a chave existente do bot em memória. Limite destinos, URIs e escritas ao pedido. Correlacione o envelope, use timeout e impeça retries mutáveis. Salve backups dos rascunhos, histórico e Application disponíveis. Valide o pacote de edição e os documentos de cada subfluxo.
2. Consulte `/configuration/caller` e procure a configuração `Application` de um owner `*.builder.hosting@msging.net` ou `builder.hosting@msging.net`. Quando não houver Application, confira o `Cluster` da configuração de `admin@msging.net` e aplique a regra de hosting do Portal. No teste, o interno usou `enterprise.builder.hosting@msging.net` e o externo novo usou `builder.hosting@msging.net`. Para inicialização, o host devolveu seus modelos nativos por GET `/templates/builder` e `/templates/subflow`. Use a Application de destino existente quando disponível, inclusive seu ID de fluxo, e preserve os campos de infraestrutura.
3. Compile com o formato observado no Builder. Divida as ações de conteúdo ao redor do input, preserve saídas, `shortNameOfSubflow`, ações locais e ações pós-transição. Reproduza os metadados de mensagens/eventos e o tracking habilitado no destino. Remova campos do editor iniciados com `$` somente após ler os campos necessários. Compare o resultado com um subfluxo nativo publicado equivalente antes da primeira escrita. O subfluxo usa `settings.flow` de tipo `subflow`, versão 2. O pai usa tipo `flow`, versão 1, e incorpora as ações globais. O ensaio reproduziu integralmente um subfluxo publicado de 16 estados.
4. Publique cada interno para `postmaster@builder.msging.net` com SET `/subflows/{shortName}/publish`, MIME `application/vnd.lime.document+json` e recurso `{name:"flow-published", document:"<Application serializada>", key:"<identidade de hosting do pai>"}`. Releia `/subflows/{shortName}/configurations/flow-published` e compare a Application integral. Só avance para os pais quando todos os internos estiverem confirmados.
5. Releia o rascunho e o índice anterior. Publique o runtime de cada pai para `postmaster@msging.net` com SET `lime://<hosting>/configuration?caller=<bot>@msging.net`, MIME `application/json`, recurso `{Template:"builder", Application:"<Application serializada>"}`. Confira o runtime pelo host efetivo. Grave e releia flow, configuration e global actions em `builder_published_*`. Grave a versão completa com os `subflows` e só então atualize o índice de histórico. Para histórico ausente, a inicialização nativa usa índice anterior 10 e coleção vazia, gerando índice 1. Confirme as três partes e os documentos compilados dos internos. Se houver falha parcial, reconcilie cada parte antes de qualquer repetição.

## Outros significados de “publicar”

**Subfluxos:** a documentação de “Change Builder flow of subflow” mistura `/subflows/{shortname}/configurations/edited-flow` com `/subflows/{shortname}/publish` e menciona publicação manual. Resolver a divergência por fonte/captura/teste autorizado; `pm-209` é apenas leitura de `/subflows`. [Fonte oficial](https://docs.blip.ai/#change-builder-flow-of-subflow).

**WhatsApp Flows:** `get /whatsapp-flows/publish/{id}` (`pm-196`, `postmaster@wa.gw.msging.net`) é mutável e publica uma jornada Meta, não Builder. Use `blip-whatsapp` e as restrições atuais da Meta/Blip.

### Correção pontual com edição pendente no rascunho
