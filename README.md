# Projet : Exploration du graphe Wikipédia

## Description

Ce projet Python permet de construire un graphe représentant les liens entre les différentes pages Wikipédia afin de trouver le plus court chemin entre deux articles.

Le fonctionnement du projet se déroule en plusieurs étapes :

1. **Récupération des vues des articles (`get_views.py`)**

   Le programme `get_views.py` utilise l'API Wikipédia pour récupérer le nombre de vues des articles. Ces données permettent d'identifier les pages les plus consultées.

2. **Construction du graphe (`scrap.py`)**

   Le programme `scrap.py` parcourt les pages Wikipédia les plus vues qui n'ont pas encore été analysées. Il récupère les liens présents dans chaque article et ajoute les pages correspondantes au graphe.

   Chaque page Wikipédia représente un sommet et chaque lien entre deux pages représente une arête dans le graphe.

3. **Recherche du plus court chemin (`chemin.py`)**

   Une fois le graphe construit, le programme `chemin.py` permet de rechercher le plus court chemin entre deux pages Wikipédia.

## ⚠️ État actuel du projet

**Attention : le scraping des pages Wikipédia ne fonctionne actuellement plus correctement.**

Wikipédia a renforcé ses protections contre les robots et les requêtes automatisées. Ces protections empêchent le programme `scrap.py` de récupérer correctement le contenu des pages et les liens qu'elles contiennent.


## Technologies utilisées

- **Python** : langage de programmation utilisé pour le projet.
- **API Wikipédia** : récupération des statistiques de consultation des articles.
- **Web scraping** : extraction des liens présents dans les pages Wikipédia.
- **Neo4j** : base de données graphe utilisée pour stocker les pages et leurs relations.
- **Théorie des graphes** : représentation des relations entre les articles et recherche de chemins.

## Installation et configuration

### 1. Cloner le projet

```bash
git clone <url-du-depot>
cd <nom-du-projet>
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Configurer la base de données Neo4j

Le projet utilise une base de données Neo4j pour stocker le graphe des pages Wikipédia.

Avant de lancer les programmes, il faut créer un fichier `.env` à la racine du projet contenant le mot de passe de la base de données Neo4j.

Contenu du fichier `.env` :

```env
PASSWD=votre_mot_de_passe_neo4j
```


## Fichiers du projet

| Fichier | Description |
|---|---|
| `get_views.py` | Récupère les statistiques de vues des articles Wikipédia grâce à l'API. |
| `scrap.py` | Analyse les pages Wikipédia et construit progressivement le graphe des liens. |
| `chemin.py` | Recherche le plus court chemin entre deux pages du graphe. |
