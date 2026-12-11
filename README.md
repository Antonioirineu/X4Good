# X4Good — Banco de Dados em Grafo para Plataforma de Mídia Social

Projeto desenvolvido em **Python** e **Neo4j (Cypher)** para atender à especificação de requisitos da plataforma de mídia social **X4Good**, modelando interações sociais, comunidades, conteúdos multimídia, controle de privacidade e recomendações personalizadas baseadas em travessias de grafo.

Nome: Antônio Irineu Filho - 509916  
Nome: Carlos Eduardo Moura Santos - 514072

---

## 1. Visão Geral e Arquitetura

A solução utiliza um banco de dados orientado a grafos (**Neo4j**) como núcleo de armazenamento e consulta, integrado a uma camada de serviços em **Python** por meio do driver oficial `neo4j` via protocolo `Bolt`.

Principais capacidades atendidas:
* **Esquema flexível:** novos tipos de nós e relacionamentos podem ser incorporados sem redesenhar a estrutura existente.
* **Propriedades temporais e contextuais:** relacionamentos registram metadados como `timestamp`, `reaction`, `role`, `context` e `duration_sec`.
* **Consultas com respeito à privacidade:** recomendações filtram automaticamente usuários bloqueados (`BLOCKED`) e silenciados (`MUTED`).
* **Mecanismo de recomendação em tempo real:** travessias em grafo para sugerir amigos, comunidades e publicações relevantes.

---

## 2. Estrutura do Projeto

```text
x4good/
├── db.py          # Gerenciamento da conexão Bolt e execução de queries Cypher
├── schema.py      # Criação das 12 constraints de unicidade e índices automáticos
├── services.py    # Implementação dos requisitos funcionais (usuários, conteúdo e recomendações)
├── seed.py        # Script de carga inicial com os 11 tipos de nós e interações de teste
├── main.py        # Interface interativa de linha de comando (CLI)
└── README.md      # Documentação técnica do projeto
```

---

## 3. Modelo de Dados em Grafo

### 3.1 Tipos de Nós (11 Entidades)

| Tipo de Nó | Identificador Único | Descrição |
| :--- | :--- | :--- |
| `User` | `id`, `email` | Usuário da plataforma |
| `Post` | `id` | Conteúdo publicado |
| `Comment` | `id` | Comentários de usuários |
| `Community` | `id` | Grupos de usuários |
| `Topic` | `name` | Categoria de assunto |
| `Hashtag` | `tag` | Marcador de conteúdo |
| `Event` | `id` | Evento on-line ou virtual |
| `Device` | `id` | Dispositivo utilizado pelo usuário |
| `Location` | `id` | Localização geográfica |
| `Media` | `id` | Imagens, vídeos e conteúdos multimídia |
| `Advertisement` | `id` | Conteúdo patrocinado |

### 3.2 Tipos de Relacionamentos Direcionados

| Relacionamento | Padrão no Grafo | Propriedades Contextuais / Temporais |
| :--- | :--- | :--- |
| `FOLLOWS` | `(:User)-[:FOLLOWS]->(:User)` | `timestamp` |
| `FRIEND_OF` | `(:User)-[:FRIEND_OF]->(:User)` | `timestamp` (mútuo/bidirecional) |
| `LIKES` | `(:User)-[:LIKES]->(:Post)` | `timestamp`, `reaction` |
| `SHARES` | `(:User)-[:SHARES]->(:Post)` | `timestamp`, `context` |
| `COMMENTS_ON` | `(:User\|:Comment)-[:COMMENTS_ON]->(:Post)` | `timestamp` |
| `POSTED` | `(:User)-[:POSTED]->(:Post\|:Comment)` | `timestamp` |
| `MEMBER_OF` | `(:User)-[:MEMBER_OF]->(:Community)` | `timestamp`, `role` |
| `TAGGED_IN` | `(:User)-[:TAGGED_IN]->(:Post)` | `timestamp` |
| `BLOCKED` | `(:User)-[:BLOCKED]->(:User)` | `timestamp` |
| `MUTED` | `(:User)-[:MUTED]->(:User)` | `timestamp` |
| `VIEWED` | `(:User)-[:VIEWED]->(:Post\|:Advertisement)` | `timestamp`, `duration_sec` |
| `RECOMMENDED` | `(:User)-[:RECOMMENDED]->(:Post)` | `timestamp`, `score` |
| `SIMILAR_TO` | `(:Post)-[:SIMILAR_TO]->(:Post)` | `timestamp`, `score` |
| `HAS_TOPIC` | `(:Post)-[:HAS_TOPIC]->(:Topic)` | — |
| `USES_DEVICE` | `(:User)-[:USES_DEVICE]->(:Device)` | `last_used` |
| `LOCATED_IN` | `(:User)-[:LOCATED_IN]->(:Location)` | `timestamp` |

