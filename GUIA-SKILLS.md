# Guia rápido das skills

Consulta rápida para lembrar **para que serve cada skill e quando usá-la**.
Detalhes de instalação e fluxo completo estão no [README](README.md); cada skill tem seu `SKILL.md` (e algumas um `MANUAL.md`).

## Escolha em uma linha

| Sua situação agora | Skill |
|---|---|
| "Não sei o que esse produto já faz hoje." | `/product-as-is` |
| "Tenho discovery/decisões, preciso de requisitos e aceite." | `/prd-from-discovery` |
| "Preciso decidir a direção técnica / arquitetura da mudança." | `/high-level-engineering` |
| "Dá para lançar? go/no-go, review macro." | `/product-engineering-readiness` |
| "O Readiness apontou problemas; preciso virar arquitetura e ações aprováveis." | `/architecture-readiness` |
| "Roadmap aprovado, mas não sei se os pré-requisitos estão fechados." | `/roadmap-executor-pre-check-deps` |
| "Está tudo preparado, quero implementar o trecho." | `/roadmap-executor` |
| "Vou mexer em código da Valeti." | `/valeti-jira-delivery` |
| "A conversa ficou longa e perdi o fio do raciocínio." | `/chat-flowchart` |
| "Quero planejar no modelo caro e executar em sessões mais baratas." | `/orchestrator` |
| "Quero saber em que ponto o projeto está, o que falta e quando entrega." | `/staff` |
| "Sei a solução; preciso das etapas até produção." | `/project-stages` |
| "Essa escolha técnica tem perdas e ganhos." | `/trade-off` |
| "Trabalho em duas máquinas e não quero depender de uma conversa aberta." | `/project-memory` |

## As skills

### `/product-as-is` — retrato do que existe
- **Para quê:** inventariar e auditar o AS-IS do Produto no repositório: jornadas, capacidades, regras, dependências, com evidências.
- **Use quando:** antes de abrir uma frente nova em base que você não domina, ou para atualizar o snapshot.
- **Não use para:** desenhar arquitetura ou decidir escopo novo.
- **Sai:** snapshots Markdown incrementais, cobertura, lacunas e handoff.

