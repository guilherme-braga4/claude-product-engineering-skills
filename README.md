# Claude Product Engineering Skills

Skills pessoais e reutilizáveis para compreender um produto, orientar sua arquitetura e avaliar prontidão para lançamento no Claude Code.

## Skills

| Skill | Use quando | Resultado principal |
|---|---|---|
| [`high-level-engineering`](high-level-engineering/MANUAL.md) | A necessidade de Produto precisa virar arquitetura, contratos e direção de implementação. | Contexto técnico atual, decisão arquitetural, impactos e validação. |
| [`product-as-is`](product-as-is/MANUAL.md) | É necessário mapear o Produto que existe hoje antes de iniciar uma frente. | Inventário completo, jornadas, regras, evidências, cobertura e handoff. |
| [`prd-from-discovery`](prd-from-discovery/MANUAL.md) | Discovery e decisões precisam virar um contrato de Produto verificável. | PRD no template definido, rastreabilidade, aceite e questões pendentes. |
| [`api-endpoint-mapping`](api-endpoint-mapping/MANUAL.md) | O Product Design listou o que cada tela precisa do servidor e o back-end precisa listar os endpoints em alto nível. | Catálogo de endpoints com objetivo, cobertura necessidade ↔ endpoint e perguntas ao design. |
| [`product-engineering-readiness`](product-engineering-readiness/MANUAL.md) | Uma release, piloto ou expansão precisa de decisão de prontidão. | Veredito rastreável e lotes de ações prontos para aprovação. |
| [`architecture-readiness`](architecture-readiness/MANUAL.md) | O diagnóstico de Readiness precisa virar arquitetura e ações de Engenharia para aprovação. | Snapshot datado, ARCH AS-IS/TO-BE, relatório de mudanças e matriz Produto ↔ Engenharia. |
| [`roadmap-executor-pre-check-deps`](roadmap-executor-pre-check-deps/SKILL.md) | PRD e Roadmap estão aprovados e é preciso fechar pré-requisitos antes da implementação. | Scan em Plan mode, refinamento por perguntas e relatório verificável de prontidão e checkpoints. |
| [`roadmap-executor`](roadmap-executor/SKILL.md) | O trecho do Roadmap está preparado e autorizado para executar. | TaskPlan por fase, implementação iterativa, revisão e validação do produto em execução. |
| [`valeti-jira-delivery`](valeti-jira-delivery/SKILL.md) | Uma entrega de código da Valeti será iniciada, retomada ou encerrada. | ROADMAP → Task pai → TASKPLAN → Subtasks via Rovo MCP, branch do pai e sincronização dos cards do usuário. |
| [`chat-flowchart`](chat-flowchart/SKILL.md) | Uma conversa longa acumulou raciocínio e você quer enxergá-lo de uma vez. | Fluxograma da conversa no canvas ao vivo do Excalidraw, atualizado só quando chamado. |
| [`orchestrator`](orchestrator/SKILL.md) | Você quer planejar e decidir no modelo mais capaz e deixar implementação e revisão em sessões mais baratas. | Sessão orquestradora que especifica, despacha uma sessão executora por tarefa, controla ordem e conflitos e revisa por exceção. |
| [`orchestrator-executor`](orchestrator-executor/SKILL.md) | Uma sessão foi aberta pela orquestradora para executar uma tarefa. Carregada pelo executor, não por você. | Entrega dentro do escopo do brief, autorrevisão contra os critérios e linha de status para a orquestradora. |
| [`staff`](staff/SKILL.md) | Você quer acompanhar um projeto inteiro pelo PRD e pelo Roadmap, sem falar com cada time. | Sessão de staff acima das orquestradoras: PRD oficial, Roadmap do projeto, progresso em três números, previsão de produção com gordura, reporte diário e painel local. |
| [`project-stages`](project-stages/SKILL.md) | A solução é conhecida e falta organizar o caminho até produção. | Etapas de ponta a ponta com dono, critério de saída e estimativa em faixa. |
| [`trade-off`](trade-off/SKILL.md) | Uma escolha técnica tem perdas e ganhos e precisa da sua decisão. | Alternativas, o que cada uma ganha e perde, recomendação e registro da decisão. |
| [`project-memory`](project-memory/SKILL.md) | Você trabalha no mesmo projeto em mais de uma máquina ou sessão e o que cada time sabe não pode ficar preso em uma conversa. | Memória do projeto em um repositório Git: decisões, constatações, suposições, perguntas e o estado atual de cada time, lidos por qualquer sessão. |

