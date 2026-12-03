# Progresso e previsão

`scripts/staff.py` faz estas contas. Você não as refaz de cabeça nem ajusta o resultado: se o número parece errado, o reporte de um time está errado e é ele que se corrige.

## Três números, nunca misturados

Todo número sai com numerador, denominador, data e versão do PRD. Percentual sozinho não vai para o Guilherme.

| Número | Conta | Responde a |
|---|---|---|
| **PRD entregue** | RF em produção ÷ RF no escopo. WON'T fica fora; MUST aparece em destaque. Sai para o projeto e, quando há mais de um PRD, PRD por PRD | "Quanto do PRD o negócio já tem?" |
| **Etapas do projeto** | Dias estimados concluídos ÷ dias estimados totais (meio da faixa de cada tarefa); ao lado, etapas fechadas ÷ etapas | "Em que ponto do projeto estamos?" |
| **Tarefas por time** | Concluídas ÷ previstas; descartadas fora | "Quanto cada time já fez?" |

Dez tarefas de trinta concluídas em uma etapa não são "30% do projeto". Não some nem faça média entre os três.

## Degraus de um requisito

`não iniciado → em desenvolvimento → implementado → homologado → em produção`

- Até **implementado** o degrau é calculado: implementado quando todas as tarefas que sustentam o requisito, de todos os times, estão concluídas.
- **Homologado** e **em produção** só existem com evidência registrada por você: `staff.py degrau <pasta> <prd>:<ID> … --para homologado|producao --evidencia "<o que comprova>"`. Evidência é algo que você conferiu (release, validação em ambiente), não o relato de um time.
- O número principal conta só "em produção". Antes do primeiro release ele fica em 0 de N, e isso é o correto: mostre os degraus ao lado para o avanço aparecer.
- RN e UC entram no mapa de cobertura e nos degraus; o número principal usa RF.

## Etapa

Etapa é um trecho do projeto com critério de saída que o negócio ou o produto consegue observar. Tarefa é a unidade de trabalho abaixo dela. Uma etapa só fecha quando todas as tarefas estão concluídas **e** o critério de saída tem evidência; com as tarefas prontas e sem evidência, ela aparece como "aguarda critério de saída".

## Previsão

Regras fixas, que valem para qualquer data que você informe:

1. **Produção é sempre a última etapa.** A data de entrega do projeto é a data em produção, passando por homologação, aprovação de PR e release. Fim do desenvolvimento não é entrega.
2. **Sempre com gordura, nunca cravada.** Toda data mostra a base, a gordura aplicada e o resultado, e é o resultado com gordura que vai para a daily. A gordura parte de 30% (`projeto.json`). Depois de duas waves, compare previsto com realizado e proponha ao Guilherme o novo valor; quem muda é ele. O script nunca aceita menos de 10%.
3. **Sempre em faixa.** Otimista, mais provável e pessimista. Não informe um dia único como se fosse certo.

Duas projeções, lado a lado:

- **Declarada:** as estimativas dos times encadeadas pelas dependências, inclusive entre times, respeitando o paralelismo de cada um. Existe desde o momento zero.
- **Observada:** tarefas restantes ÷ ritmo real do time nos últimos 14 dias. Só aparece quando todo time com trabalho restante tem pelo menos 3 conclusões na janela; antes disso o reporte diz "sem base ainda". Ela não considera dependências entre times, então serve para conferir a declarada, não para substituí-la.

**Por PRD**, quando o projeto tem mais de um: a previsão declarada de cada PRD é o fim da última tarefa que sustenta um requisito dele, com a mesma gordura. Tarefa da etapa de produção sem `sustenta` vale para todo PRD que o time sustenta (e para os times que publicam por ele via `producao_via`); se cada PRD tem publicação própria, a tarefa de publicação cita os requisitos que ela põe em produção. PRD sem nenhuma tarefa prevista sai como "sem previsão", e a data avisa quantos RF dele ainda não têm tarefa. Não existe previsão observada por PRD: o ritmo é do time, não do PRD.

Quando as duas divergem, diga qual e por quê em vez de escolher a mais conveniente. Quando a previsão declarada muda de um dia para o outro, o reporte diz de quanto para quanto e você explica a causa.

## Checagens de guardião

`staff.py ingest` devolve erros (o cálculo não roda) e avisos (vão para o reporte):

| Achado | Gravidade | O que você faz |
|---|---|---|
| Estimativa cravada, última etapa sem produção, requisito ou dependência inexistente, concluída sem evidência | erro | Devolve à orquestradora do time para corrigir o reporte |
| Requisito sem dono (nenhuma tarefa o sustenta) | aviso | Descobre qual time deveria cobrir e cobra; se nenhum, leva ao Guilherme |
| Time em versão do PRD diferente da oficial | aviso | Manda o time atualizar a cópia e rever a previsão |
| Reporte parado há mais de 3 dias | aviso | Cobra a orquestradora |
