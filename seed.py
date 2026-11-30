from db import Neo4jConnection
from services import X4GoodService


def seed_database():
    conn = Neo4jConnection()
    svc = X4GoodService(conn)

    try:
        # Limpa dados antigos para evitar duplicidade ao rodar novamente
        conn.run_query("MATCH (n) DETACH DELETE n")
        print("Banco limpo. Inserindo dados do X4Good...")

        # 1. Usuários
        svc.create_user("u1", "Ana", "ana@x4good.com", "Entusiasta de dados e IA")
        svc.create_user("u2", "Bruno", "bruno@x4good.com", "Dev Python e Grafos")
        svc.create_user("u3", "Carla", "carla@x4good.com", "Pesquisadora de ML")
        svc.create_user("u4", "Diego", "diego@x4good.com", "Engenheiro de Dados")
        svc.create_user("u5", "Elena", "elena@x4good.com", "Arquiteta de Software")
        svc.create_user("u6", "Fábio", "fabio@x4good.com", "Conta bloqueada pela Ana")

        # 2. Localizações e Dispositivos
        svc.set_user_location("u1", "loc1", "Fortaleza", "Brasil")
        svc.set_user_location("u2", "loc1", "Fortaleza", "Brasil")
        svc.set_user_location("u3", "loc2", "São Paulo", "Brasil")
        svc.set_user_device("u1", "dev1", "Smartphone Android")
        svc.set_user_device("u2", "dev2", "Notebook Windows")

        # 3. Relações Sociais (FOLLOWS, FRIEND_OF, BLOCKED, MUTED)
        svc.add_friend("u1", "u2")
        svc.follow_user("u1", "u2")
        svc.follow_user("u1", "u3")
        svc.add_friend("u2", "u4")
        svc.follow_user("u2", "u5")
        svc.follow_user("u2", "u6")
        svc.follow_user("u3", "u4")
        svc.block_user("u1", "u6")   # Ana bloqueia Fábio (teste de privacidade)
        svc.mute_user("u2", "u6")

        # 4. Comunidades (MEMBER_OF)
        svc.join_community("u1", "c1", "Ciência de Dados Brasil", role="admin")
        svc.join_community("u2", "c1", "Ciência de Dados Brasil")
        svc.join_community("u2", "c2", "IA Generativa")
        svc.join_community("u3", "c2", "IA Generativa")
        svc.join_community("u3", "c3", "Grafos e Neo4j")

        # 5. Publicações, Tópicos, Hashtags e Mídia (POSTED, HAS_TOPIC, etc.)
        svc.create_post(
            "u2", "p1", "Primeiros passos com Neo4j e Python!",
            topic="Banco de Dados", hashtags=["#neo4j", "#python"],
            media_id="m1", media_url="https://x4good.com/media/grafo.png"
        )
        svc.create_post(
            "u4", "p2", "Como escalar recomendações em tempo real com grafos.",
            topic="Inteligência Artificial", hashtags=["#ia", "#grafos"]
        )
        svc.create_post(
            "u5", "p3", "Arquitetura distribuída para redes sociais modernas.",
            topic="Arquitetura", hashtags=["#cloud", "#escala"]
        )
        svc.create_post(
            "u6", "p4", "Post de usuário bloqueado (não deve aparecer para Ana).",
            topic="Geral", hashtags=["#teste"]
        )

        # 6. Interações (LIKES, COMMENTS_ON, SHARES, TAGGED_IN, VIEWED)
        svc.like_post("u1", "p1", reaction="love")
        svc.like_post("u2", "p2", reaction="insightful")
        svc.like_post("u3", "p2", reaction="love")
        svc.like_post("u3", "p3", reaction="like")
        svc.like_post("u3", "p4", reaction="like")

        svc.comment_post("u1", "p1", "cm1", "Excelente conteúdo, Bruno!")
        svc.share_post("u2", "p2", context="feed")
        svc.tag_user_in_post("u1", "p1")
        svc.view_post("u1", "p1", duration_sec=45)

        # 7. Entidades e relacionamentos complementares da especificação
        # (Event, Advertisement, RECOMMENDED, SIMILAR_TO)
        conn.run_query("""
        MERGE (e:Event {id: "ev1", title: "Summit X4Good IA 2026", mode: "online"})
        MERGE (ad:Advertisement {id: "ad1", title: "Curso Avançado de Cypher", sponsor: "X4Good Ads"})
        WITH e, ad
        MATCH (u1:User {id: "u1"}), (u3:User {id: "u3"}), (p2:Post {id: "p2"}), (p3:Post {id: "p3"})
        MERGE (u1)-[:ATTENDS {timestamp: datetime()}]->(e)
        MERGE (u1)-[:VIEWED {timestamp: datetime(), duration_sec: 5}]->(ad)
        MERGE (u1)-[:RECOMMENDED {score: 0.92, timestamp: datetime()}]->(p2)
        MERGE (p2)-[:SIMILAR_TO {score: 0.85, timestamp: datetime()}]->(p3)
        """)

        print("Base de dados populada com sucesso!")
    finally:
        conn.close()


if __name__ == "__main__":
    seed_database()