---
name: blip-websocket
description: Capturar quando disponível e analisar tráfego WebSocket Blip, correlacionando ações, conexões, envelopes e escopos de autenticação.
---

# WebSocket e engenharia de evidências

Quando disponível, iniciar captura de rede antes de F5, com persistência durante navegação. Registrar ação, horário, URL do socket, ID da conexão, direção, opcode e frame. Incluir HTTP correlacionado. Fazer uma ação por etapa e aguardar request/response; distinguir tráfego de fundo da ação.

Classificar sessão, command, message e notification. Correlacionar `id` no mesmo socket, não apenas `id` global. Registrar requests sem resposta e respostas sem request, sem inventar pares. O principal autenticado e permissões precisam de evidência; endereço do servidor não prova qual identidade iniciou a sessão.
