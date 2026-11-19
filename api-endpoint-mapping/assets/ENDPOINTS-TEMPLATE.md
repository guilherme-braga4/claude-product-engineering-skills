# Catálogo de endpoints · <produto> · <recorte>

- **Estado:** em mapeamento | aguardando design | aprovado em <data>
- **Handoff de referência:** <arquivo e versão>
- **PRD de referência:** <arquivo e versão, ou "sem PRD">
- **API de referência:** <arquivo ou pasta, ou "sem referência">
- **Convenção de caminhos:** <idioma, plural, formato, e de onde ela vem>
- **Nível:** lista de endpoints com o objetivo de cada um. Não é contrato de API: campos, regras, erros e dados ficam para a etapa de arquitetura.

## Mudanças

| Data | Versão do handoff | O que mudou |
| :- | :- | :- |
| <data> | v1 | Primeira versão |

## Resumo

| Recurso | Endpoints | Telas atendidas |
| :- | :- | :- |
| <recurso do produto> | <quantidade> | <ids das telas> |

## <Recurso do produto>

| Id | Método e caminho | Objetivo | Tipo | Quem chama | Telas | Necessidades | UC / RF | Situação |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| EP-001 | `GET /<recurso>` | <o que a operação faz para o produto, em uma frase> | consulta | <ator>; <pública ou usuário identificado> | <ids> | <ND-…> | <ids> | proposto |
| EP-002 | `POST /<recurso>` | <uma frase> | comando | <ator>; <…> | <ids> | <ND-…> | <ids> | a confirmar com o design (Q-01) |
| EP-003 | `GET /<recurso>/{id}/<estado>` | <o que o app precisa acompanhar> | contínuo | <ator>; <…> | <ids> | <ND-…> | <ids> | já existe (<referência>) |

Entra e sai, só quando ajudar a entender, com nomes de informação do produto:

- `EP-001`: entra <…>; sai <…>.

## Aposentados

| Id | Data | Motivo | Substituto |
| :- | :- | :- | :- |
