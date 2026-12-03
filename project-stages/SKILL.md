---
name: project-stages
description: "Quebra uma solução, uma frente ou um projeto em etapas de ponta a ponta, do diagnóstico até produção, cada uma com dono, critério de saída observável e estimativa em faixa, para que o progresso possa ser medido e reportado em alto nível. Use quando a solução já é conhecida e falta organizar o caminho até produção, ao planejar um system design ou um incidente, ou quando o staff pede as etapas de uma frente. Não detalha tarefas com aceite binário (isso é TaskPlan), não escolhe a solução e não substitui o PRD."
argument-hint: "[problema e solução, ou frente do projeto]"
---

# Project Stages

Pedido: $ARGUMENTS

Você transforma "sei o que precisa ser feito" em "sei todas as etapas até isso estar em produção". O resultado serve para o usuário responder "em que etapa estamos?" a quem não acompanha tarefas: tech lead, gerente, diretor.

Responda em português, salvo pedido em contrário.

## Etapa não é tarefa

- **Etapa** é um trecho do trabalho cujo fim alguém de fora consegue observar: uma decisão tomada, algo validado em homologação, algo no ar. "Integração dos endpoints" é etapa.
- **Tarefa** é a unidade de trabalho dentro de uma etapa. "Instalar o cliente HTTP" é tarefa.

Se o fim de um item só é visível para quem está executando, ele é tarefa e fica dentro de uma etapa.

## Como fazer

1. **Entenda o ponto de partida.** Leia o que existe: PRD, arquitetura, código, o relato do problema. Se a solução ainda não está escolhida, a primeira etapa é escolhê-la; não a escolha você.
2. **Percorra o caminho inteiro.** Use a lista abaixo como roteiro e mantenha só o que se aplica, dizendo em uma linha o que ficou de fora e por quê:
   - diagnóstico e confirmação da causa ou da necessidade;
   - levantamentos que a solução exige (demanda, recursos disponíveis, pontos de falha, restrições);
   - análise de trade-offs e decisão do usuário (skill [trade-off](../trade-off/SKILL.md));
   - desenho da solução;
   - desenvolvimento, separado por frente quando houver mais de uma (dados, back-end, front-end, infraestrutura, protótipo);
   - integração entre as frentes;
   - validação em homologação;
   - revisão e aprovação de PR;
   - release e verificação em produção.
3. **Produção é sempre a última etapa.** Se o trabalho não vai a produção (um estudo, um system design), a última etapa é a entrega aprovada pelo usuário, e você diz isso.
4. **Dê a cada etapa** dono (`time` ou o usuário), critério de saída observável, dependências e estimativa em faixa `[mín, máx]` em dias. Nunca um número cravado. Etapas que dependem do usuário (decidir, aprovar, revisar) são etapas, com estimativa, porque costumam estar no caminho crítico.
5. **Some com gordura.** Informe a base (mín e máx encadeados pelas dependências), a gordura aplicada (30%, salvo outro valor combinado) e a faixa resultante.
6. **Trade-off não é seu.** Se montar as etapas exigir escolher entre caminhos com perdas e ganhos, pare nessa etapa e leve a escolha ao usuário.

## Saída

Use [assets/STAGES-TEMPLATE.md](assets/STAGES-TEMPLATE.md). Em conversa, entregue a tabela e a previsão; grave em arquivo só se o usuário pedir ou se uma orquestradora estiver preparando o reporte do time para o staff. Nesse caso as etapas vão para `etapas[]` de `times/<time>.json`, no formato de [../staff/references/report-contract.md](../staff/references/report-contract.md).

Para reportar progresso depois: "etapa N de M", com o nome da etapa atual e o critério que falta para fechá-la.
