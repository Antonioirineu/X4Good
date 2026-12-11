from db import Neo4jConnection

CONSTRAINTS = [
    # 11 tipos de nós especificados para o X4Good
    "CREATE CONSTRAINT user_id_unique IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE", # Garante que cada usuario tem id unico
    "CREATE CONSTRAINT user_email_unique IF NOT EXISTS FOR (u:User) REQUIRE u.email IS UNIQUE", #garante que dois usuários não possam cadastrar o mesmo
    "CREATE CONSTRAINT post_id_unique IF NOT EXISTS FOR (p:Post) REQUIRE p.id IS UNIQUE", # mesma coisa
    "CREATE CONSTRAINT comment_id_unique IF NOT EXISTS FOR (c:Comment) REQUIRE c.id IS UNIQUE", # mesma coisa
    "CREATE CONSTRAINT community_id_unique IF NOT EXISTS FOR (c:Community) REQUIRE c.id IS UNIQUE", # mesma com a comunidade
    "CREATE CONSTRAINT topic_name_unique IF NOT EXISTS FOR (t:Topic) REQUIRE t.name IS UNIQUE", # Cada topico a mesma coida
    "CREATE CONSTRAINT hashtag_tag_unique IF NOT EXISTS FOR (h:Hashtag) REQUIRE h.tag IS UNIQUE", 
    "CREATE CONSTRAINT event_id_unique IF NOT EXISTS FOR (e:Event) REQUIRE e.id IS UNIQUE",
    "CREATE CONSTRAINT device_id_unique IF NOT EXISTS FOR (d:Device) REQUIRE d.id IS UNIQUE",
    "CREATE CONSTRAINT location_id_unique IF NOT EXISTS FOR (l:Location) REQUIRE l.id IS UNIQUE",
    "CREATE CONSTRAINT media_id_unique IF NOT EXISTS FOR (m:Media) REQUIRE m.id IS UNIQUE",
    "CREATE CONSTRAINT ad_id_unique IF NOT EXISTS FOR (a:Advertisement) REQUIRE a.id IS UNIQUE",
]

def setup_schema():
    conn = Neo4jConnection()
    try:
        for query in CONSTRAINTS:
            conn.run_query(query)
        print("Todas as 12 constraints do X4Good foram criadas com sucesso!")

        # Verifica e lista as constraints criadas no banco
        criadas = conn.run_query("SHOW CONSTRAINTS YIELD name RETURN name")
        print(f"Total de constraints ativas no banco: {len(criadas)}")
    finally:
        conn.close()

if __name__ == "__main__":
    setup_schema()