---

## 4. Principais Consultas Cypher Implementadas

### 4.1 Integridade (Exemplo de Constraints em `schema.py`)
```cypher
CREATE CONSTRAINT user_id_unique IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE;
CREATE CONSTRAINT user_email_unique IF NOT EXISTS FOR (u:User) REQUIRE u.email IS UNIQUE;
CREATE CONSTRAINT post_id_unique IF NOT EXISTS FOR (p:Post) REQUIRE p.id IS UNIQUE;
```

### 4.2 Recomendação de Amigos (Amigos em Comum + Privacidade)
```cypher
MATCH (u:User {id: $user_id})-[:FRIEND_OF|FOLLOWS]->(mid:User)-[:FRIEND_OF|FOLLOWS]->(rec:User)
WHERE u <> rec
  AND NOT (u)-[:FRIEND_OF]->(rec)
  AND NOT (u)-[:BLOCKED]-(rec)
  AND NOT (u)-[:MUTED]->(rec)
RETURN rec.id AS id, rec.name AS name, count(DISTINCT mid) AS conexoes_em_comum
ORDER BY conexoes_em_comum DESC
LIMIT $limit
```

### 4.3 Recomendação de Comunidades
```cypher
MATCH (u:User {id: $user_id})-[:FRIEND_OF|FOLLOWS]->(other:User)-[:MEMBER_OF]->(c:Community)
WHERE NOT (u)-[:MEMBER_OF]->(c)
  AND NOT (u)-[:BLOCKED]-(other)
RETURN c.id AS id, c.name AS community, count(DISTINCT other) AS conhecidos_na_comunidade
ORDER BY conhecidos_na_comunidade DESC
LIMIT $limit
```

### 4.4 Recomendação de Conteúdo (Com Filtro de Bloqueio e Silenciamento)
```cypher
MATCH (u:User {id: $user_id})-[:FOLLOWS]->(followed:User)-[:LIKES]->(p:Post)
MATCH (author:User)-[:POSTED]->(p)
WHERE NOT (u)-[:LIKES]->(p)
  AND NOT (u)-[:POSTED]->(p)
  AND NOT (u)-[:BLOCKED]-(author)
  AND NOT (u)-[:MUTED]->(author)
  AND NOT (u)-[:BLOCKED]-(followed)
RETURN p.id AS post_id, p.content AS content, author.name AS autor, count(DISTINCT followed) AS relevancia
ORDER BY relevancia DESC
LIMIT $limit
```

---

## 5. Como Executar o Projeto

### Pré-requisitos
* Python 3.10+
* Neo4j Desktop (ou instância Neo4j rodando em `bolt://localhost:7687`)

### Passo a Passo
1. Inicie a instância `X4Good` no **Neo4j Desktop**.
2. Configure a senha no arquivo `db.py` na constante `AUTH = ("neo4j", "SUA_SENHA")`.
3. Crie e ative o ambiente virtual e instale o driver oficial:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   pip install neo4j
   ```
4. Crie as constraints do modelo no banco:
   ```bash
   python schema.py
   ```
5. Popule o banco com o cenário de teste:
   ```bash
   python seed.py
   ```
6. Execute o menu interativo:
   ```bash
   python main.py
   ```

---

## 6. Visualização do Grafo no Neo4j

Para inspecionar visualmente os nós e relacionamentos criados após rodar `seed.py`, abra a aba **Query** no Neo4j Desktop e execute:

```cypher
MATCH (n)-[r]->(m)
RETURN n, r, m
```