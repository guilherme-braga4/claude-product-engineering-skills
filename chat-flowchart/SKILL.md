---
name: chat-flowchart
description: "Transforma o raciocínio construído na conversa atual em um fluxograma no canvas ao vivo do Excalidraw (MCP excalidraw): ponto de partida, etapas, decisões, alternativas descartadas, pendências e resultado. Roda apenas quando o usuário digita /chat-flowchart; cada chamada cria ou atualiza o desenho."
argument-hint: "[foco opcional, ex.: só a parte de autenticação]"
disable-model-invocation: true
allowed-tools: mcp__excalidraw__*
---

# Chat Flowchart

Conversas longas acumulam raciocínio que ninguém consegue reler. Esta skill condensa tudo o que foi construído nesta conversa em um fluxograma que o usuário acompanha sendo desenhado em tempo real no Excalidraw e depois exporta.

A fonte é a própria conversa: tudo o que está no seu contexto, do início até agora. Se o começo já foi compactado e só existe em resumo, use o resumo e avise na entrega que aquele trecho veio de resumo.

Foco pedido pelo usuário (pode estar vazio): $ARGUMENTS

## Só desenhe quando for chamado

Cada atualização custa tokens, e quem decide quando vale pagar por ela é o usuário. Desenhe ou atualize o canvas somente nesta chamada. Nos turnos seguintes, siga a conversa normalmente sem tocar no canvas, mesmo que surjam ideias novas; o usuário chama `/chat-flowchart` de novo quando quiser o desenho atualizado.

## 1. Prepare o canvas

As ferramentas vêm do servidor MCP `excalidraw` (`mcp__excalidraw__*`). Se aparecerem como adiadas, carregue todas de uma vez em uma única busca.

Se o servidor não existir nesta sessão, não improvise outro formato. Diga que falta instalar o MCP, mostre o comando abaixo, peça para reiniciar a sessão e pare:

```bash
claude mcp add excalidraw --scope user -- npx -y mcp-excalidraw-server
```

Antes de desenhar, escreva uma linha com o link do canvas, `http://127.0.0.1:3000`, para o usuário abrir e ver o desenho surgir.

O canvas é um só para todas as conversas da máquina, então ele pode conter o desenho de outra conversa. Por isso:

- **Primeira chamada nesta conversa:** salve o que estiver lá com `snapshot_scene` (nome `antes-chat-flowchart-AAAAMMDD-HHMM`) e só então use `clear_canvas`. Se o snapshot informar que havia elementos, conte isso na entrega com o nome do snapshot, que pode ser recuperado com `restore_snapshot`.
- **Você já desenhou nesta conversa:** veja a seção "Chamadas seguintes".

Se as ferramentas não alcançarem o canvas, o motivo mais comum é outra aplicação ocupando a porta 3000. Diga isso ao usuário em vez de tentar de novo em laço.

## 2. Extraia o raciocínio

Desenhe o estado atual do entendimento, não a cronologia do chat. Uma ideia que foi corrigida três vezes aparece uma vez, na versão final.

Procure na conversa:

- **Ponto de partida:** o problema, a dúvida ou o objetivo que abriu a conversa.
- **Etapas:** os conceitos ou passos na ordem lógica. Quando o assunto é em si um processo (um protocolo, uma jornada, um pipeline), a espinha do desenho é o fluxo desse processo.
- **Decisões:** o que foi escolhido, com o motivo em poucas palavras na seta de saída.
- **Descartado:** alternativas consideradas e abandonadas, quando o motivo ajuda a não reabrir a discussão.
- **Em aberto:** dúvidas, riscos e pendências que ficaram sem resposta.
- **Resultado:** a conclusão ou os próximos passos.

Registre apenas o que foi dito. Não invente etapas para o fluxo parecer completo; uma lacuna real vira um nó "em aberto". Use os termos do usuário e a língua da conversa.

Mire em 8 a 25 nós no total, contando os laterais. Passando disso, funda passos vizinhos em um nó em vez de encolher a fonte. Com foco informado, desenhe só aquele recorte.

## 3. Desenhe

### Vocabulário visual

| Papel | Forma | Fundo / traço | Estilo |
|---|---|---|---|
| Ponto de partida e resultado | `ellipse` | `#b2f2bb` / `#2f9e44` | sólido |
| Etapa ou conceito | `rectangle` | `#a5d8ff` / `#1971c2` | sólido |
| Decisão | `diamond` | `#ffd8a8` / `#e8590c` | sólido |
| Em aberto | `rectangle` | `#ffc9c9` / `#e03131` | `strokeStyle: "dashed"` |
| Descartado | `rectangle` | `#e9ecef` / `#868e96` | `strokeStyle: "dashed"` |

Todo nó usa `fillStyle: "solid"` e `fontSize: 16`, com o texto no próprio nó (campo `text`, linhas separadas por `\n`).

### Layout

O desenho é organizado em **fases lado a lado**: cada fase é uma coluna que se lê de cima para baixo, e as fases se sucedem da esquerda para a direita. Isso mantém o desenho em formato paisagem, que cabe na tela; uma coluna única com 15 nós vira uma tira que obriga a rolar.

