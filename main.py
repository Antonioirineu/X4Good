from db import Neo4jConnection
from services import X4GoodService
from seed import seed_database


def exibir_menu():
    print("\n" + "=" * 55)
    print("             X4Good - Menu Interativo (Neo4j)")
    print("=" * 55)
    print(" [GERENCIAMENTO DE USUÁRIOS]")
    print("  1. Cadastrar usuário")
    print("  2. Atualizar perfil de usuário")
    print("  3. Seguir usuário (FOLLOWS)")
    print("  4. Adicionar amigo (FRIEND_OF)")
    print("  5. Bloquear usuário (BLOCKED)")
    print("  6. Entrar em comunidade (MEMBER_OF)")
    print("\n [GERENCIAMENTO DE CONTEÚDO]")
    print("  7. Criar publicação (POSTED)")
    print("  8. Curtir publicação (LIKES)")
    print("  9. Comentar publicação (COMMENTS_ON)")
    print(" 10. Compartilhar publicação (SHARES)")
    print(" 11. Marcar usuário em publicação (TAGGED_IN)")
    print("\n [MECANISMO DE RECOMENDAÇÃO]")
    print(" 12. Recomendar amigos")
    print(" 13. Recomendar comunidades")
    print(" 14. Recomendar conteúdo")
    print("\n [UTILITÁRIOS]")
    print(" 15. Listar usuários e posts cadastrados")
    print(" 16. Resetar e popular banco com dados de teste (seed)")
    print("  0. Sair")
    print("=" * 55)


