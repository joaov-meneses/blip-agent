# Transportes e autenticação

Para decidir o caminho, siga `operation-workflow.md`. Para SDK direto, autenticação usuário/bot, delegação e controles dos senders, leia `sdk.md`. Este guia guarda a evidência de transporte; as skills de domínio definem o efeito e a verificação da operação.

| Superfície | Identidade | O que usar como evidência |
|---|---|---|
| HTTP do contrato `/commands` | Chave de um bot | Endpoint nas informações de conexão + resposta correlacionada com identidade esperada |
| SDK/WebSocket de bot | Identificador e credencial do bot | Documentação do SDK e sessão negociada |
| WebSocket do Portal | Sessão autenticada e contexto selecionado | Handshake/frames capturados + operação/resultado; não presumir equivalência à chave do bot |
| Extensão iframe | Contexto e permissões mediados pelo Portal | `IframeMessageProxy` e resposta do `SendCommand` |

Um envelope descreve a operação; o transporte o leva ao servidor. O acesso depende também do principal, do destinatário, do bot e de escopos. Não concluir “qualquer command funciona com a key do roteador”. Acesso aos recursos do roteador não implica acesso a todos os sub-bots.

Na sessão observada, os sockets Blip negociaram `scheme: external`, `issuer: azure.blip.ai`; os tokens não estão neste guia. Conexões com a mesma URL são sessões distintas e devem ter IDs separados. Foram observados `wss://ws.blip.ai/`, o socket do contrato e um socket Appcues, cuja telemetria não é command LIME.

### Comparação de permissões executada

| Leitura no laboratório | Chave HTTP do bot | Evidência Portal |
|---|---|---|
| `/buckets` e buckets de fluxo/configuração/ações publicados e histórico | success | Leituras/gravações correlacionadas capturadas |
| `lime://builder.hosting@msging.net/configuration`, para `postmaster@configurations.msging.net` | success | Mesma leitura observada no carregamento |

HTTP documentado: `POST https://{contract_id}.http.msging.net/commands`, `Content-Type: application/json`, `Authorization: Key {token}`. Resposta HTTP 200 precisa ser inspecionada: `status: failure` representa falha LIME. Use IDs únicos e compare com a resposta. O endpoint do laboratório foi observado em Configurações > Informações de conexão.

```json
{
  "id": "UUID-NOVO",
  "to": "postmaster@msging.net",
  "method": "get",
  "uri": "/buckets"
}
```

## Runner local

Prepare uma leitura local com o exemplo de configuração incluído:

    python scripts/blip_command.py examples/commands/list-buckets.json --profile demo-read

Para executar em uma conta autorizada, copie o arquivo **config/environments.example.json** para **config/environments.json**. Edite o ID técnico do contrato e do bot e configure a variável de ambiente que o campo **key_env** identifica. O perfil **read-only** limita o runner às leituras catalogadas. Reserve **lab-write** para um laboratório autorizado. O runner limita essas gravações a buckets de laboratório e ao rascunho do Builder, com backup prévio.

O runner é propositalmente limitado: lê famílias de recursos catalogadas e grava somente buckets de laboratório existentes/rascunho do Builder. Não é uma implementação completa da API. `--allow-write` habilita execução tecnicamente; o agente ainda precisa observar o escopo do usuário. Preflight ou backup ausentes interrompem a escrita. O resultado marca `effect_verified: false`: fazer uma leitura independente para validar o efeito.

Em `401/403`, não trocar de chave aleatoriamente. Verificar principal, contrato e permissão da operação. Depois de timeout de mutação, reconciliar estado. Para paginação, usar os parâmetros suportados pelo recurso, distinguir `total` de quantidade retornada e impor um limite de segurança contra loops.

Fontes: [HTTP](https://docs.blip.ai/#http), [Sending commands](https://docs.blip.ai/#5-sending-commands), [SDK JavaScript](https://docs.blip.ai/#using-sdk-javascript). O snapshot local preserva exemplos e notas completas.