Divida o raciocínio em 2 a 4 fases de 4 a 7 nós de fluxo, com um nome numerado de até 22 caracteres ("1. Protocolo", "2. Sessão de recarga"). Até 6 nós de fluxo, use uma fase só. As medidas abaixo foram testadas; seguindo-as o desenho sai sem texto quebrado nem seta torta.

- **Colunas:** o fluxo da primeira fase fica em `x = 20`. Pendências e descartados ficam em uma coluna lateral à direita do fluxo, em `x` do fluxo + 400. Cada fase seguinte começa 820 à direita do fluxo anterior, ou 400 quando a fase anterior não tem nenhum nó lateral.
- **Cabeçalho da fase:** retângulo 280×50 em `y = 120`, fundo `#ffffff`, traço `#1e1e1e`, `fontSize: 20`, id `f-1`, `f-2`... Ligue cada cabeçalho ao seguinte com uma seta e ao primeiro nó da própria fase com outra.
- **Tamanhos:** retângulo 280×80, elipse 280×100, losango 280×160.
- **Posição vertical:** primeiro nó da fase em `y = 230`. Cada nó seguinte fica em `y` do anterior + altura do anterior + 60, ou + 120 quando a seta entre os dois tem rótulo.
- **Nó lateral:** centralizado na altura do nó a que se liga: mesmo `y` para retângulo, `y + 10` para elipse, `y + 40` para losango. Um nó lateral por nó de fluxo; havendo dois, junte-os em um só. Pendência que não pertence a nenhuma etapa vai ao lado do nó mais próximo do assunto ou, na falta dele, do resultado.
- **Texto:** prefira 2 linhas por nó, 3 no máximo. Por linha cabem 22 caracteres no retângulo, 16 na elipse e 12 no losango, que têm área útil menor. Só letras, números e pontuação comum: símbolos como setas caem em outra fonte. Se não couber, encurte.
- **Setas:** sempre ligadas por `startElementId` e `endElementId` (com `x: 0, y: 0`), nunca por coordenadas. As do fluxo são contínuas em `#1e1e1e`. Seta para nó lateral é tracejada, da cor do destino e sem rótulo; o motivo vai no texto do nó lateral. Rótulo (campo `text`, até 16 caracteres) só na seta vertical que sai de uma decisão, dizendo o que foi escolhido ou por quê.
- **IDs legíveis:** `n-` ponto de partida, etapa e resultado, `d-` decisão, `p-` em aberto, `x-` descartado, mais uma palavra (`n-handshake`, `d-porta`). São eles que as setas e as atualizações futuras usam.
- **Título e legenda:** título em `text` com `fontSize: 28` em `x = 20, y = 20` (id `cf-title`); subtítulo cinza `#868e96` com a data, `fontSize: 16`, em `x = 20, y = 64` (id `cf-subtitle`). Legenda em um único `text` cinza de `fontSize: 14` (id `cf-legend`) em `x = 20`, 80 abaixo do nó mais baixo, com até três linhas e só os papéis que apareceram.

### Ordem das chamadas

Poucas chamadas grandes custam menos que muitas pequenas e ainda dão o efeito de desenho ao vivo:

1. `batch_create_elements` com título, subtítulo, cabeçalhos das fases e todos os nós.
2. `batch_create_elements` com todas as setas e a legenda.
3. `get_canvas_screenshot` uma vez, para conferir texto quebrado, sobreposição e seta passando por cima de nó. Corrija com `update_element`; ao encurtar um texto que quebrou, envie também a altura original, porque o nó cresce ao quebrar e não volta sozinho. No máximo duas rodadas de correção; um desenho legível basta.
4. `set_viewport` com `scrollToContent: true` para enquadrar. Essa chamada depende da aba aberta no navegador; se falhar, ignore.

## Chamadas seguintes

Se você já desenhou o fluxograma nesta conversa, não limpe o canvas. O usuário pode ter movido ou editado elementos à mão, e redesenhar tudo gasta mais do que acrescentar o que mudou.

1. `describe_scene` para ver o estado real do desenho.
2. Acrescente os nós e as setas novos no fim da fase a que pertencem, ou em uma fase nova à direita quando o assunto for outro. Corrija com `update_element` o que mudou de sentido (uma pendência resolvida vira etapa ou decisão) e apague com `delete_element` o que deixou de valer. Atualize a data do subtítulo.
3. Preserve as posições que o usuário ajustou.

Redesenhe do zero, com snapshot antes, apenas se o raciocínio mudou tanto de forma que remendar deixaria o desenho mais confuso.

## 4. Entregue

Resposta curta. O fluxograma é a entrega, então não repita o conteúdo dele em texto:

- o link do canvas;
- duas a quatro linhas de como ler o desenho e, na atualização, o que mudou;
- o que ficou de fora ou veio de resumo compactado;
- como exportar: no próprio canvas, menu ☰ → "Export image..." (PNG ou SVG) ou "Save to..." (arquivo `.excalidraw`, que abre em excalidraw.com); ou pedindo aqui na conversa.

Exporte apenas quando o usuário pedir: `export_to_image` para PNG ou SVG, `export_scene` para `.excalidraw`. `export_to_excalidraw_url` envia o desenho, cifrado, para o excalidraw.com e devolve um link que qualquer pessoa com ele pode abrir; use somente com pedido explícito, porque o desenho sai da máquina.
