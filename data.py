
from neo4j import GraphDatabase, RoutingControl




import os
from dotenv import load_dotenv
load_dotenv()


print(os.getenv("PASSWD"))

URI = "neo4j://localhost:7687"
AUTH = ("neo4j",  os.getenv("PASSWD"))






with GraphDatabase.driver(URI, auth=AUTH, database="wiki-scrap") as driver:
    read = driver.execute_query(
        """
        MATCH (a:Article) WHERE a.read = TRUE RETURN count(a) as read
        """  
    ).records[0]["read"]

    get_views = driver.execute_query(
        """
        MATCH (a:Article) WHERE NOT a.views = -1 RETURN count(a) as get_views
        """  
    ).records[0]["get_views"]

    total = driver.execute_query(
        """
        MATCH (a:Article) RETURN count(a) as total
        """  
    ).records[0]["total"]


    print("Articles lu : " + str(read))
    print("Articles vues récupérées : " + str(get_views))
    print("Articles trouvées : " + str(total))