# Manual — API Endpoint Mapping

## Quando invocar

Use quando o Product Design já sabe o que cada tela precisa do servidor e o back-end precisa responder com a lista de endpoints: qual endpoint existe, para que serve e que telas atende. O mapeamento é de alto nível e serve de conversa entre design e back-end antes da arquitetura.

Ela não detalha contrato, dados nem regra. Para isso, use `high-level-engineering` com o catálogo aprovado como insumo. Para gerar os requisitos de Produto, use `prd-from-discovery`.

## Antes: o handoff do Product Design

A skill só mapeia a partir de um handoff no formato de [HANDOFF-TEMPLATE.md](assets/HANDOFF-TEMPLATE.md). Sem ele, ela entrega o modelo e para. Para pedir o handoff ao time de design, envie na sessão desse time:

```text
Prepare o handoff para o time de back-end mapear a API em alto nível.

Modelo: [caminho de api-endpoint-mapping/assets/HANDOFF-TEMPLATE.md]
Recorte: [jornadas ou telas]
Fontes: [inventário de telas, fluxo, matriz de estados, PRD]
Saída: [caminho do arquivo do handoff]

Para cada tela do recorte, liste o que ela mostra que vem do servidor, o que o usuário faz que precisa chegar ao servidor e o que ela acompanha enquanto está aberta. Use linguagem de produto: não proponha endpoint, campo nem tabela. Tela que não precisa do servidor entra na seção 3, com o motivo. Regra que o PRD não cobre vira dúvida na seção 4. Pare e me mostre o handoff antes de enviar a outro time.
```

Se o design roda com um time de agentes e pastas travadas por papel, a saída precisa cair na pasta do papel de UX, e a entrega nova tem de ser autorizada por você naquela sessão.

## Invocação mínima

```text
/api-endpoint-mapping
Mapeie os endpoints a partir do handoff em [caminho].
```

## Entrada recomendada

```text
/api-endpoint-mapping

Handoff do Product Design:
[caminho e versão]

Recorte:
[jornadas ou telas; em branco para o handoff inteiro]

Pasta de saída:
[onde ficam endpoints.md, cobertura.md e perguntas-ao-design.md]

PRD:
[caminho, ou "sem PRD"]

API de referência:
[arquivo OpenAPI, pasta de rotas ou documentação; ou "sem referência"]

Convenção de caminhos:
[idioma e formato; ou "siga a referência"]
```

## O que esperar

1. A skill confere o handoff e mostra as lacunas antes de mapear.
2. Um mapeador (o agente `be-api-mapper`, quando instalado) produz os três arquivos na pasta de saída:
   - `endpoints.md`: catálogo por recurso do produto, com id, método e caminho, objetivo em uma frase, tipo, quem chama, telas, necessidades e situação;
   - `cobertura.md`: necessidade → endpoint e tela → endpoints;
   - `perguntas-ao-design.md`: dúvidas com opções e recomendação.
3. A skill confere contagem, cobertura nos dois sentidos, duplicados e nível.
4. Ela para e mostra o resultado. Você aprova o catálogo e decide o que volta ao design.

Quando o handoff muda de versão, a skill trata só as necessidades que entraram, mudaram ou saíram e preserva os ids dos endpoints.

## Limites

- A skill escreve só na pasta de saída. Ela não altera o PRD, o handoff, os artefatos do design nem código.
- O catálogo aprovado é insumo para a arquitetura. Não é contrato de API e não prova que um endpoint marcado "já existe" funciona como a tela precisa.
- Sem API de referência, todo endpoint sai como "proposto".
