---
name: blip-router
description: Inspecionar e configurar routers, serviços e redirecionamentos Blip, incluindo vínculos, clonagem, contexto compartilhado e identidades de túnel.
---

# Routers e serviços

Resolva contrato, ID técnico do router, nome do serviço e ID do Builder filho separadamente. Liste vínculos pela configuração do router; uma listagem de aplicações do contrato não é sua topologia. Para permissões/listagem, consulte `knowledge/guides/portal-permissions.md`.

Escolha HTTP/SDK/proxy com `blip-commands`. No SDK inspecionado, a alternativa de descoberta é configuração caller; precisa de validação no principal/alvo. Leitura da topologia não concede acesso ao conteúdo dos filhos.

Em Redirect, use o nome de serviço real e contexto necessário no destino. Não apontar `$defaultOutput.stateId` para ID de outro bot. Identidades de canal, túnel e bot são distintas; confirme o proprietário do histórico/contexto.

Padrão fornecido em 2026-10-06: separar preparo e validação do destino em um bloco anterior. O bloco que transfere para outro fluxo contém somente a ação `Redirect`, sem mensagem, input, scripts ou `$conditionOutputs`. A ação não precisa repetir a condição validada antes. Preservar endereço/contexto e a saída padrão nativa do Builder para retorno do serviço; saída padrão não é uma condição de decisão. Tracking e persistência anteriores à transferência ficam no bloco de preparo.

Padrão fornecido pelo usuário em 2026-10-05: centralizar configurações dos filhos nos **recursos do roteador**, agrupando valores relacionados em documentos JSON (`flows`, APIs, atendimento e ofertas). Um manifesto local de recursos não equivale a instalação desses recursos no Portal. Confirmar a leitura do recurso pelo contexto real do roteador antes de ativar. Em scripts, receber `resource.nome` e fazer parse interno; não passar `resource.nome@campo` em `inputVariables`. Distinguir o nome do recurso JSON de suas propriedades: `resource.redirect@ath`, quando usado em interpolação, representa a propriedade `ath` do recurso `redirect`, não uma chave literal chamada `redirect@ath`.

Verifique entrada, transferência, retorno, variáveis compartilhadas, Desk e ausência de vínculos indevidos. Para recursos ainda não mapeados, siga investigação da operação atual, sem inferir endpoints ou permissões pela configuração de outro contrato.

## Diagnóstico de estado via roteador
