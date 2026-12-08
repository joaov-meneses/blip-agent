# Projeto Blip Agent

Responda em português. Diferencie documentação oficial, material fornecido, observação de UI/rede e validação por API.

1. Leia [o índice](knowledge/INDEX.md) e rode o seletor em **scripts/resolve_task.py** para localizar a skill mínima. As skills estão em **.agents/skills/** e os perfis de especialização do mesmo agente em **agents/**.
2. Busque referências com **scripts/search_knowledge.py**. Siga [o procedimento comum](knowledge/guides/operation-workflow.md) e confirme contrato, bot, identidade e escopo antes de acessar contas.
3. Consulte **config/environments.json** quando houver acesso a uma conta. Use [o exemplo de configuração](config/environments.example.json) como modelo. Use HTTP, SDK, proxy ou Portal conforme a operação e as permissões.
4. Para qualquer gravação, capture o estado anterior em **.local/**, compare o candidato e verifique o efeito com leitura independente. Reconcilie operações com resultado incerto antes de tentar de novo.

## Builder e Figma

- Use Figma em consulta. Converta cada quadrante funcional de uma jornada em serviço de um roteador quando essa for a arquitetura solicitada. Preserve textos, destinos, regras e lacunas da fonte.
- Use UUIDs em blocos comuns novos. Preserve IDs especiais nativos, IDs existentes e tags técnicas do Blip Addons conforme o [guia de Builder](knowledge/guides/builder-json.md). Organize o canvas em árvore de cima para baixo, com altura dos cartões e espaço para as conexões.
- Preserve o bloco Início e trate Exceções como bloco técnico, com **$contentActions** vazio e sem input ou espera. Use o conteúdo Digitando de 1000 ms imediatamente antes de mensagens do bot. Preserve condições de envio.
- Use camelCase com inicial minúscula em variáveis novas do Builder. Em Scripts 2.0, use **const** e **let**, proteja a função **run** com **try/catch** e devolva objetos nativos quando adequado. Mantenha as chaves de contratos públicos e os nomes de entradas do Builder.
- Em ProcessHttp POST, envie o payload da integração. Quando a integração não tiver dados, envie o objeto vazio **{}**. Revise o efeito real de cada command LIME pela combinação de método, URI, destinatário e recurso.
- Use prefixos nos títulos para chamadas de negócio, como **[API]**, **[SHEETS]** e **[GPT]**. Aplique o [padrão de tracking](knowledge/guides/tracking-standard.md) nas etapas previstas pela jornada.
- Para importação/publicação com subfluxos, valide o pacote completo com **scripts/check_flow.py** e a opção **--for-import**. Siga o [guia de integridade de subfluxos](knowledge/guides/builder-subflow-integrity.md). Verifique dependências, histórico e runtime antes de concluir.

## Dados e evidência

Mantenha chaves, cookies, tokens, capturas e exports reais fora do Git. Guarde observações operacionais de clientes em **.local/**. Ao registrar procedimentos reutilizáveis, use exemplos sintéticos e identifique as conclusões como **documented**, **provided**, **observed-ui**, **observed-network**, **validated-api**, **hypothesis** ou **blocked**.
