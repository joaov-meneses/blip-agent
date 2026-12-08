---
name: blip-publish
description: Publicar, versionar e reverter fluxos Blip Builder, verificando runtime, documentos e histórico e distinguindo subfluxos e WhatsApp Flows.
---

# Publicação Builder

Leia `knowledge/guides/publication.md` e selecione o procedimento correspondente a Builder, clone de runtime, subfluxo interno ou WhatsApp Flow. Transporte usa `blip-commands`; a receita de publicação pertence a esta skill, independentemente de HTTP/SDK/Portal.

Prepare estado anterior, candidato e comparação dos documentos, conforme o procedimento comum. Publicação envolve editor publicado, configuração runtime e histórico. A escrita isolada de `builder_published_flow` não comprova ativação da máquina de estados.

Se houver subfluxos, aplicar `knowledge/guides/builder-subflow-integrity.md`: backup completo, verificação de cada implementação/configuração, bloqueio `--for-import` quando houver importação nativa e publicação das dependências novas/alteradas antes do pai. `edited-flow` salvo pela rota `/publish` não é evidência de interno publicado. Concluir pela comparação do novo histórico completo e documentos; registrar limites de runtime/conversa sem inventar validação.

Escolha a receita já comprovada para o caso. Quando um editor novo não tiver compilação por API validada, rascunho por API seguido de publicação pelo Portal é caminho utilizável. Continue a execução autorizada pelo mecanismo disponível; não force SDK nem escreva endpoints deduzidos.

Após a operação, releia runtime, documentos e detalhe/índice do histórico. Confirme bot e versão e execute jornada compatível com o escopo. Falha parcial ou timeout exige reconciliar cada etapa; não repetir a publicação inteira cegamente. Rollback exige republicar o estado correto e verificá-lo, não só restaurar um bucket de rascunho.

## Publicação via SDK com subfluxos