def main():
    conn = Neo4jConnection()
    svc = X4GoodService(conn)

    msg_bloqueio = "Operação não permitida: verifique os IDs ou se há bloqueio entre os usuários."

    try:
        while True:
            exibir_menu()
            opcao = input("Escolha uma opção: ").strip()

            try:
                if opcao == "1":
                    uid = input("ID do usuário (ex: u7): ").strip()
                    name = input("Nome: ").strip()
                    email = input("Email: ").strip()
                    bio = input("Bio (opcional): ").strip()
                    res = svc.create_user(uid, name, email, bio)
                    print("Usuário salvo:", res)

                elif opcao == "2":
                    uid = input("ID do usuário: ").strip()
                    name = input("Novo nome (Enter para manter): ").strip() or None
                    bio = input("Nova bio (Enter para manter): ").strip() or None
                    res = svc.update_user_profile(uid, name, bio)
                    if res:
                        print("Perfil atualizado:", res)
                    else:
                        print("Operação não realizada: usuário não encontrado.")

                elif opcao == "3":
                    u1 = input("ID de quem vai seguir: ").strip()
                    u2 = input("ID de quem será seguido: ").strip()
                    res = svc.follow_user(u1, u2)
                    if res:
                        print("Seguimento registrado:", res)
                    else:
                        print(msg_bloqueio)

                elif opcao == "4":
                    u1 = input("ID do usuário 1: ").strip()
                    u2 = input("ID do usuário 2: ").strip()
                    res = svc.add_friend(u1, u2)
                    if res:
                        print("Amizade criada:", res)
                    else:
                        print(msg_bloqueio)

                elif opcao == "5":
                    u1 = input("ID de quem vai bloquear: ").strip()
                    u2 = input("ID de quem será bloqueado: ").strip()
                    res = svc.block_user(u1, u2)
                    if res:
                        print("Bloqueio aplicado:", res)
                    else:
                        print("Operação não realizada: verifique os IDs informados.")

                elif opcao == "6":
                    uid = input("ID do usuário: ").strip()
                    cid = input("ID da comunidade (ex: c4): ").strip()
                    cname = input("Nome da comunidade: ").strip()
                    role = input("Papel (member/admin) [member]: ").strip() or "member"
                    res = svc.join_community(uid, cid, cname, role)
                    if res:
                        print("Vínculo criado:", res)
                    else:
                        print("Operação não realizada: usuário não encontrado.")

                elif opcao == "7":
                    uid = input("ID do autor: ").strip()
                    pid = input("ID do post (ex: p5): ").strip()
                    content = input("Texto da publicação: ").strip()
                    topic = input("Tópico (opcional): ").strip() or None
                    tags_raw = input("Hashtags separadas por vírgula (opcional): ").strip()
                    hashtags = [t.strip() for t in tags_raw.split(",") if t.strip()] if tags_raw else []
                    res = svc.create_post(uid, pid, content, topic=topic, hashtags=hashtags)
                    if res:
                        print("Post criado:", res)
                    else:
                        print("Operação não realizada: autor não encontrado.")

                elif opcao == "8":
                    uid = input("ID do usuário: ").strip()
                    pid = input("ID do post: ").strip()
                    reaction = input("Reação (love/like/insightful) [love]: ").strip() or "love"
                    res = svc.like_post(uid, pid, reaction)
                    if res:
                        print("Curtida registrada:", res)
                    else:
                        print(msg_bloqueio)

                elif opcao == "9":
                    uid = input("ID do usuário: ").strip()
                    pid = input("ID do post: ").strip()
                    cmid = input("ID do comentário (ex: cm2): ").strip()
                    text = input("Texto do comentário: ").strip()
                    res = svc.comment_post(uid, pid, cmid, text)
                    if res:
                        print("Comentário registrado:", res)
                    else:
                        print(msg_bloqueio)

                elif opcao == "10":
                    uid = input("ID do usuário: ").strip()
                    pid = input("ID do post: ").strip()
                    context = input("Contexto (feed/story/dm) [feed]: ").strip() or "feed"
                    res = svc.share_post(uid, pid, context)
                    if res:
                        print("Compartilhamento registrado:", res)
                    else:
                        print(msg_bloqueio)

                elif opcao == "11":
                    uid = input("ID do usuário a marcar: ").strip()
                    pid = input("ID do post: ").strip()
                    res = svc.tag_user_in_post(uid, pid)
                    if res:
                        print("Marcação registrada:", res)
                    else:
                        print(msg_bloqueio)

                elif opcao == "12":
                    uid = input("ID do usuário para recomendações (ex: u1): ").strip()
                    recs = svc.recommend_friends(uid)
                    if not recs:
                        print("Nenhuma recomendação de amigo encontrada.")
                    for r in recs:
                        print(f" - {r['name']} ({r['id']}) | Conexões em comum: {r['conexoes_em_comum']}")

                elif opcao == "13":
                    uid = input("ID do usuário para recomendações (ex: u1): ").strip()
                    recs = svc.recommend_communities(uid)
                    if not recs:
                        print("Nenhuma recomendação de comunidade encontrada.")
                    for r in recs:
                        print(f" - {r['community']} ({r['id']}) | Conhecidos: {r['conhecidos_na_comunidade']}")

                elif opcao == "14":
                    uid = input("ID do usuário para recomendações (ex: u1): ").strip()
                    recs = svc.recommend_content(uid)
                    if not recs:
                        print("Nenhuma recomendação de conteúdo encontrada.")
                    for r in recs:
                        print(f" - [{r['post_id']}] \"{r['content']}\" (Autor: {r['autor']} | Relevância: {r['relevancia']})")

                elif opcao == "15":
                    users = conn.run_query("MATCH (u:User) RETURN u.id AS id, u.name AS name ORDER BY u.id")
                    posts = conn.run_query("MATCH (p:Post) RETURN p.id AS id, p.content AS content ORDER BY p.id")
                    print("\nUsuários:")
                    for u in users:
                        print(f" - {u['id']}: {u['name']}")
                    print("\nPublicações:")
                    for p in posts:
                        print(f" - {p['id']}: {p['content']}")

                elif opcao == "16":
                    seed_database()

                elif opcao == "0":
                    print("Encerrando o X4Good...")
                    break

                else:
                    print("Opção inválida. Tente novamente.")

            except Exception as e:
                print(f"Erro ao executar operação: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()