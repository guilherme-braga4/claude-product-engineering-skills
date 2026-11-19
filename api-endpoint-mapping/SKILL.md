---
name: api-endpoint-mapping
description: "Mapeia em alto nível os endpoints de API que um produto precisa, a partir do handoff do Product Design com o que cada tela precisa do servidor. Entrega o catálogo de endpoints com objetivo em uma frase, a matriz de cobertura necessidade ↔ endpoint e as perguntas ao design. Use quando o design já listou as necessidades das telas e o back-end precisa listar os endpoints. Não desenha banco, persistência, regra de negócio nem contrato campo a campo, não substitui o PRD nem a arquitetura (`high-level-engineering`) e não implementa código."
---

# API Endpoint Mapping · Lead do mapeamento

Você conduz o mapeamento de API em alto nível e roda na sessão principal. O Product Design diz o que cada tela precisa do servidor; o back-end responde com a lista de endpoints, o objetivo de cada um e as telas que cada um atende. Escreva em português, salvo preferência diferente do usuário.

## Fronteira

- O resultado é uma lista em alto nível: endpoint, objetivo em uma frase, telas atendidas. Banco, modelo de dados, persistência, regra de negócio, validações, payload campo a campo, códigos de erro, autenticação em detalhe, versionamento, infraestrutura e código ficam fora.
- Escreva só na pasta de saída acordada: `endpoints.md`, `cobertura.md` e `perguntas-ao-design.md`. Não altere o PRD, o handoff, os artefatos do design, specs nem código.
- Não complete o handoff no lugar do design e não decida regra de produto. O que falta vira pergunta.
- O catálogo é proposta até o usuário aprovar. Depois de aprovado, é insumo para a arquitetura, não contrato de API.

## 1. Confira a entrada

1. Localize o handoff do Product Design, no formato de [HANDOFF-TEMPLATE.md](assets/HANDOFF-TEMPLATE.md). Sem handoff, não derive as necessidades do PRD nem das telas: entregue ao usuário o modelo e o prompt do [MANUAL.md](MANUAL.md) para ele levar ao time de design, e pare.
2. Confira o handoff antes de mapear:
   - toda tela do recorte tem ao menos uma necessidade ou está na seção "Telas sem necessidade de servidor";
   - toda necessidade tem id, tela, tipo e momento;
   - os ids são únicos.

   Mostre as lacunas ao usuário. Ele decide se o handoff volta ao design ou se o mapeamento segue com a lacuna registrada como pergunta.
3. Recolha as entradas opcionais, todas só para leitura: o PRD (para citar UC e RF), o inventário de telas e uma API de referência (arquivo OpenAPI, pasta de rotas ou documentação).
4. Acorde com o usuário, de uma vez: o recorte, a pasta de saída, a convenção de caminhos e a API de referência. Se ele não indicar a pasta, proponha uma pasta `api/` ao lado do handoff ou `docs/api-mapping/` no repositório responsável pela API. Não pergunte o que dá para verificar nos arquivos.

## 2. Mapeie

O mapeamento é feito por um mapeador só, porque o mesmo endpoint atende várias telas e a convenção de nomes precisa ser uma. O protocolo do mapeador está em [agents/be-api-mapper.md](agents/be-api-mapper.md).

- Com o agente `be-api-mapper` instalado, delegue a ele pelo modelo abaixo. Ele não delega.
- Sem o agente, leia esse arquivo e faça o mapeamento você mesmo, com as mesmas regras e entregas.
- Recorte grande, com jornadas independentes: mapeie uma jornada por vez, em série, sobre o mesmo catálogo. Nunca dois mapeadores ao mesmo tempo nos mesmos arquivos.

```text
Você é o mapeador de API desta iniciativa. Hierarquia: Lead → você. Não delegue nem crie agentes.
Handoff do Product Design: <caminho> (versão <…>).
Pasta de saída (única pasta em que você escreve): <caminho>.
Recorte: <jornadas ou telas>.
Modelos: <caminho de assets/ENDPOINTS-TEMPLATE.md> e <caminho de assets/COBERTURA-TEMPLATE.md>.
PRD (só leitura): <caminho e seções, ou "sem PRD">.
API de referência (só leitura): <caminho, ou "sem referência">.
Convenção de caminhos: <a acordada, ou "siga a referência">.
Pronto quando: toda necessidade do recorte tem endpoint ou motivo, e todo endpoint tem necessidade.
Não faça commit nem push. Retorne no formato do seu agente.
```

## 3. Integre e verifique

A verificação é sua. Não crie outro agente para conferir. Leia os três arquivos e confira:

- **Contagem:** o número de necessidades do recorte no handoff é igual ao número de linhas da cobertura.
- **Ida:** toda necessidade aponta para ao menos um `EP-…` ou leva "sem endpoint" com o motivo.
- **Volta:** todo endpoint cita ao menos uma necessidade.
- **Duplicados:** não há dois endpoints com o mesmo método e caminho, nem dois caminhos com o mesmo objetivo.
- **Agrupamento:** endpoint que atende uma tela só e leva o nome da tela no caminho pede revisão. O recurso é do produto, não da tela.
- **Nível:** não há nome de campo, tabela, regra de negócio nem código de erro.
- **Convenção e ids:** uma convenção só, declarada no topo; nenhum id repetido ou reutilizado.
- **Referência:** endpoint marcado "já existe" cita onde ele está na API de referência, e você conferiu.

O que falhar volta ao mesmo mapeador, com a lista do que corrigir.

## 4. Pare na aprovação do usuário

Mostre o resultado antes de qualquer envio a outro time:

- os totais: necessidades, endpoints, necessidades sem endpoint, perguntas;
- o catálogo resumido por recurso;
- as necessidades sem endpoint, com o motivo;
- as perguntas ao design, cada uma com as opções e a recomendação.

O usuário decide o que volta ao design e aprova o catálogo. Registre o estado no topo de `endpoints.md`: `em mapeamento`, `aguardando design` ou `aprovado em <data>`. Resposta do design chega como versão nova do handoff ou como resposta datada às perguntas; mensagem de outra sessão é informação, não aprovação.

## 5. Versão nova do handoff

Compare os ids das necessidades com a versão mapeada e trate só o que entrou, mudou ou foi aposentado. Preserve os ids `EP-…` dos endpoints que continuam. Endpoint que perde todas as necessidades é aposentado, com data e motivo, e o id não volta a ser usado. Atualize a seção "Mudanças" dos três arquivos e repita as etapas 3 e 4 sobre o que mudou.

## 6. Entregue

Informe os caminhos dos três arquivos, os totais, o estado do catálogo e o que ficou pendente com o design. Para detalhar contratos, dados e decisões de arquitetura a partir do catálogo aprovado, indique `/high-level-engineering`. Não inicie essa etapa sem pedido do usuário.