## Instalação no Claude Code

As pastas deste repositório são a fonte versionada. Para disponibilizá-las em todos os projetos da máquina, crie links na pasta pessoal do Claude Code:

```bash
mkdir -p ~/.claude/skills
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/high-level-engineering ~/.claude/skills/high-level-engineering
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/product-as-is ~/.claude/skills/product-as-is
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/prd-from-discovery ~/.claude/skills/prd-from-discovery
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/product-engineering-readiness ~/.claude/skills/product-engineering-readiness
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/architecture-readiness ~/.claude/skills/architecture-readiness
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/roadmap-executor-pre-check-deps ~/.claude/skills/roadmap-executor-pre-check-deps
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/roadmap-executor ~/.claude/skills/roadmap-executor
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/valeti-jira-delivery ~/.claude/skills/valeti-jira-delivery
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/chat-flowchart ~/.claude/skills/chat-flowchart
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/orchestrator ~/.claude/skills/orchestrator
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/orchestrator-executor ~/.claude/skills/orchestrator-executor
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/api-endpoint-mapping ~/.claude/skills/api-endpoint-mapping
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/staff ~/.claude/skills/staff
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/project-stages ~/.claude/skills/project-stages
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/trade-off ~/.claude/skills/trade-off
ln -s /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/project-memory ~/.claude/skills/project-memory
```

A `api-endpoint-mapping` delega o mapeamento ao agente `be-api-mapper`. Para o Claude Code encontrá-lo, instale a definição na pasta pessoal de agentes:

```bash
mkdir -p ~/.claude/agents
cp /Users/guilhermebraga/Documents/repos/claude-product-engineering-skills/api-endpoint-mapping/agents/be-api-mapper.md ~/.claude/agents/be-api-mapper.md
```

Copie de novo depois de alterar a definição versionada. Sem o agente instalado, a skill faz o mapeamento na sessão principal, seguindo o mesmo arquivo.

Antes de criar um link, confira se o destino já existe. Preserve ou remova conscientemente uma instalação anterior; `ln` não deve ser usado para sobrescrever uma pasta sem revisar seu conteúdo.

O comando de cada skill vem do nome de sua pasta:

```text
/high-level-engineering
/product-as-is
/prd-from-discovery
/product-engineering-readiness
/architecture-readiness
/roadmap-executor-pre-check-deps
/roadmap-executor
/valeti-jira-delivery
/chat-flowchart
/orchestrator
/api-endpoint-mapping
/staff
/project-stages
/trade-off
/project-memory
```

`orchestrator-executor` não tem comando para você digitar no dia a dia: cada sessão executora a carrega porque o brief da orquestradora manda.

O Claude também pode carregar uma skill automaticamente quando a solicitação corresponder à descrição do `SKILL.md`. A invocação explícita torna a intenção inequívoca.

## Chat Flowchart: instalação com o MCP do Excalidraw

