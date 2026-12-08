# Atendimento — finalização em massa por filtros

## Filtros e significado

Critérios combinados por AND, somente tickets ativos `Waiting`, `Open` ou `Assigned`, nunca tickets encerrados:

- `queueId`: fila cadastrada, mostrada pelo nome; vazio considera todas.
- `status`: `active` (todos), `Open` (em atendimento), `Waiting` (aguardando) ou `Assigned` (atribuído).
- `assignment`: `any`, `assigned` ou `unassigned`. Ausência de `agentIdentity` é diferente de somente verificar `status:Waiting`.
- `createdFrom`/`createdTo`: intervalo de `storageDate`, inclusivo; `minimumAgeHours`: idade mínima desde criação.
- `lastInputFrom`/`lastInputTo`: intervalo da última mensagem recebida do cliente; `minimumInactivityHours`: tempo mínimo sem nova mensagem.
- `limit`: tamanho do lote entre 1 e 500; a UI oferece 25/50/100/250/500, padrão 100.

Campos da UI usam data e hora no fuso do navegador e são convertidos para ISO com fuso. O serviço recusa datas sem fuso, intervalos invertidos, situações não ativas e horas inválidas. Idade/inatividade são calculadas no instante fixo da prévia; não incorporam novos tickets enquanto o usuário confirma.

## Consultas e evidência

`documented` + `validated-api`: GET `/tickets/{id}/messages?$take=100&$skip=N&$ascending=false&getFromOwnerIfTunnel=true`. O endpoint retorna histórico do cliente, não exclusivamente mensagens daquele ticket. Considerar `direction:received`, ignorar documentos `application/vnd.iris.*` e tipos técnicos conhecidos (digitando, notificações, recibos, redirecionamento). Um evento recebido `application/vnd.iris.ticket+json` realmente apareceu antes do último texto do cliente. Conferir data, ordem descendente e IDs únicos; buscar páginas adicionais quando necessário. Conteúdo de mensagens e identidades de clientes não são enviados para a tela/relatório.

Se o filtro exigir última mensagem e o histórico estiver ausente, expirado, inacessível, fora de ordem ou incompleto, excluir o candidato e informar a quantidade. Não usar criação do ticket, mensagem enviada pelo bot ou evento do Desk como substituto. A documentação informa expiração da consulta por ticket após um mês; não prometer cobertura irrestrita de históricos antigos.

Fontes: [tickets](https://docs.blip.ai/#get-all-tickets-of-a-bot), [histórico por ticket](https://docs.blip.ai/#get-all-messages-from-a-customer-by-a-ticket), [encerramento](https://docs.blip.ai/#close-a-ticket-as-attendant). Leituras próprias são `validated-api`, não frames do Portal.

## Protocolo da extensão

Rotas POST HTTP, sem cache; credencial resolvida em tempo de execução para o Builder escolhido:

| Rota `/api/desk/tickets/` | Efeito |
|---|---|
| `options` | Lista filas, apenas GET LIME |
| `preview` | Inicia consulta assíncrona; responde com job de prévia, sem encerramentos |
| `status` | Consulta por `jobId` ou `operationId`, validando bot/contrato/credencial |
| `finalize` | Consome prévia confirmada, com `previewJobId`, UUID `operationId` e tag escolhida quando necessária |
| `cancel` | Solicita interrupção do job, aguardando reconciliação de eventual envio em curso |

A prévia guarda no servidor IDs exatos e estado necessário; retorna tabela com número/ID, fila, situação, presença de atendente, criação, idade, última mensagem quando consultada e tags. A UI confirma quantidade, Builder e critérios, oferece download da prévia e relatório por ticket. Não aceitar IDs arbitrários de encerramento enviados pelo cliente.

Tags ativas podem ser strings ou objetos com `name`; unir às tags das filas incluídas. Preservar tags de cada ticket. Se houver tickets sem classificação, exigir escolha de uma tag cadastrada antes de iniciar; revalidar catálogo. A finalização em massa usa SET `/tickets/change-status`, tipo `application/vnd.iris.ticket+json`, com `id`, `status:ClosedClient` e `tags`. A leitura de confirmação aceita esse status mesmo com `closed:false`, caso em que o ticket ainda pode aparecer para o atendente. O encerramento na renomeação de filas usa `ClosedAttendant` e continua exigindo `closed:true`.

Antes de cada envio: reler ticket por ID e conferir proprietário, fila, situação, atendente, criação e critérios. Se o filtro depender de última mensagem, reler e exigir que ela continue igual à prévia. Mudança resulta em **ignorado**, sem envio. Novos IDs nunca entram automaticamente. Timeout é reconciliado por GET, sem repetir o SET. Falha/interpretação incerta interrompe o restante e gera relatório. Encerramento confirmado com tags não confirmadas continua contado como efeito realizado, mas marca o lote `interrupted`, mesmo sem tickets restantes; não anunciar sucesso integral. Cancelar não desfaz encerramentos.

Repetir a mesma confirmação recupera o job, sem novos envios. Prévia consumida não admite outra confirmação. A trava por Builder é compartilhada com duplicação/renomeação de filas. A UI guarda somente ponteiro de recuperação em `sessionStorage`; não guarda a chave. Trocar de sub-aba pode recuperar prévia/relatório e os filtros correspondentes; não reexecuta finalização automaticamente.

## Limites atuais

- Prévia e relatório expiram após 15 minutos no serviço. Registro de jobs e idempotência são em memória, até 200 jobs; implantação/reinício os perde. A UI informa expiração/reinício e oferece consulta de situação/nova consulta, sem retry automático de encerramento. Não é fila durável nem trava distribuída; a instância existente possui uma réplica.
- Leitura de tickets tem limite de 100 páginas de 100. Consulta que não confirmar fim exige restringir filtros. Histórico examina até 1000 candidatos por consulta e até 20 páginas por ticket; limites e exclusões são informados, sem ampliar o lote silenciosamente.
- Leitura/paginação/encerramento não são transação. Revalidação reduz mudanças concorrentes, mas não elimina a janela entre o último GET e o SET.
