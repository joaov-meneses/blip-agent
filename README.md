# Blip Agent

Base reutilizável para analisar, construir e operar chatbots na Blip com Codex. Inclui 15 skills, perfis de trabalho, guias de operação, exemplos de Builder e ferramentas para analisar fluxos, pesquisar referências e preparar comandos LIME.

## Começar

Abra a pasta do repositório no Codex. O agente usa [AGENTS.md](AGENTS.md) e o [índice por tarefa](knowledge/INDEX.md) para escolher o procedimento. Inclua no pedido o contrato, o bot e a operação desejada quando o trabalho envolver uma conta.

    python -m pip install -r requirements.txt
    python scripts/reindex_knowledge.py
    python scripts/resolve_task.py "Analisar um fluxo Builder com subfluxos" --limit 3
    python scripts/search_knowledge.py "WhatsApp Flow" --limit 6

## Validar um fluxo e preparar um comando

    python scripts/check_flow.py examples/flows/demo-builder.json
    python scripts/flow_tools.py inspect examples/flows/demo-builder.json
    python scripts/analytics_catalog.py --tab overview --contains active-messages --schemas
    python scripts/blip_command.py examples/commands/list-buckets.json --profile demo-read
    python -X utf8 -m unittest discover -s tests -v

O fluxo é sintético. A demonstração do runner usa dry-run. Para uma execução autorizada, copie [environments.example.json](config/environments.example.json) para **config/environments.json** e configure o contrato, o bot e a variável de ambiente da credencial. Confira os limites do runner e os casos que exigem SDK, proxy ou Portal no [guia de transportes](knowledge/guides/transports.md).

## Estrutura

| Caminho | Conteúdo |
|---|---|
| **.agents/skills/** | Skills de Builder, Scripts 2.0, Figma, Router, Portal, Analytics, Desk, WhatsApp, publicação, transporte, buckets, plugins, WebSocket, IA e descoberta |
| **agents/** | Perfis de trabalho para o mesmo agente |
| **knowledge/** | Guias, catálogo de operações, esquemas e referências à documentação oficial |
| **examples/** | Exemplos de comandos, scripts, tracking e fluxo sintético |
| **scripts/** e **tests/** | Ferramentas auxiliares e validações offline |

Guarde exports de clientes, capturas e respostas em **.local/**. O [.gitignore](.gitignore) cobre essa pasta, ambientes reais, coleções Postman, índices gerados e arquivos comuns de credenciais. Registre os limites da evidência conforme o [estado da base](knowledge/STATUS.md).
