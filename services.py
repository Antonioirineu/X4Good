from db import Neo4jConnection


class X4GoodService:
    def __init__(self, conn: Neo4jConnection):
        self.conn = conn

    # ==========================================================
    # 3.1 GERENCIAMENTO DE USUÁRIOS
    # ==========================================================

    def create_user(self, user_id: str, name: str, email: str, bio: str = ""):
        query = """
        CREATE (u:User {
            id: $id,
            name: $name,
            email: $email,
            bio: $bio,
            created_at: datetime()
        })
        RETURN u.id AS id, u.name AS name, u.email AS email
        """
        return self.conn.run_query(
            query, {"id": user_id, "name": name, "email": email, "bio": bio}
        )

    def update_user_profile(self, user_id: str, name: str = None, bio: str = None):
        query = """
        MATCH (u:User {id: $id})
        SET u.name = coalesce($name, u.name),
            u.bio = coalesce($bio, u.bio),
            u.updated_at = datetime()
        RETURN u.id AS id, u.name AS name, u.bio AS bio
        """
        return self.conn.run_query(query, {"id": user_id, "name": name, "bio": bio})

    def set_user_location(self, user_id: str, location_id: str, city: str, country: str):
        query = """
        MATCH (u:User {id: $user_id})
        MERGE (l:Location {id: $location_id})
        SET l.city = $city, l.country = $country
        MERGE (u)-[r:LOCATED_IN]->(l)
        SET r.timestamp = datetime()
        RETURN u.name AS user, l.city AS city
        """
        return self.conn.run_query(
            query,
            {
                "user_id": user_id,
                "location_id": location_id,
                "city": city,
                "country": country,
            },
        )

    def set_user_device(self, user_id: str, device_id: str, device_type: str):
        query = """
        MATCH (u:User {id: $user_id})
        MERGE (d:Device {id: $device_id})
        SET d.type = $device_type
        MERGE (u)-[r:USES_DEVICE]->(d)
        SET r.last_used = datetime()
        RETURN u.name AS user, d.type AS device
        """
        return self.conn.run_query(
            query,
            {"user_id": user_id, "device_id": device_id, "device_type": device_type},
        )

    def follow_user(self, follower_id: str, target_id: str):
        query = """
        MATCH (u1:User {id: $follower_id}), (u2:User {id: $target_id})
        WHERE u1 <> u2
          AND NOT (u1)-[:BLOCKED]-(u2)
        MERGE (u1)-[r:FOLLOWS]->(u2)
        SET r.timestamp = datetime()
        RETURN u1.name AS follower, u2.name AS following
        """
        return self.conn.run_query(
            query, {"follower_id": follower_id, "target_id": target_id}
        )

    def add_friend(self, user1_id: str, user2_id: str):
        # Amizade mútua representada nas duas direções
        query = """
        MATCH (u1:User {id: $u1}), (u2:User {id: $u2})
        WHERE u1 <> u2
          AND NOT (u1)-[:BLOCKED]-(u2)
        MERGE (u1)-[r1:FRIEND_OF]->(u2)
        SET r1.timestamp = datetime()
        MERGE (u2)-[r2:FRIEND_OF]->(u1)
        SET r2.timestamp = datetime()
        RETURN u1.name AS user1, u2.name AS user2
        """
        return self.conn.run_query(query, {"u1": user1_id, "u2": user2_id})

    def block_user(self, user_id: str, target_id: str):
        # Ao bloquear, remove também seguimento e amizade existentes
        query = """
        MATCH (u1:User {id: $user_id}), (u2:User {id: $target_id})
        WHERE u1 <> u2
        OPTIONAL MATCH (u1)-[f:FOLLOWS|FRIEND_OF]-(u2)
        DELETE f
        MERGE (u1)-[b:BLOCKED]->(u2)
        SET b.timestamp = datetime()
        RETURN u1.name AS user, u2.name AS blocked
        """
        return self.conn.run_query(
            query, {"user_id": user_id, "target_id": target_id}
        )

    def mute_user(self, user_id: str, target_id: str):
        query = """
        MATCH (u1:User {id: $user_id}), (u2:User {id: $target_id})
        WHERE u1 <> u2
        MERGE (u1)-[m:MUTED]->(u2)
        SET m.timestamp = datetime()
        RETURN u1.name AS user, u2.name AS muted
        """
        return self.conn.run_query(
            query, {"user_id": user_id, "target_id": target_id}
        )

    def join_community(
        self, user_id: str, community_id: str, name: str, role: str = "member"
    ):
        query = """
        MATCH (u:User {id: $user_id})
        MERGE (c:Community {id: $community_id})
        SET c.name = $name
        MERGE (u)-[r:MEMBER_OF]->(c)
        SET r.timestamp = datetime(), r.role = $role
        RETURN u.name AS user, c.name AS community
        """
        return self.conn.run_query(
            query,
            {
                "user_id": user_id,
                "community_id": community_id,
                "name": name,
                "role": role,
            },
        )

    # ==========================================================
    # 3.2 GERENCIAMENTO DE CONTEÚDO
    # ==========================================================

    def create_post(
        self,
        user_id: str,
        post_id: str,
        content: str,
        topic: str = None,
        hashtags: list = None,
        media_id: str = None,
        media_url: str = None,
    ):
        query = """
        MATCH (u:User {id: $user_id})
        CREATE (p:Post {
            id: $post_id,
            content: $content,
            created_at: datetime()
        })
        CREATE (u)-[:POSTED {timestamp: datetime()}]->(p)
        WITH p
        FOREACH (_ IN CASE WHEN $topic IS NOT NULL THEN [1] ELSE [] END |
            MERGE (t:Topic {name: $topic})
            MERGE (p)-[:HAS_TOPIC]->(t)
        )
        FOREACH (tag IN coalesce($hashtags, []) |
            MERGE (h:Hashtag {tag: tag})
            MERGE (p)-[:HAS_HASHTAG]->(h)
        )
        FOREACH (_ IN CASE WHEN $media_id IS NOT NULL THEN [1] ELSE [] END |
            MERGE (m:Media {id: $media_id})
            SET m.url = $media_url
            MERGE (p)-[:HAS_MEDIA]->(m)
        )
        RETURN p.id AS post_id, p.content AS content
        """
        return self.conn.run_query(
            query,
            {
                "user_id": user_id,
                "post_id": post_id,
                "content": content,
                "topic": topic,
                "hashtags": hashtags or [],
                "media_id": media_id,
                "media_url": media_url,
            },
        )

    def like_post(self, user_id: str, post_id: str, reaction: str = "love"):
        query = """
        MATCH (u:User {id: $user_id}), (author:User)-[:POSTED]->(p:Post {id: $post_id})
        WHERE NOT (u)-[:BLOCKED]-(author)
        MERGE (u)-[r:LIKES]->(p)
        SET r.timestamp = datetime(), r.reaction = $reaction
        RETURN u.name AS user, p.id AS post_id, r.reaction AS reaction
        """
        return self.conn.run_query(
            query, {"user_id": user_id, "post_id": post_id, "reaction": reaction}
        )

    def comment_post(self, user_id: str, post_id: str, comment_id: str, text: str):
        query = """
        MATCH (u:User {id: $user_id}), (author:User)-[:POSTED]->(p:Post {id: $post_id})
        WHERE NOT (u)-[:BLOCKED]-(author)
        CREATE (c:Comment {
            id: $comment_id,
            text: $text,
            created_at: datetime()
        })
        CREATE (u)-[:POSTED {timestamp: datetime()}]->(c)
        CREATE (c)-[:COMMENTS_ON {timestamp: datetime()}]->(p)
        MERGE (u)-[r3:COMMENTS_ON]->(p)
        SET r3.timestamp = datetime()
        RETURN u.name AS user, c.text AS comment, p.id AS post_id
        """
        return self.conn.run_query(
            query,
            {
                "user_id": user_id,
                "post_id": post_id,
                "comment_id": comment_id,
                "text": text,
            },
        )

    def share_post(self, user_id: str, post_id: str, context: str = "feed"):
        query = """
        MATCH (u:User {id: $user_id}), (author:User)-[:POSTED]->(p:Post {id: $post_id})
        WHERE NOT (u)-[:BLOCKED]-(author)
        MERGE (u)-[r:SHARES]->(p)
        SET r.timestamp = datetime(), r.context = $context
        RETURN u.name AS user, p.id AS post_id
        """
        return self.conn.run_query(
            query, {"user_id": user_id, "post_id": post_id, "context": context}
        )

    def tag_user_in_post(self, user_id: str, post_id: str):
        query = """
        MATCH (u:User {id: $user_id}), (author:User)-[:POSTED]->(p:Post {id: $post_id})
        WHERE NOT (u)-[:BLOCKED]-(author)
        MERGE (u)-[r:TAGGED_IN]->(p)
        SET r.timestamp = datetime()
        RETURN u.name AS tagged_user, p.id AS post_id
        """
        return self.conn.run_query(query, {"user_id": user_id, "post_id": post_id})

    def view_post(self, user_id: str, post_id: str, duration_sec: int = 10):
        query = """
        MATCH (u:User {id: $user_id}), (author:User)-[:POSTED]->(p:Post {id: $post_id})
        WHERE NOT (u)-[:BLOCKED]-(author)
        MERGE (u)-[r:VIEWED]->(p)
        SET r.timestamp = datetime(), r.duration_sec = $duration_sec
        RETURN u.name AS user, p.id AS post_id
        """
        return self.conn.run_query(
            query,
            {"user_id": user_id, "post_id": post_id, "duration_sec": duration_sec},
        )

    # ==========================================================
    # 3.3 MECANISMO DE RECOMENDAÇÃO (com filtro de privacidade)
    # ==========================================================

    def recommend_friends(self, user_id: str, limit: int = 5):
        # Amigos de amigos que o usuário ainda não conhece e não bloqueou
        query = """
        MATCH (u:User {id: $user_id})-[:FRIEND_OF|FOLLOWS]->(mid:User)-[:FRIEND_OF|FOLLOWS]->(rec:User)
        WHERE u <> rec
          AND NOT (u)-[:FRIEND_OF]->(rec)
          AND NOT (u)-[:BLOCKED]-(rec)
          AND NOT (u)-[:MUTED]->(rec)
        RETURN rec.id AS id, rec.name AS name, count(DISTINCT mid) AS conexoes_em_comum
        ORDER BY conexoes_em_comum DESC
        LIMIT $limit
        """
        return self.conn.run_query(query, {"user_id": user_id, "limit": limit})

    def recommend_communities(self, user_id: str, limit: int = 5):
        # Comunidades onde amigos ou pessoas seguidas participam, mas o usuário ainda não entrou
        query = """
        MATCH (u:User {id: $user_id})-[:FRIEND_OF|FOLLOWS]->(other:User)-[:MEMBER_OF]->(c:Community)
        WHERE NOT (u)-[:MEMBER_OF]->(c)
          AND NOT (u)-[:BLOCKED]-(other)
        RETURN c.id AS id, c.name AS community, count(DISTINCT other) AS conhecidos_na_comunidade
        ORDER BY conhecidos_na_comunidade DESC
        LIMIT $limit
        """
        return self.conn.run_query(query, {"user_id": user_id, "limit": limit})

    def recommend_content(self, user_id: str, limit: int = 5):
        # Baseado no exemplo da especificação: posts curtidos por quem o usuário segue
        # e que ele ainda não curtiu, ignorando autores bloqueados ou silenciados
        query = """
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
        """
        return self.conn.run_query(query, {"user_id": user_id, "limit": limit})