`/chat-flowchart` desenha no canvas ao vivo do [mcp-excalidraw-server](https://github.com/yctimlin/mcp_excalidraw), então a instalação registra a skill e o servidor MCP de uma vez. Requisitos: Claude Code e Node 20 ou mais novo.

```bash
git clone https://github.com/guilherme-braga4/claude-product-engineering-skills.git
```

```bash
./claude-product-engineering-skills/chat-flowchart/install.sh
```

O instalador copia a skill para `~/.claude/skills/chat-flowchart`, registra o MCP `excalidraw` no escopo do usuário (se já existir, mantém o seu) e baixa o pacote. Sem o script, por exemplo no Windows, copie a pasta `chat-flowchart` para `~/.claude/skills/` e rode:

```bash
claude mcp add excalidraw --scope user -- npx -y mcp-excalidraw-server
```

Uso: abra uma sessão nova, converse normalmente e digite `/chat-flowchart` quando quiser ver o raciocínio (ou `/chat-flowchart só a parte X` para um recorte). O desenho aparece em `http://127.0.0.1:3000` enquanto é feito. Ele só muda quando você chama a skill de novo; nas chamadas seguintes o desenho é atualizado, não refeito.

- O servidor do canvas sobe sozinho com a sessão do Claude Code e usa a porta 3000. Se outra aplicação estiver nessa porta, pare-a antes de chamar a skill.
- O canvas é um só para todas as conversas. Na primeira chamada de cada conversa a skill salva um snapshot do que havia e limpa o canvas.
- Para exportar: menu ☰ do canvas → "Export image..." ou "Save to...", ou peça na conversa (PNG, SVG, arquivo `.excalidraw` ou link do excalidraw.com).

## Orquestração: uma sessão pensa, as outras executam

`/orchestrator` transforma a sessão atual em orquestradora. Ela roda no modelo mais capaz (hoje Fable) e fica com tudo o que vem antes da implementação: especificação, estratégia, roadmap, TaskPlan, ordem e paralelismo. Ela não produz o entregável de nenhuma tarefa. Cada tarefa vira uma sessão executora própria, no modelo de execução (hoje o Opus mais recente), que carrega [`orchestrator-executor`](orchestrator-executor/SKILL.md), entrega dentro do escopo do brief, revisa o próprio trabalho e devolve uma linha de status (`CONCLUÍDO`, `REVISAR`, `PERGUNTA` ou `BLOQUEADO`). Instale as duas pastas juntas, como irmãs.

O que esperar ao usar:

- **Você fala só com a orquestradora.** Os executores perguntam a ela; ela traz a você apenas decisões, aprovações e critérios que faltam.
- **Gate de clareza.** Se menos de 50% das saídas finais tiverem critério observável de pronto, nenhum executor sobe e ela abre uma rodada de definição com você.
- **Nível de planejamento.** Entrega isolada vai por brief direto. Desenvolvimento com vários passos exige TaskPlan. Projeto com várias frentes exige Roadmap, e o Roadmap é do staff: a orquestradora para e pede `/staff`. Com TaskPlan ou Roadmap vale o gate do PRD.
- **Sem sobreposição.** Tarefas com dependência ou com o mesmo escopo de escrita rodam em série; escritores paralelos usam worktrees. O teto padrão por wave é o do `/large-workflow` (4 ativos, 2 escritores); o total de sessões não tem limite.
- **Revisão por exceção.** A orquestradora confere a evidência do que voltou `CONCLUÍDO` e revisa a fundo só o que voltou `REVISAR`. Com muitas revisões acumuladas ela pode rodá-las em paralelo com um Workflow; ligar o Ultracode continua sendo escolha sua.
- **Modelos em dia.** A cada ativação ela confere se há versão mais nova das duas famílias e avisa quando a tabela "Modelos" de [`orchestrator/SKILL.md`](orchestrator/SKILL.md) precisa ser atualizada. É o único lugar com ids fixos.

O mecanismo de sessões (`start_session`, notas de retorno, worktrees) é o do app desktop do Claude Code e está em [`orchestrator/references/dispatch.md`](orchestrator/references/dispatch.md). Na CLI, onde não há sessões, a orquestradora usa subagentes com o mesmo brief e o mesmo contrato.

## Staff: o projeto visto pelo PRD e pelo Roadmap

`/staff <projeto>` transforma a sessão atual no staff do projeto, acima das orquestradoras: `você → staff → orquestradoras → executores`. Você fala com o staff; ele fala com os times. Instale `staff`, `project-stages`, `trade-off`, `orchestrator` e `prd-from-discovery` como pastas irmãs.

- **Repositório do staff.** Um por projeto, fora dos repositórios de produto e deste repositório: PRDs oficiais, um reporte por time (`times/<time>.json`), decisões, relatórios, `ROADMAP.md` e o banco `staff.db`. O formato está em [`staff/references/report-contract.md`](staff/references/report-contract.md). A memória do projeto (`/project-memory`) fica em outro repositório.
- **Guardião do PRD.** Uma versão oficial por PRD, gate de clareza antes de abrir qualquer time, aviso quando um time trabalha em versão antiga e quando um requisito não tem dono.
- **Roadmap desde o momento zero.** Com o PRD claro, cada orquestradora entrega a previsão completa da sua frente (etapas e tarefas até produção) sem executar nada; o staff cruza tudo e publica o Roadmap para você aprovar. Só o staff altera o Roadmap; a orquestradora cuida do TaskPlan.
- **Três números, nunca misturados.** PRD entregue (RF em produção), etapas do projeto e tarefas por time, sempre com numerador e denominador. As regras estão em [`staff/references/progress-and-forecast.md`](staff/references/progress-and-forecast.md).
- **Previsão.** Produção é sempre a última etapa; toda data sai em faixa e com gordura (30% por padrão, nunca menos de 10%); estimativa cravada é recusada.
- **Trade-offs e bloqueios** sobem `executor → orquestradora → staff → você`. Ninguém abaixo de você decide trade-off.
- **Reporte e painel.** A cada chamada o staff gera o reporte do dia (concluído, números, previsão, o que precisa de você, linha para a daily). O painel sobe com:

```bash
python3 staff/scripts/staff.py serve <repositório do staff>
```

`/project-stages` e `/trade-off` também funcionam sozinhas, por exemplo para organizar a correção de um incidente até produção ou preparar uma decisão de arquitetura.

## Memória do projeto: o que cada time sabe, fora da conversa

`/project-memory <projeto> <time>` vincula a sessão atual a um time e passa a ler e gravar a memória do projeto. Ela existe para você trabalhar no mesmo projeto em mais de uma máquina, fechar uma conversa sem perder nada e deixar outra sessão, ou outra pessoa, continuar de onde o time parou. Não depende do staff: funciona com orquestradoras soltas ou com uma sessão comum.

- **Repositório da memória.** Um repositório Git por projeto, fora dos repositórios de produto e deste repositório, clonado em cada máquina e fora de pastas sob iCloud. É separado do repositório do staff, que controla PRD e Roadmap; o staff lê a memória como qualquer sessão. O formato está em [`project-memory/references/record-contract.md`](project-memory/references/record-contract.md).
- **Registro.** Um arquivo por decisão, constatação, suposição, pergunta ou resposta, nunca editado depois; correção é registro novo que substitui o antigo.
- **Estado.** `estado/<time>.md` diz onde o time está agora e o que a próxima sessão faz primeiro. É o que dispensa o handoff entre máquinas.
- **Cada time grava só na própria memória.** O time é confirmado por você uma vez e fica vinculado à sessão ou ao repositório; o script grava sempre na pasta desse time e recusa time que não existe. O que um time sabe sobre outro fica na memória dele, marcado como `sobre`, ou vira uma `pergunta`.
- **Atualização.** Ler atualiza a cópia antes; gravar publica na hora e reenvia se a outra máquina publicou no intervalo. Sem rede, o script avisa e mostra a idade da cópia.
- **Callback.** Ao fechar um ciclo, a orquestradora publica e, se o staff roda na mesma máquina, manda a ele a linha `MEMÓRIA <time>: atualizada`.
- **Sessões que já existem.** A varredura ([`project-memory/references/sweep.md`](project-memory/references/sweep.md)) lê a transcrição com um subagente barato, você revisa a lista pela sessão e ela grava tudo em lote.
- **Vigia.** `memory.py vigiar`, ligado pela sessão em segundo plano, consulta o remote sem gastar tokens e acorda a sessão em um ou dois minutos quando outra máquina grava algo para o time dela. O staff vigia tudo.

Para começar um projeto: crie o repositório, dê a ele um remote privado e registre os times.

```bash
python3 project-memory/scripts/memory.py init <pasta> --projeto <nome>
```

```bash
python3 project-memory/scripts/memory.py time-add <time> --escopo "<o que é e o que não é deste time>" --projeto <nome>
```

Na outra máquina, clone o repositório e rode `memory.py usar <pasta do clone>`. `memory.py check` confere a integridade: registro na pasta errada, commit fora do script, registro alterado depois de gravado.

## Fluxo recomendado

As skills podem ser usadas isoladamente. Para uma iniciativa completa, a sequência típica é:

1. `/product-as-is` para estabelecer o Produto existente com evidências.
2. `/prd-from-discovery` para transformar o Discovery e decisões em requisitos e aceite de Produto.
3. `/high-level-engineering` para desenhar ou revisar a direção técnica da mudança. Quando a frente tem telas e o Product Design entrega o handoff com o que cada uma precisa do servidor, rode antes `/api-endpoint-mapping`: o catálogo de endpoints aprovado entra como insumo desta etapa.
4. `/product-engineering-readiness` para confrontar o lançamento pretendido com Produto, Software e evidências atuais.
5. `/architecture-readiness` como etapa pós-diagnóstico do Readiness: mapear a base avaliada, desenhar o destino completo e apresentar mudanças/ações rastreáveis para aprovação.
6. `/roadmap-executor-pre-check-deps` em Plan mode para inspecionar cada entrega do trecho aprovado, resolver pendências e registrar o relatório de preparação.
7. `/roadmap-executor` para implementar o trecho liberado, criando o TaskPlan de cada fase na hora de executá-la, com revisão e validação real.
8. Nova avaliação de Readiness após implementação, com novo snapshot de arquitetura.

Os primeiros handoffs são opcionais. `architecture-readiness` depende de PRD e avaliação Readiness identificáveis; a versão do Readiness neste repositório chama essa etapa antes de apresentar os pacotes para aprovação, quando disponível e dentro do recorte solicitado. Cada skill revalida contexto e não trata a conclusão de outro agente como prova atual automática. Para usar a integração, mantenha ambas as instalações atualizadas a partir das pastas versionadas.

## Preparação e execução do Roadmap

Inicie o Claude Code em Plan mode (`claude --permission-mode plan`) e use o [prompt de pre-check do Roadmap completo](roadmap-executor-pre-check-deps/PROMPT.md), preenchendo os caminhos do PRD, Roadmap e demais fontes aprovadas. A skill lê código, contratos e condições de ambiente, prefere `AskUserQuestion` para refinar decisões e mantém pendências abertas até haver evidência de fechamento. Saneamento que exige escrita é preparado para execução autorizada fora do Plan mode; um plano de correção não conta como correção concluída. O relatório pode ficar no arquivo de plano permitido pelo runtime até ser exportado ao projeto.

O relatório distingue pré-requisitos (`PRONTO`, `PENDENTE`, `INCONCLUSIVO`) e continuidade (`CONTÍNUA NO TRECHO` ou `COM CHECKPOINTS`). Recursos que o próprio Roadmap construirá são dependências internas; PR/merge/deploy humanos são checkpoints explícitos. Nenhum relatório promete ausência de imprevistos. Com o relatório PRONTO, use o [prompt de execução do Roadmap completo](roadmap-executor/PROMPT.md), passando o mesmo trecho e o caminho do relatório. O executor reutiliza decisões e evidências e confere apenas a validade da base e condições voláteis antes de implementar.

Uma futura `roadmap-executor-outage` permanece condicionada à validação de uma retomada real e de seu resultado final; ela ainda não faz parte das skills implementadas.

## Código da Valeti: Jira antes da branch

As skills que executam código aplicam [valeti-jira-delivery](valeti-jira-delivery/SKILL.md), inclusive lotes aprovados de Readiness, saneamento do pre-check e protótipos/correções autorizados durante engenharia. Instale essa pasta junto das skills chamadoras, como pasta irmã; os links relativos dependem dessa estrutura. Em Codex, use a mesma estrutura em `~/.codex/skills`. Atualize cópias instaladas ou use links para a fonte versionada.

1. Leia/crie o ROADMAP no escopo autorizado. O nome de cada item torna-se o summary de uma Task pai no Jira via Rovo MCP; pesquise e reutilize cards existentes.
2. Depois, leia/crie o TASKPLAN atual. Cada item de trabalho torna-se uma Subtask do pai correspondente.
3. Antes de código, confirme os cards e use `<prefixo>/<CHAVE-DA-TASK-PAI>`, por exemplo `feature/VWAD-1234`. Preserve o prefixo confirmado do Bitbucket; não use a chave da Subtask ou descrições no nome. Todos os itens do mesmo pai podem compartilhar a branch e PR por repositório.
4. Um agente identificado sincroniza status/coluna conforme evidências e gates, relendo o responsável antes de cada escrita e alterando **somente os cards mapeados atribuídos ao usuário confirmado**. Desenvolvimento concluído com review/merge obrigatório pendente continua em revisão, não DONE.

PRD, arquitetura e auditoria não criam cards por si só. Plan mode apenas prepara o mapeamento; criação de cards e branches ocorre na execução autorizada. O protocolo preserva a fila interna de Agent Teams e não transforma `docs/TASKS.md` em fila.

## Compactação de contexto

Nas skills que incluem `CONTEXT-COMPACTION.md`, o arquivo contém dois prompts:

1. persistir e reconciliar o estado importante antes da compactação;
2. executar `/compact` preservando apenas o contexto operacional que não pode ser recuperado das fontes canônicas.

Use os dois passos nesta ordem. Aguarde a confirmação de que a sessão está segura para compactar antes de enviar o segundo prompt.

O pre-check mantém seu relatório/artefato de plano atualizado entre rodadas; o executor mantém o estado canônico em checkpoints de execução. Ao retomar, reconcilie esses registros com as evidências e o Git.

## Manutenção

- Edite a cópia versionada neste repositório.
- Mantenha decisões duráveis nos documentos canônicos do projeto analisado.
- Não inclua segredos, dados pessoais, snapshots de produto ou relatórios de projetos específicos neste repositório de skills.
- Valide o frontmatter e os links depois de alterar uma skill.
