# Desk: filas, cadastro de atendentes, regras e renomeação

## Conceitos e telas

- **Conta Blip**: usuário da plataforma. Existir uma conta não comprova cadastro como atendente neste bot.
- **Equipe do bot**, rota `/application/detail/{bot}/team`: membros, acesso e permissões de edição do contato inteligente. Não é Gestão de atendentes e não serve para verificar cadastro Desk.
- **Gestão de atendentes**, rota `/application/detail/{bot}/attendance/desk/team`: cadastro Desk deste bot, filas e capacidade de tickets. Corresponde à família `/attendants`.
- **Fila de atendimento**: documento `/attendance-queues`, com `id`/`uniqueId` e `name`. Os atendentes guardam associações em `teams`, como lista de **nomes**.
- **Regra de atendimento**: documento `/rules`, com condições e destino (`team` e, nos dados atuais, `queueId`). Regra de priorização é outra família; não usar seu endpoint para roteamento comum.

`provided` em 2026-10-30: o usuário reforçou que Equipe e Gestão de atendentes são telas distintas. `validated-api` e `observed-ui`: o próprio usuário já era Admin na Equipe, estava ausente dos 11 cadastros Desk e só passou a aparecer em Gestão de atendentes após SET em `/attendants`.

## Transporte e estado anterior

Todos os exemplos abaixo são **commands LIME**, enviados no body de HTTP `POST https://{contrato}.http.msging.net/commands`, com `Content-Type: application/json` e a chave do bot em Authorization, nunca no arquivo de receita. O efeito é dado por `method`, `uri` e `resource`.

Envelope comum, sem credencial:

```json
{
  "id": "UUID-UNICO-POR-COMMAND",
  "to": "postmaster@desk.msging.net",
  "method": "get",
  "uri": "/attendance-queues?$take=100"
}
```

Antes da alteração, guardar respostas completas de `/attendance-queues`, `/attendants` e `/rules`. Paginar conforme o recurso; no ensaio, `$take=100` retornou todos os 11/11/10 itens, com `total` correspondente. Para diagnóstico de tickets, usar filtro específico da fila e coletar apenas o necessário. No ensaio, `/tickets?$take=1&$filter=team%20eq%20%27Fila%20de%20Teste%27%20and%20closed%20eq%20false` retornou coleção vazia. Não operar tickets para testar cadastro.

Conferir HTTP, `status`, ID correlacionado e identidade do bot em `to`. Uma resposta SET bem-sucedida exige GET independente; sem resposta após timeout, reconciliar antes de repetir.

## Criar uma fila

`validated-api`: `method: set`, URI `/attendance-queues`, tipo `application/vnd.iris.desk.attendancequeue+json`:

```json
{
  "ownerIdentity": "bot@msging.net",
  "name": "Fila de Teste Temporaria",
  "isActive": true,
  "Priority": 0
}
```

O servidor gerou UUID para `id` e `uniqueId` no ensaio. Guardar os IDs retornados, sem derivá-los do nome. Alguns exemplos antigos mostram IDs normalizados a partir de nome; não assumir esse formato em bots atuais.

## Cadastrar e associar um atendente

`validated-api`: `method: set`, URI `/attendants`, tipo `application/vnd.iris.desk.attendant+json`. Para pessoa já com conta Blip, mas ausente do cadastro Desk deste bot, o ensaio criou cadastro e associação em uma chamada:

```json
{
  "identity": "pessoa%40empresa.com@blip.ai",
  "email": "pessoa@example.test",
  "teams": ["Fila de Teste Temporaria"],
  "isEnabled": true,
  "agentSlots": 1
}
```

O valor 1 foi exclusivo do ensaio, não um padrão do projeto. A UI de cadastro ofereceu configuração padrão de 10 tickets simultâneos. Preservar a capacidade atual de atendentes existentes e usar o valor solicitado para novos cadastros.

Para atendente existente, ler seu documento atual e construir a lista **completa** `teams`, acrescentando/removendo somente as filas autorizadas. Preservar `identity`, `fullName`, `email`, `agentSlots` e `isEnabled` quando presentes; não forçar status/presença. O SET usado no teste recebeu a lista completa. A migração de nomes confirmou a substituição dessa lista: o nome antigo saiu e o novo entrou. Não tratar a chamada como append de uma única associação e enviar só a fila nova para quem já participa de filas operacionais.

`observed-ui`: na atribuição individual de uma fila, usuário sem cadastro Desk não apareceu na busca. Em **Inserção em massa**, preencher o e-mail e confirmar o item com Enter exibiu:

- “E-mails não cadastrados no seu chatbot”.
- Aviso de que a atribuição exige atendentes cadastrados; botão Atribuir desabilitado.