### `/prd-from-discovery` — discovery vira contrato de Produto
- **Para quê:** gerar ou evoluir PRD no seu modelo: atores, RNs imutáveis, UCs observáveis, RFs MoSCoW, qualidades, mudanças rastreáveis.
- **Use quando:** iniciar uma iniciativa, abrir uma nova frente ou transformar entrevistas/AS-IS/decisões em requisitos verificáveis.
- **Não use para:** substituir discovery sem fontes, desenhar arquitetura ou planejar código.
- **Sai:** PRD com rastreabilidade, critérios de aceite e questões pendentes.
- **Lembre:** sem PRD, Agent Team não começa (ver [regras transversais](#regras-transversais)).

### `/high-level-engineering` — direção técnica
- **Para quê:** entender o contexto de engenharia em `docs/` e no código e então desenhar/revisar solução, decisões e trade-offs.
- **Use quando:** a necessidade de Produto precisa virar arquitetura, contratos e direção de implementação.
- **Não use para:** tarefa de código pontual e de baixo nível.
- **Sai:** contexto atual, decisão arquitetural, impactos e como validar.

### `/product-engineering-readiness` — prontidão para lançar
- **Para quê:** cruzar Produto e Software (jornadas, regras, specs, fluxogramas, código, evidências de operação) e dar veredito.
- **Use quando:** release, piloto, expansão, go/no-go, avaliação para produção — ou executar lotes já aprovados dessa revisão.
- **Não use para:** inventário AS-IS isolado, discussão só de arquitetura, ou revisar um diff sem objetivo de lançamento.
- **Sai:** veredito rastreável + lotes de ações para aprovação.

### `/architecture-readiness` — o diagnóstico vira engenharia
- **Para quê:** converter o Readiness em snapshot datado: AS-IS da base avaliada, TO-BE para atender ao PRD, delta/ações e matriz Produto ↔ Engenharia ↔ validação.
- **Use quando:** logo após um Readiness, ou para atualizar ARCHs e preparar aprovação do desenvolvimento.
- **Não use para:** substituir o Readiness; não implementa durante a análise.
- **Atenção:** conflitos PRD ↔ ARCH são resolvidos em Plan mode, questão por questão. "Estado Readiness" no TO-BE = estado alvo, não certificado de pronto.

### `/roadmap-executor-pre-check-deps` — fechar pré-requisitos
- **Para quê:** preflight do roadmap aprovado em Plan mode: código, contratos entre repos, infra, banco, ambientes de teste e dependências de entrega.
- **Use quando:** antes do `roadmap-executor`, ou quando pré-requisitos mudaram e precisam de reavaliação.
- **Não use para:** implementar — saneamento que exige escrita fica preparado para execução autorizada depois.
- **Sai:** relatório com `PRONTO` / `PENDENTE` / `INCONCLUSIVO` e continuidade (`CONTÍNUA NO TRECHO` ou `COM CHECKPOINTS`).
- **Prompt pronto:** [`roadmap-executor-pre-check-deps/PROMPT.md`](roadmap-executor-pre-check-deps/PROMPT.md), com `claude --permission-mode plan`.

### `/roadmap-executor` — implementar o trecho liberado
- **Para quê:** executar o PRD/roadmap aprovado em iterações: planeja **uma fase por vez**, implementa, revisa e valida o produto rodando (UI, APIs, banco, testes).
- **Use quando:** o escopo está acordado e preparado — início ou retomada.
- **Não use para:** começar sem preparação; pendências voltam para o pre-check.
- **Prompt pronto:** [`roadmap-executor/PROMPT.md`](roadmap-executor/PROMPT.md), passando o trecho e o caminho do relatório de pre-check.

### `/valeti-jira-delivery` — Jira antes da branch
- **Para quê:** coordenar entregas de código da Valeti entre ROADMAP, TASKPLAN, Jira (Rovo MCP) e branches do Bitbucket.
- **Use quando:** iniciar, retomar ou encerrar código da Valeti — inclusive lotes aprovados de Readiness e correções autorizadas.
- **Não use para:** auditoria ou planejamento somente leitura (não cria cards), nem em projetos de outras organizações.
- **Regra da branch:** `<prefixo>/<CHAVE-DA-TASK-PAI>`, ex. `feature/VWAD-1234`. Nunca a chave da Subtask.
- **Fechamento:** dev concluído com review/merge pendente continua em revisão, não DONE. Só mexe em cards mapeados e atribuídos ao usuário confirmado.

### `/chat-flowchart` — a conversa vira fluxograma
- **Para quê:** condensar o raciocínio da conversa atual (ponto de partida, etapas, decisões, descartados, pendências, resultado) em um fluxograma no canvas ao vivo do Excalidraw.
- **Use quando:** prova de conceito, projeto novo ou assunto que você está aprendendo, e a conversa já acumulou mais do que dá para reler.
- **Não use para:** diagrama de arquitetura do repositório; a fonte é a conversa, não o código.
- **Lembre:** só desenha quando chamado (custo de tokens); precisa do MCP `excalidraw`, instalado por [`chat-flowchart/install.sh`](chat-flowchart/install.sh). Canvas em `http://127.0.0.1:3000`.

### `/orchestrator` — uma sessão pensa, as outras executam
- **Para quê:** transformar a sessão atual em orquestradora. Ela especifica, planeja, decide ordem e paralelismo e revisa por exceção; cada tarefa roda em uma sessão executora própria, no modelo de execução.
- **Use quando:** o trabalho ainda precisa de definição e planejamento (modelo mais capaz) e a execução pode ser distribuída (modelo mais barato), de uma tela no Figma a um roadmap inteiro.
- **Não use para:** uma pergunta ou leitura rápida; e não espere que ela implemente algo na própria sessão, nem "só um ajuste".
- **Lembre:** rode a orquestradora em Fable e fora do Plan mode na hora de despachar. Abaixo de 50% de clareza nas saídas ela para tudo e pede definição. Você fala só com ela.
- **Par:** `orchestrator-executor` é o contrato que cada sessão executora carrega (escopo, autorrevisão, status `CONCLUÍDO` / `REVISAR` / `PERGUNTA` / `BLOQUEADO`). Você não a chama.
- **Manutenção:** os ids de modelo ficam só na tabela "Modelos" de [`orchestrator/SKILL.md`](orchestrator/SKILL.md); a skill avisa quando houver versão mais nova.

### `/staff` — o projeto visto pelo PRD e pelo Roadmap
- **Para quê:** ter um único interlocutor acima das orquestradoras. Guarda o PRD oficial, é dono do Roadmap, mede PRD entregue, etapas e tarefas, projeta a data de produção e reporta o dia.
- **Use quando:** o projeto tem mais de uma frente ou você precisa responder "quanto do PRD foi entregue, o que falta e quando".
- **Não use para:** executar tarefa, escrever TaskPlan ou decidir trade-off; ele traz a decisão para você.
- **Lembre:** o Roadmap existe antes de qualquer execução e só o staff o altera; "entregue" é em produção; toda data sai em faixa e com gordura; os dados ficam no repositório do staff do projeto, não na conversa.
- **Painel:** `python3 staff/scripts/staff.py serve <repositório do staff>`.

### `/project-stages` — etapas até produção
- **Para quê:** quebrar uma solução ou frente em etapas com dono, critério de saída observável e estimativa em faixa.
- **Use quando:** a solução já é conhecida (um incidente, um system design, uma frente do projeto) e você precisa reportar "etapa N de M".
- **Não use para:** tarefas com aceite binário; isso é TaskPlan.

### `/trade-off` — decisão com perdas e ganhos
- **Para quê:** receber a decisão pronta para decidir: alternativas reais, o que cada uma ganha e perde, o que é difícil de reverter e uma recomendação.
- **Lembre:** a skill recomenda e espera; quem decide é você.

### `/project-memory` — o que cada time sabe, fora da conversa
- **Para quê:** guardar em um repositório Git do projeto as decisões, constatações, suposições, perguntas e o estado atual de cada time, para qualquer sessão, em qualquer máquina, continuar o trabalho.
- **Use quando:** o projeto roda em mais de uma máquina ou sessão, um time precisa saber o que outro decidiu, ou você quer fechar uma conversa sem perder o contexto. Funciona com ou sem `/staff`.
- **Não use para:** substituir PRD, arquitetura ou TaskPlan (o registro aponta para eles), nem como a memória automática do Claude.
- **Lembre:** você confirma o time uma vez (`/project-memory <projeto> <time>`); cada time grava só na própria memória; o que não foi conferido é `suposicao`; registro não se edita, se substitui; o que não está na memória vira `pergunta`, não inferência.
- **Sessão que já existe:** peça a varredura; ela extrai o que a conversa já decidiu e grava em lote.
- **Conferência:** `python3 project-memory/scripts/memory.py check --projeto <nome>`.

## Fluxo típico de uma iniciativa

```
/product-as-is → /prd-from-discovery → /high-level-engineering
   → /product-engineering-readiness → /architecture-readiness
   → /roadmap-executor-pre-check-deps → /roadmap-executor
   → novo Readiness + novo snapshot de arquitetura
```

Os primeiros passos são opcionais e as skills funcionam isoladas. Cada uma revalida o contexto: a conclusão de outro agente não vale como prova atual.

## Regras transversais

- **PRD é gate.** Em Agent Teams, sem PRD com critérios de aceite o Lead para e pede o PRD antes de decompor tasks ou spawnar teammates.
- **Fila real** é a tasklist interna do time; `docs/TASKS.md` é só espelho append-only para leitura humana.
- **core vs no-core.** Fluxo quente: melhor código possível. No-core: o mais simples possível, sem abstração especulativa.
- **Trabalho longo/cross-repo:** aplique `/large-workflow` — waves limitadas, checkpoints duráveis, integração verificada.
- **Trade-off sobe.** Nenhum agente decide uma escolha com perdas e ganhos; ela chega a você no formato de `/trade-off`.
- **Previsão:** sempre em faixa, com gordura e com produção como última etapa.
- **Memória do projeto:** onde ela existe, a conversa não é fonte da verdade. Decisão e constatação são gravadas no turno em que acontecem, e o estado do time é regravado ao fechar cada ciclo.
- **Orquestração:** com `/orchestrator` ativo, qualquer skill de execução (`/roadmap-executor` incluído) tem seus passos de implementação despachados para sessões executoras; o planejamento e os gates ficam na orquestradora.
- **Compactação:** skills com `CONTEXT-COMPACTION.md` trazem dois prompts (persistir estado → `/compact`), nessa ordem.
