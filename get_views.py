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



def get_views(article):
    time.sleep(0.2)
    today = date.today()
    if today.month == 1:
        prev_month = 12
        year = today.year - 1
    else:
        prev_month = today.month - 1
        year = today.year
    start = date(year, prev_month, 1).strftime("%Y%m%d")
    end = date(year, prev_month, calendar.monthrange(year, prev_month)[1]).strftime("%Y%m%d")
    url = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/fr.wikipedia/all-access/user/" + quote(article, safe="") + "/monthly/" + str(start) + "/" + str(end)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers)
    
    if response.status_code == 429:
        print("pause surcharge api")
        print("")
        time.sleep(10)
        return get_views(article)
        
    try:
        json = response.json()
    except ValueError as e:
        print("Erreur détectée :", e)
        print("Pb json")
        print("reponse : ")
        print(response)
    
    if "items" in json:
        return json["items"][0]["views"]
    elif "detail" in json and json["detail"] == "The date(s) you used are valid, but we either do not have data for those date(s), or the project you asked for is not loaded yet. Please check documentation for more information":
        return 0
    elif "title" in json and json["title"] == "Not found.":
        print("pb bizzar not found")
        return get_views(article)
    else:
        print(json)
        raise ValueError("Pb api wiki : " + url + " ")

with GraphDatabase.driver(URI, auth=AUTH, database="wiki-scrap") as driver:
    while True:
        article = driver.execute_query(
            """
            MATCH (a:Article)
            WHERE a.views = -1
            RETURN a
            ORDER BY rand()
            LIMIT 1
            """  
        ).records[0]["a"]

        name = article["name"]
        print(name)

        views = get_views(name)
        print(views)


        driver.execute_query(
            """
            MATCH (a:Article {name: $name})
            SET a.views = $views
            
            """,
            parameters_ = {"name": name, "views": views},
        )
        print("")