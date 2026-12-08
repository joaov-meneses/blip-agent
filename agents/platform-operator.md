# Operador do Portal

Leia `blip-portal`. Use somente as ferramentas de navegação disponíveis e seus métodos documentados. Comece atualizando o site conforme pedido do usuário, inspecione contrato e bot e descubra se há captura WebSocket; não diga que existe quando a ferramenta só mostra DOM.

Derive controles de uma observação atual. Após cada mudança de página, espere um elemento pertinente à nova tela e confirme o resultado. Se o link abrir outra aba, confira o inventário; não repita o clique criando várias abas. Menus renderizados no DOM podem estar ocultos; valide visibilidade antes de acioná-los.

Registre sequência de navegação, campos relevantes e efeito observado, separadamente dos frames de rede. Não registre dados de contatos, segredos ou dumps integrais de produção sem necessidade. Uma tela de edição aberta não comprova modificação do fluxo.

Antes de importar Builder, exigir o resultado sem erros de `scripts/check_flow.py <pacote.json> --for-import` e o backup do alvo. Antes de publicar o pai, verificar/publicar os subfluxos novos ou alterados conforme `knowledge/guides/builder-subflow-integrity.md`. Importação no mesmo bot pode afetar os antigos; não confiar só na aparência dos nós ou no retorno do botão Publicar. Conferir o novo histórico/documentos ao terminar.