Correção: cadastrar via `/attendants` ou por **Gestão de atendentes → Adicionar atendentes**; depois verificar a associação na fila. A tela Equipe não substitui essa etapa. Não há código de erro LIME comprovado para essa validação: a UI bloqueou a submissão e a sessão não oferecia captura WebSocket.

`documented`: [Add new agents](https://docs.blip.ai/#add-new-agents) também aceita coleção de atendentes e descreve convite por e-mail para quem ainda não tem conta Blip. Essa condição e a alteração de permissões não foram ensaiadas; não usar endereços inventados nem convidar pessoas fora do escopo. Teste realizado apenas com conta existente do próprio usuário.

## Criar ou atualizar uma regra de atendimento

`validated-api`: `method: set`, URI `/rules`, tipo **singular** `application/vnd.iris.desk.rule+json`:

```json
{
  "id": "UUID-DA-REGRA",
  "ownerIdentity": "bot@msging.net",
  "title": "Teste isolado",
  "team": "Fila de Teste Temporaria",
  "queueId": "ID-REAL-DA-FILA",
  "isActive": false,
  "conditions": [
    {
      "property": "Contact.Extras.blipAgentTest",
      "relation": "Equals",
      "values": ["VALOR-EXCLUSIVO-DO-TESTE"]
    }
  ],
  "operator": "And",
  "priority": 12
}
```

No ensaio, 12 era posterior às prioridades existentes; não usar 12 fixo em outros bots. `isActive:false` evitou habilitar roteamento durante o teste. A criação, edição de destino, listagem e exclusão foram verificadas; execução das condições/precedência com conversas reais não foi testada.

Campos: `conditions[].property` identifica o dado; `relation` a comparação; `values` os argumentos; `operator` a composição das condições; `team` o destino por nome; `queueId` o ID da fila. `priority` nesta regra não é o documento de regra de priorização de tickets. Preservar a ordem e as regras de outros destinos.

O readback trouxe `relation:"Contains"` na raiz por padrão, embora a condição fosse `Equals`. Interpretar o conteúdo completo e não inferir a avaliação a partir do campo da raiz. Omitir `storageDate` resultou em `0001-01-01T00:00:00.000Z`; para uma nova regra definitiva, preparar o campo datado e verificar o retorno. A atribuição de data explícita não foi ensaiada nesta rodada.

## Renomear fila com atendentes e regras

**Resultado comprovado:** a UI bloqueia edição do nome com atendente vinculado. A API aceitou o SET mantendo o ID sem remover atendentes ou excluir regras. Porém, **mudar somente `name` deixa referências por nome desatualizadas**.

Ensaio na Fila de Teste: SET `/attendance-queues` com o documento lido completo, alterando apenas `name`, retornou sucesso. GET confirmou mesmo ID e quantidade de filas. GET de atendentes e regras mostrou documentos integralmente inalterados, ainda com `teams:[...,"Fila de Teste"]` e `team:"Fila de Teste"`. Após reload, a fila renomeada apareceu com zero atendentes. O nome original foi restaurado e o estado final voltou a coincidir integralmente com o backup.

Procedimento de migração validado na fila temporária:

1. Guardar fila completa, todos os atendentes associados e todas as regras vinculadas. Identificar dependências por ID e nome. Conferir também referências do Builder, tags, regras de prioridade e integrações quando existirem; essas famílias não foram migradas neste ensaio.
2. SET `/attendance-queues` com o documento atual, preservando `id`, `uniqueId`, proprietário, estado e demais propriedades, trocando somente `name`.
3. SET `/rules` para cada regra do destino autorizado: preservar ID/condições/prioridade/estado e `queueId`; atualizar `team` para o nome novo.
4. SET `/attendants` para cada atendente associado: substituir o nome antigo pelo novo na lista completa `teams`; preservar outras filas e configuração.
5. GET independente das três famílias. Verificar ausência do nome antigo nas associações, preservação dos IDs e das demais filas/regras; conferir UI após reload.

No ensaio, os dois atendentes e a regra foram reconhecidos na fila renomeada, sem apagar cadastros ou excluir/recriar a regra. Não é transação atômica: existe intervalo entre atualizações. Não concluir que isso está homologado com tickets ativos, histórico, regras de prioridade, referências de fluxo ou alterações concorrentes. Planejar o impacto para uma mudança real e verificar essas dependências antes da escrita. Condições que comparam um extra com o nome antigo não devem ser alteradas automaticamente: o valor pode ser contrato de integração, distinto do destino `team`.

## Modo da extensão equivalente ao procedimento manual da UI

Pedido posterior do usuário em 2026-10-30: em `Flows-Templates-Manager`, renomear com o comportamento de retirar atendentes/regras, mudar o nome e recolocar os vínculos. Não usar a migração direta anterior como se fosse o mesmo procedimento de edição manual.

`observed-ui` + `validated-api`: fila temporária criada e renomeada pela UI nativa manteve `id`, `uniqueId`, proprietário, `storageDate`, estado e prioridade; somente `name` mudou. A fonte pública do módulo Desk carregado na página também mostra SET do objeto lido com apenas `name` substituído. Não houve captura de frames do Portal.

Na extensão, esse modo remove regras de atendimento/priorização da fila, retira somente sua associação dos atendentes, altera o nome mantendo os IDs da fila e recria as regras com novos IDs e as mesmas condições/prioridades/urgência/estado. Reassocia os atendentes sem recriar seus cadastros ou mudar outras filas/capacidade. Comparações de valores nas condições não são reescritas. A duplicação cria uma nova fila e novas regras; acrescenta as associações, mantendo a origem intacta, e posiciona as regras copiadas após as existentes.

Dependências adicionais identificadas na fonte atual e consultadas via HTTP:

- Tags da fila: GET `/attendance-queues/{uniqueId}/tags`; SET no mesmo caminho com coleção `application/vnd.lime.collection+json`, `itemType:application/vnd.iris.desk.attendancequeuetag+json`, `items:[{"tag":"valor"}]`. Leitura e escrita não vazia comprovadas no teste real da extensão.
- Configurações de encerramento por nome: GET/SET `/owner-team-configurations/{encodeURIComponent(nome)}`, tipo `application/json` para SET. A fonte do Desk passa `attendanceQueue.name`. GET com resposta `{}` foi validado no bot; cópia de configuração não vazia foi validada em simulação. A extensão copia os valores para o novo nome, sem inventar exclusão dos valores antigos.
- Regras de priorização: GET/SET `/priority-rules`, tipo `application/vnd.iris.desk.priority-rules+json`, DELETE por ID. Criação, cópia, recriação e limpeza foram validadas somente em regras inativas das filas temporárias; não se alteraram as seis regras operacionais.

### Opção Forçar finalização

`provided`, 2026-10-30: usuário pediu interruptor desligado por padrão no modal de renomeação. Quando ativado, revisão e confirmação informam quantos tickets ativos da fila serão encerrados antes de renomear. Preparar prévia não encerra tickets. Duplicar não admite essa opção.

`documented`: SET `/tickets/change-status` para `postmaster@desk.msging.net`, tipo `application/vnd.iris.ticket+json`, recurso `{ "id": "ID-DO-TICKET", "status": "ClosedAttendant" }`. GET individual é `/ticket/{id}`. Não confundir com `/tickets/{id}/close`, destinado ao fechamento permanente de ticket previamente encerrado pelo cliente.

Implementação validada em simulação: paginar tickets ativos filtrados pela fila, conferir proprietário/equipe/estado, incluir IDs e consentimento na revisão, reler cada ticket antes e depois de encerrar e reconciliar timeout sem reenviar. Revalidar ausência de tickets e configurações antes da migração. Atendimento transferido ou recém-chegado exige interrupção/nova revisão; não ampliar automaticamente o conjunto autorizado.

## Remoção e limpeza

Para a nova sub-aba **Finalização em massa** da área **Atendimento**, consulte [finalização por filtros](desk-bulk-finalization.md). Ela não renomeia filas: prepara lote de tickets por critérios, confirma, revalida cada ticket e gera relatório. A leitura de tickets foi corrigida para não assumir que o `total` da resposta é global, conforme consulta real de 2026-11-04. Encerramento em massa de clientes reais não foi ensaiado pelo agente.

- Remover apenas associação à fila: SET `/attendants` com lista completa restante. Não DELETE o cadastro de alguém que deve continuar como atendente.
- Remover cadastro Desk criado exclusivamente para teste: DELETE `/attendants/{identity-codificada}`. Para `pessoa%40empresa.com@blip.ai`, codificar a identidade como segmento da URI; o `%40` vira `%2540`. No ensaio, `@blip.ai` também foi codificado como `%40blip.ai` e a remoção funcionou.
- DELETE `/rules/{id}` para a regra temporária, depois DELETE `/attendance-queues/{id}` para a fila temporária sem dependências de teste. Não se comprovou exclusão em cascata.
- Comparar snapshots completos após a limpeza. Em 2026-10-30, as 11 filas, 10 regras e 11 documentos de atendentes ficaram idênticos ao estado inicial; fila/regra/cadastro temporários ausentes.

Fontes documentais adicionais: [fila](https://docs.blip.ai/#create-an-attendance-queue), [regra](https://docs.blip.ai/#create-an-attendance-rule), [atendentes](https://docs.blip.ai/#get-all-bot-39-s-agents), [remoção de atendente](https://docs.blip.ai/#delete-an-agent). A prova de renomeação e dos efeitos sobre vínculos vem do ensaio, não de uma garantia documental universal.
