---
name: blip-plugins
description: Analisar configurações e instalação de plugins Blip e projetar extensões iframe com IframeMessageProxy e escopos de comandos.
---

# Plugins e iframe

Leia `knowledge/guides/plugins.md`. Para escolher proxy, HTTP ou SDK direto, siga `knowledge/guides/operation-workflow.md`; particularidades de `PluginSender` estão em `knowledge/guides/sdk.md`. Há três mecanismos distintos: configuração legada do Portal, instalação de plugin no contrato e comunicação de uma extensão já carregada via proxy. Não misturar seus envelopes.

Uma extensão pode usar proxy na listagem e chave HTTP no restante. Verifique essa dependência no código antes de prometer funcionamento sem chave. Obter detalhe com `accessKey` não equivale a gerar/renovar uma chave. Consulte permissões do próprio usuário sem exigir a consulta geral de permissões do bot, que falhou com 66 na amostra não admin. Não apresente receita proposta de proxy como validada na extensão até ensaio real.

Na collection, `pm-222` e `pm-224` operam `lime://postmaster@portal.blip.ai/configuration`; `pm-214` usa `postmaster@plugins.blip.ai` com `/tenants/{tenant}/plugins/{id}/install`. Não assumir que compartilham credencial nem executar instalação para apenas descobrir comportamento.

Ao implementar uma extensão, consultar os projetos oficiais `takenet/blip-plugin-sample` e `takenet/iframe-message-proxy`. `SendCommand` recebe `command`, `destination` e `timeout`; as opções documentadas de destino são `BlipService` e `MessagingHubService`. Validar suporte atual por operação e por perfil antes de disponibilizar escrita.

Use o contexto e permissões fornecidos pelo Portal. Não inserir a chave de bot em JavaScript entregue ao navegador e não presumir que iframe pode ler o WebSocket ou DOM do pai. Em implementação própria de postMessage, validar origem e remetente; timeout do proxy não prova que a operação não ocorreu.

Antes de substituir configuração existente, backup e merge preservando extensões atuais. Ao terminar, verificar carregamento e permissões, sem expandir acessos só para solucionar um erro.
