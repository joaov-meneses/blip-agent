# SDK como opção de transporte e utilitários

Este projeto não depende da CLI bbuilder. SDK é uma implementação opcional para operações da Blip, escolhida pelo procedimento em `operation-workflow.md`; scripts e skills de domínio continuam independentes dela. As informações de terceiros foram absorvidas como conhecimento, sem instalar ou invocar a CLI.

## Identificar antes de usar

## Autenticação e principal

- Bot HTTP: ID/identidade, contrato e access key do bot, ou token HTTP pronto. `HttpSender` monta `https://<tenant>.http.msging.net/commands`.
- Usuário HTTP: identidade `email-codificado@blip.ai` e access key própria. Para descobrir contratos e listar seus bots, `portal.getTenants` e `portal.getApplications(tenantId)` funcionaram pelo host global `https://http.blip.ai` com `HttpSender` sem tenant no construtor. O sender também permite o host `https://<tenant>.http.blip.ai`. A biblioteca não fornece por si um login Google/SSO nem renovação da chave.
- No esquema `key` dessa biblioteca, token HTTP é base64 de `identidadeCompleta + ':' + base64Decode(accessKey)`; no esquema `token`, fornecer o valor HTTP já pronto. Não duplicar conversões. Confira formatos em `transports.md`.
- `.as(bot)` preserva sender e credencial, mudando o recurso proprietário. `.incorporate()` consulta aplicação no Portal, recebe chave/tenant do bot e cria novo cliente como bot. Não concede acesso nem gera chave. `PluginSender` não implementa o login exigido por esse helper.
- Iframe: `PluginSender` usa `postMessage` e a sessão do Portal. `getCurrentTenant`, `getUser` e `hasBotPermission` são candidatos para integração; conferir compatibilidade. `getUserToken()` não prova que o valor retornado seja uma access key.
- WebSocket: sessão LIME negociada com identidade e esquema aceito pelo servidor. `key`, `external` e credencial HTTP não são formatos sinônimos. A presença pode ser enviada automaticamente; observar efeitos da sessão.

## Aproveitar por operação

| Necessidade | Recurso visto no SDK White Wall | Exigência antes de usar |
|---|---|---|
| Buckets/rascunho | `account.getBucket/setBucket`, `getBuilderFlow/setBuilderFlow` e configuration/global actions | Mesmo alvo, MIME e comparação de leitura; não converter JSON em texto sem intenção. |
| Inspeção local | Tipos, schema, resumo, validação de grafo | Validar compatibilidade com os exports atuais; usar nossos `flow_tools.py`/`check_flow.py` sem dependência externa quando bastarem. |
| Listar serviços | `account.getChildren()` via configuração caller | Comparar com `Application.settings.children` do router; respeitar permissões de cada filho. |
| Relatórios/listas | Namespaces Analytics/Desk/Portal e paginação | Confirmar fonte, query, total/continuação e principal; método disponível não prova resultado completo. |
| Operação sem helper | `sender.sendCommand(envelope)` | Preservar evidência de `to`, método, URI, MIME e autenticação. |

## Controles necessários

O sender HTTP inspecionado repete inclusive escritas em certos erros e devolve apenas `resource`, sem verificar `id`/identidade. A publicação dispara gravações concorrentes, não faz readback e falha se o histórico não existir, possivelmente depois de outros SETs. A redução/expansão altera indicadores de digitação e recompõe metadados; não usar como cópia integral de export. O canal iframe precisa de verificação de origem/remetente, timeout e testes de permissões.

Para uma operação onde esses comportamentos comprometem o resultado, prefira HTTP controlado ou sender adaptado com timeout, envelope completo, correlação, ausência de retry mutável e readback. Ter SDK instalado não basta para escolhê-lo. Não executar HTTP e SDK em paralelo para tentar garantir uma mesma escrita.

Fonte de plataforma: https://docs.blip.ai/#using-sdk-javascript e https://docs.blip.ai/#authentication. As diferenças de implementação acima foram verificadas no código e em ensaios simulados em 2026-09-24. A listagem de acesso teve verificação real separada em 2026-11-08.
