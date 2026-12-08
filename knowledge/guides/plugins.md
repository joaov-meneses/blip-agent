# Plugins, Portal e futura extensão

## Mecanismos encontrados

| Mecanismo | Origem | Evidência |
|---|---|---|
| `/tenants/{tenant}/plugins/{id}/install` → `postmaster@plugins.blip.ai` | Collection `pm-214` | Exemplo fornecido; não instalar fora do tenant autorizado |
| `SendCommand` pelo proxy iframe | Repositório oficial | Interface documentada, ainda sem teste nesta sessão |

O exemplo oficial de plugin apresenta `SendCommand` com `command`, `destination` (`BlipService` ou `MessagingHubService`) e `timeout`. Também documenta obtenção da aplicação, consulta de permissões, idioma e mudanças de interface. Fonte: [takenet/blip-plugin-sample](https://github.com/takenet/blip-plugin-sample).

O [Iframe Message Proxy](https://github.com/takenet/iframe-message-proxy) correlaciona mensagens entre iframe e pai. A extensão deve pedir operações ao Portal usando o contrato de mensagens. Estar em iframe não concede acesso direto ao WebSocket do pai nem amplia os privilégios do usuário autenticado.

### Comparar e cadastrar por bot via SDK

Exemplo conceitual documentado, **não testado no Portal atual**:

```javascript
import { IframeMessageProxy } from 'iframe-message-proxy';
IframeMessageProxy.listen();
const reply = await IframeMessageProxy.sendMessage({
  action: 'SendCommand',
  content: {
    destination: 'MessagingHubService',
    timeout: 10000,
    command: {
      id: crypto.randomUUID(),
      to: 'postmaster@msging.net',
      method: 'get',
      uri: '/buckets'
    }
  }
});
```

## Desenho proposto para uma futura extensão

Quando implementar comunicação manual, validar `origin`, `source`, ID e formato. A implementação e versão do pacote precisam ser revisadas antes de depender dessas garantias. Timeout local não comprova cancelamento no servidor. Para operação administrativa, validar o principal efetivo e o `destination`; não escolher pelo nome do domínio apenas.

Não foi criada nem instalada uma extensão nesta etapa. Este documento fornece a arquitetura e as interfaces encontradas para um projeto futuro, conforme a intenção do usuário.
