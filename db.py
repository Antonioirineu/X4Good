from neo4j import GraphDatabase

URI = "bolt://localhost:7687"  # endereço de conexão 
AUTH = ("neo4j", "x4good0irineu")  

class Neo4jConnection: 
    def __init__(self, uri=URI, auth=AUTH): 
        self.driver = GraphDatabase.driver(uri, auth=auth)

    def close(self): 
        self.driver.close()

    def verify(self):
        self.driver.verify_connectivity()
        print("Conexão com o Neo4j (X4Good) realizada com sucesso!")

    def run_query(self, query, parameters=None):
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]

if __name__ == "__main__":
    conn = Neo4jConnection()
    try:
        conn.verify()
    finally:
        conn.close()