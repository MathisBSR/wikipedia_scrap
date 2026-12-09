from neo4j import GraphDatabase, RoutingControl



import os
from dotenv import load_dotenv
load_dotenv()

URI = "neo4j://localhost:7687"
AUTH = ("neo4j",  os.getenv("PASSWD"))




with GraphDatabase.driver(URI, auth=AUTH, database="wiki-scrap") as driver:
    result = driver.execute_query(
        """
        MATCH (a:Article {read: true})
        WITH a
        ORDER BY rand()
        LIMIT 1
    
        MATCH (b:Article {read: true})
        WITH a, b
        ORDER BY rand()
        LIMIT 1
        

        OPTIONAL MATCH p = shortestPath((b)-[:LINKED*]->(a))
        RETURN a, b, p
        """
    )
    

    record = result.records[0]
    path = record["p"]

    nodes = path.nodes
    if len(nodes) != 2:
        print("Nodes in path:")
        for n in nodes:
            print(n["name"])
    else:
        print("direct")

