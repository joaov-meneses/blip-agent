---
name: blip-commands
description: Escolher e executar transporte HTTP, SDK ou proxy para commands LIME Blip, com autenticação, correlação, paginação e diagnóstico por operação.
---

# Commands, HTTP e SDK

Use o procedimento comum em `knowledge/guides/operation-workflow.md`. A semântica do recurso vem da skill de domínio; esta skill define como levar a operação ao servidor e verificar a resposta.

Leia `knowledge/guides/transports.md` para envelope, autenticação e runner; consulte `knowledge/guides/sdk.md` somente quando SDK for candidato. Resolva `id`, `to`, `method`, `uri`, `type` e `resource`; respostas/capturas não são payloads de requisição prontos.

Prefira o caminho disponível e validado para aquele principal e operação. HTTP evita inicializar conexão persistente para chamadas isoladas; SDK pode simplificar séries de consultas; proxy usa a sessão do Portal. Acesso a bot, usuário do Portal e contrato não são equivalentes. Para proxy, complemente com `blip-plugins`; para sessão/rede nova, `blip-websocket`.

`scripts/blip_command.py` prepara por padrão, com `--execute` e `--allow-write` quando aplicáveis. Seu conjunto de operações é limitado; não adicionar uma URI à lista de permitidas sem confirmar efeito e alvo. Para recurso fora do runner, prepare helper específico no escopo do pedido ou use a superfície já validada.

HTTP 200 com `status: failure` é falha. Confira ID, identidade da resposta e código LIME antes de consumir `resource`. SDK que oculta o envelope ou repete mutações exige sender adequado ou outro transporte. Paginação deve seguir o endpoint e possuir condição de parada; não inferir completude pelo primeiro lote.

Diagnostique separadamente rede, autenticação, autorização, recurso ausente, payload e limite. Erro 67 nem sempre significa lista vazia. Preserve o envelope sanitizado e evidência de efeito; os controles comuns de backup, escopo e retry estão em `AGENTS.md` e no procedimento comum.

Para administrar pela biblioteca do `bbuilder`, prefira chamar o SDK para Blip diretamente. Quando for preciso consultar o Portal para descoberta, extraia o envelope e confirme a execução pelo SDK. A listagem usa a conta de usuário, e a operação no bot pode usar a chave existente recebida no detalhe da aplicação, só em memória. Para SET, controle a tentativa no transporte, pois o `HttpSender` pode repetir certas falhas, e reconcilie com GET. Ver `knowledge/guides/sdk.md`.

## URI no componente de commands do Builder (provided, 2026-10-05)

O usuário informou erro no editor/runtime quando `ProcessCommand.settings.uri` é **100% uma variável**, por exemplo `{{humanTicketQuery@uri}}`. Manter o caminho literal e interpolar somente trechos/parâmetros: `/tickets?$take={{humanTicketQuery@take}}&$filter={{humanTicketQuery@filter}}`. O script prepara o filtro/quantidade, não a URI inteira. Valores devem ter o encoding exigido pelo endpoint. Não transferir automaticamente a flexibilidade do campo URI de `ProcessHttp` ao componente `ProcessCommand`.

Registrar isso como padrão e limitação **fornecidos pelo usuário**, com screenshot do campo inválido; ainda não é ensaio remoto reproduzido pelo agente nem restrição universal de todos os transportes LIME.
