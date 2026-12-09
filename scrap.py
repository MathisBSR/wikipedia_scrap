import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin,unquote, quote
from datetime import datetime, date
import calendar
import time
import random

from neo4j import GraphDatabase, RoutingControl


import os
from dotenv import load_dotenv
load_dotenv()

URI = "neo4j://localhost:7687"
AUTH = ("neo4j",  os.getenv("PASSWD"))




namespaces = ["Utilisateur", "Wikipédia", "Fichier", "MediaWiki", "Modèle", "Aide", "Catégorie", "Portail", "Projet", "Référence", "TimedText", "Module", "Event", "Discussion", "Discussion_utilisateur", "Discussion_Wikipédia", "Discussion_fichier", "Discussion_MediaWiki", "Discussion_modèle", "Discussion_aide", "Discussion_catégorie", "Discussion_Portail", "Discussion_Projet", "Discussion_Référence", "TimedText_talk", "	Discussion_module", "Event_talk", "Sujet", "Spécial", "Media"]

"""
verif namespaces : 

WITH ["Utilisateur", "Wikipédia", "Fichier", "MediaWiki", "Modèle", "Aide", "Catégorie", "Portail", "Projet", "Référence", "TimedText", "Module", "Event", "Discussion", "Discussion_utilisateur", "Discussion_Wikipédia", "Discussion_fichier", "Discussion_MediaWiki", "Discussion_modèle", "Discussion_aide", "Discussion_catégorie", "Discussion_Portail", "Discussion_Projet", "Discussion_Référence", "TimedText_talk", "	Discussion_module", "Event_talk", "Sujet", "Spécial", "Media"] AS keywords
MATCH (a:Article)
WHERE ANY(k IN keywords WHERE a.name CONTAINS k+":")
RETURN a
"""


def get_links(base_article:str):
    url = "https://fr.wikipedia.org/wiki/"+quote(base_article)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36"
    }

    response = requests.get(url, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    articles = []
    for a_tag in soup.find_all("a", href=True):
        link = a_tag["href"]
        full_link = urljoin(url, link)
        if  full_link.startswith("https://fr.wikipedia.org/wiki/"):
            article = full_link.split("https://fr.wikipedia.org/wiki/")[1].split("#")[0]
            article = unquote(article)
            if not article.startswith("#") and article != base_article and (not ":" in article or article.split(":")[0] not in namespaces):
                articles.append(article)
        


    unique_articles = set(articles)
    return unique_articles




def nb_not_read():
    with GraphDatabase.driver(URI, auth=AUTH, database="wiki-scrap") as driver:
        return driver.execute_query(
            """
            MATCH (a:Article)
            WHERE a.read = false
            RETURN count(a) AS not_read
            """
        ).records[0]["not_read"]

#while False:
while nb_not_read() != 0:
    with GraphDatabase.driver(URI, auth=AUTH, database="wiki-scrap") as driver:
        #recup un article non lu
        article = driver.execute_query(
            """
            MATCH (a:Article)
            WHERE a.read = false
            RETURN a
            ORDER BY a.views DESC
            LIMIT 1
            """
        ).records[0]["a"]

        base_article = article["name"]

        articles_name = get_links(base_article)
        articles_name = list(articles_name)

        print("")
        print("")
        print(base_article + " (vues=" + str(article["views"]) + " liens=" + str(len(articles_name)) + ")")

        """

        random.shuffle(articles_name)
        

        #regarder quels sont nouveaux pour ne pas faire des calculs de nb de vues en doubles 
        result = driver.execute_query(""""""
            MATCH (a:Article)
            WHERE a.name IN $names
            RETURN a.name AS name
        """""", parameters_={"names": articles_name})
        existing = {record["name"] for record in result.records} 
        new_articles = [name for name in articles_name if name not in existing]

        

        
        articles = []
        for article_name in articles_name:
            views = -1
            if article_name in new_articles:
                views = get_views(article_name)
            articles.append({"name": article_name, "views": views})

            driver.execute_query(
                """"""
                MERGE (parent:Article {name: $parent})
                WITH parent

                MERGE (a:Article {name: $name})
                ON CREATE SET 
                    a.read = false,
                    a.views = $views

                WITH parent, a
                MERGE (parent)-[:LINKED]->(a)
                """""",
                parameters_ = {"parent": base_article, "name": article_name, "views": views},
            )
        driver.execute_query(
            """"""
            MERGE (parent:Article {name: $parent})
            SET parent.read = true
            """""",
            parameters_ = {"parent": base_article, "name": article_name, "views": views},
        )
        """

        


        #ajouts lien en faisant attention ne ne pas écraser les liens existant (ne pas toucher au read si deja set)
        driver.execute_query(
            """
            MERGE (parent:Article {name: $parent})
            SET parent.read = true
            WITH parent

            UNWIND $articles_name AS name
            MERGE (a:Article {name: name})
            ON CREATE SET 
                a.read = false,
                a.views = -1

            WITH parent, a
            MERGE (parent)-[:LINKED]->(a)
            """,
            parameters_ = {"parent": base_article, "articles_name": articles_name},
        )

        print("fin")
    



def start():
    ## /!\ Le start ne fonctionne plus car il get_views a chaque article
    with GraphDatabase.driver(URI, auth=AUTH, database="wiki-scrap") as driver:
        base_article = ""
        articles_name = get_links(base_article)
        articles_name = list(articles_name)
        
        articles_views = []
        for arcticle in articles_name:
            print(arcticle)
            articles_views.append(get_views(arcticle))


        driver.execute_query(
            """
            MERGE (parent:Article {name: $parent, read: true})
            WITH parent, $articles_name as names, $articles_views as views
            UNWIND range(0, size(names)-1) AS i
            MERGE (a:Article {name: names[i], views: views[i], read: false})
            WITH parent, a
            MERGE (parent)-[:LINKED]->(a)
            RETURN parent, a
            """,

            parameters_ = {"parent": base_article, "articles_name": articles_name, "articles_views": articles_views},
        )

#start()
