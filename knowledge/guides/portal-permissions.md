# Permissões: contrato, aplicação, iframe e chave

## Decisão por capacidade

Não use um único `isAdmin` para toda a extensão. Separe:

| Dimensão | Evidência a consultar | O que não implica |
|---|---|---|
| Papel no contrato | `GET /tenants/{tenantId}/users/{userIdentity}` → `resource.roleId` | Ser admin do contrato não concede automaticamente acesso a cada bot |
| Bot visível/acessível | Lista de aplicações → `hasPermission` | `true` não significa administrador do bot ou permissão para gerar chave |
| Operação no bot | `GET /applications/{botIdentity}/users/{userIdentity}/permissions` → `permissionId`, `actions` | Permissões próprias não equivalem a consultar/gerenciar permissões de todos |
| Credencial | Disponibilidade e validade efetivamente verificadas para o transporte pretendido | Campo `accessKey` preenchido não prova uso HTTP, criação/rotação ou acesso a outro bot |
| Contexto do proxy | Aplicação atual, conta do usuário e `destination` | O iframe não ganha acesso ao socket/DOM do pai nem amplia direitos |

## Listagem via Portal

```json
{
  "id": "<UUID-novo>",
  "to": "postmaster@portal.blip.ai",
  "method": "get",
  "uri": "/applications?tenantId=<tenantId>"
}
```

O schema observado é `application/vnd.lime.collection+json`, com `resource.total`, `itemType` e `items[]`. Cada aplicação contém `shortName`, `name`, `template`, `tenantId`, `hasPermission` e metadados. Não é uma lista de identidades em strings. `template: "master"` identifica os roteadores da amostra; preserve a identificação técnica independentemente do nome exibido.

## Integração iframe

O [exemplo oficial](https://github.com/takenet/blip-plugin-sample) documenta `GetApplication`, `HasPermissions`, `GetPermissionsObject` e `SendCommand` com `destination`. O projeto analisado usa actions em camelCase (`getApplication`, `sendCommand`) e `IframeMessageProxy`; preserve o contrato da biblioteca usada. Não converter automaticamente os títulos do README em strings de execução sem verificar a integração.

Receita de implementação **proposta**, com envelope de listagem observado no Portal, ainda sem ensaio desta combinação no iframe Create Templates:

```javascript
const application = await getCurrentApplication(); // wrapper local já remove response
const tenantId = application?.tenantId;
if (!tenantId) throw new Error('O Portal não informou o contrato atual.');
const response = await sendBlipCommand({
  id: crypto.randomUUID(),
  to: 'postmaster@portal.blip.ai',
  method: 'get',
  uri: `/applications?tenantId=${encodeURIComponent(tenantId)}`
}, { destination: 'BlipService', timeout: 30000 });
// Verificar status/reason antes de ler resource.items.
```

No projeto fornecido, `extractCurrentApplicationRouter` descarta `tenantId`: preservá-lo na modelagem é parte da correção proposta. Tratar separadamente falha de `getApplication`, falha da listagem e falha de resolução da chave; não apresentar todas como erro de conexão do roteador.

Quando a operação existir no proxy, é possível projetar um caminho que use a sessão do Portal sem entregar chave ao backend próprio. Isso exige validar aquela operação, destino e bot, especialmente para múltiplos destinos. Não basta trocar HTTP por WebSocket: o socket é transporte, a autorização continua sendo aplicada. A disponibilidade de `GetPermissionsObject` no README não prova seu retorno nesta extensão; consultar antes de implementar.

## Telefone WhatsApp conectado

```json
{
  "id": "<UUID-novo>",
  "to": "postmaster@configurations.msging.net",
  "method": "get",
  "uri": "lime://postmaster@wa.gw.msging.net/configuration"
}
```

Resposta `type: application/json`, com campos em `resource`:

```json
{
  "CountryCode": "<DDI>",
  "PhoneNumber": "<numero-nacional>",
  "PhoneNumberId": "<id-Meta>",
  "WhatsAppBusinessAccountId": "<WABA-id>",
  "BusinessId": "<business-id>",
  "IsChannelActive": "True",
  "IsCloudApiEnabled": "True"
}
```

Alternativa: `GET /configuration/gateways`, mesmo destino, retorna esses campos em `resource["postmaster@wa.gw.msging.net"]`. Na amostra, o número exibido no Portal coincide com **CountryCode + PhoneNumber**, não com `PhoneNumber` isolado. Os flags vieram como strings: `Boolean("False")` seria incorreto. `PhoneNumberId` e WABA são identificadores, não telefones. Não guardar certificado, chave ou configuração completa em logs/exemplos compartilhados; reter só os campos necessários.
