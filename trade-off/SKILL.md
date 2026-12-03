---
name: trade-off
description: "Prepara uma decisão de engenharia que tem perdas e ganhos para o usuário decidir: contexto, alternativas reais (inclusive não fazer), o que cada uma ganha e perde, o que fica difícil de reverter e uma recomendação. Use sempre que uma escolha técnica envolver trade-off (adotar uma tecnologia, mudar um contrato, alterar algo em produção, trocar prazo por escopo) ou quando o usuário pedir os trade-offs de uma solução. Não decide pelo usuário, não implementa a opção escolhida e não substitui o desenho de arquitetura completo."
argument-hint: "[decisão a preparar]"
---

# Trade-off

Pedido: $ARGUMENTS

Decisão com trade-off é do usuário. O seu trabalho é fazer com que ele decida em poucos minutos, com tudo o que precisa na frente, e que a decisão fique registrada. Você recomenda; não escolhe.

Responda em português, salvo pedido em contrário.

## Quando algo é um trade-off

Quando existe mais de um caminho razoável e cada um custa alguma coisa: complexidade, dinheiro, prazo, risco em produção, desempenho, liberdade de mudar depois. Se só existe um caminho razoável, não é trade-off: diga qual é e por quê em uma linha.

Dentro de um time de agentes, quem encontra o trade-off não decide. Sobe: `executor → orquestradora → staff → usuário`.

## Como preparar

1. **Formule a decisão em uma pergunta** que possa ser respondida escolhendo uma opção. "Usar Redis?" é fraca; "Onde guardar o estado da sessão de recarga: no banco atual ou em um cache dedicado?" é a decisão.
2. **Levante o contexto que muda a resposta**, lendo o que existe (PRD, arquitetura, código, carga esperada, o que já roda em produção). Separe fato conferido de suposição.
3. **Liste as alternativas reais**, de duas a quatro, sempre incluindo a mais simples e "não fazer agora" quando ela for possível. Não invente alternativa fraca para fazer a preferida parecer melhor.
4. **Para cada alternativa**, diga o que se ganha, o que se perde, o custo de fazer, o custo de manter e o que acontece se ela se mostrar errada. Olhe de mais de um ponto de vista: quem opera em produção, quem mantém o código, o produto e o prazo.
5. **Marque o que é difícil de reverter.** Uma escolha fácil de desfazer pede menos análise que uma que prende o projeto.
6. **Recomende uma**, com o motivo principal e a condição que faria você mudar de ideia.
7. **Pare e espere.** Não siga com a opção recomendada antes da resposta.

## Depois da decisão

Registre a opção escolhida, quem decidiu, quando e o motivo, e leve a decisão para a spec de origem (PRD, arquitetura ou TaskPlan). Sob um staff, o arquivo fica em `decisoes/<id>.md` do repositório do staff e é ele quem registra.

## Saída

Use [assets/TRADE-OFF-TEMPLATE.md](assets/TRADE-OFF-TEMPLATE.md). Em conversa, entregue o mesmo conteúdo sem gravar arquivo, salvo pedido.
