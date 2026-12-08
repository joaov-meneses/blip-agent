# Captura de rede por ação

## Formato de captura

Os arquivos abaixo descrevem o formato usado na investigação. Use uma captura autorizada, com os listeners ativos antes de navegar, e mantenha o perfil do navegador e os arquivos de sessão em área privada.

- `frames.jsonl`: conexão, página, URL sem query, direção, horário observado UTC, ordem monotônica e payload. Texto e binário são preservados, binário em Base64. `opcode` 1/2 é inferido do tipo retornado, não uma captura de pacotes do protocolo.
- `http.jsonl`: requisições/respostas de domínios Blip durante páginas no escopo, sem headers/cookies. Registra corpos JSON e corpos enviados; queries têm apenas nomes de parâmetros. Não é um HAR integral. Login/URLs de autenticação são excluídos; a autenticação LIME dentro de sockets continua presente no arquivo privado.
- `events.jsonl`: conexões, fechamentos, navegações, marcadores e avisos de cobertura. `status.json` acompanha contadores; `manifest.json` consolida ao parar. Downloads ficam na mesma pasta privada.
- Novas abas e iframes: o teste de integração verificou duas páginas, um iframe e três sockets. Workers podem exigir instrumentação adicional e são sinalizados. Handshake HTTP bruto, ping/pong, compressão e todos os alvos de workers **não estão garantidos**. Não usar “todos os sockets” sem ampliar e verificar essa cobertura.
- Payloads acima de 8 MiB ficam com tamanho/hash e marca de omissão. A ferramenta não altera, intercepta ou reproduz frames; ações normais do Portal podem enviar gravações, como manutenção de sessão e locks. Não confundir uma janela temporal de ação com prova de causalidade de todo tráfego de fundo.

Fontes de implementação: [Playwright — Network/WebSockets](https://playwright.dev/python/docs/network#websockets), [WebSocket events](https://playwright.dev/python/docs/api/class-websocket), [perfil persistente](https://playwright.dev/python/docs/api/class-browsertype#browser-type-launch-persistent-context).

## Limite histórico do navegador embutido

Verifique se a ferramenta de captura fornece eventos de rede e frames. Registre a lacuna de evidência quando a ferramenta só disponibilizar DOM, console ou screenshots.

## Procedimento quando houver DevTools/capturador compatível

1. Abrir Network antes de atualizar; preservar logs. Selecionar WS e manter também registro de HTTP.
2. Fazer F5. Identificar todas as conexões do Portal e seus destinos, sem assumir um único socket.
3. Marcar ação e horário; aguardar estabilização. Fazer uma operação por vez: listar aplicações, abrir roteador, listar serviços, abrir Builder, salvar, publicar ou ler plugin.
4. Capturar direção, timestamp, conexão, opcode, payload e request/response. Proteger frames de autenticação e dados de contatos no original local.
5. Exportar somente dados suportados pelo capturador. HAR padrão pode não conter mensagens; verificar `_webSocketMessages` antes de considerar a captura útil.
6. Rodar o importador e conferir lacunas. Manter originais em `.local/captures/`; não colocar tokens no catálogo.

Formato JSONL aceito (exemplo sintético):

```json
{"connection":"socket-A","url":"wss://host-observado","timestamp":"2026-09-21T00:00:00Z","direction":"out","opcode":1,"action":"listar buckets","data":{"id":"synthetic-1","method":"get","uri":"/buckets"}}
{"connection":"socket-A","url":"wss://host-observado","timestamp":"2026-09-21T00:00:01Z","direction":"in","opcode":1,"data":{"id":"synthetic-1","method":"get","status":"success","resource":{"items":[]}}}
```

## Registro esperado por operação

Anotar ação humana, contrato/bot, principal autenticado, URL observada, método/URI/destinatário, payload mínimo sanitizado, resposta, erros, efeito, fonte e status de validação. Autenticação pode ficar “não determinada”; não inventar classificação.

Para comparar chave do bot e sessão Portal, repetir somente a mesma leitura autorizada sobre o mesmo recurso e registrar cada resposta. Para publicação, seguir o experimento em `publication.md`. Para iframe, seguir `plugins.md`.
