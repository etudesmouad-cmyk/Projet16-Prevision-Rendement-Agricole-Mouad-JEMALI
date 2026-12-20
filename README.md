# 🌾 Projet 16 — Prévision du rendement agricole
## Plateforme Big Data de stockage, traitement, analyse et prédiction des rendements agricoles

<p align="center">
  <strong>Projet académique — Master DevOps et Cloud Computing</strong><br>
  UAE — Faculté Polydisciplinaire de Larache<br>
  Réalisé par : <strong>Mouad JEMALI</strong>
</p>

---

# Table des matières

1. [Présentation générale](#1-présentation-générale)
2. [Contexte et problématique](#2-contexte-et-problématique)
3. [Objectifs du projet](#3-objectifs-du-projet)
4. [Architecture globale de la solution](#4-architecture-globale-de-la-solution)
5. [Technologies et environnement](#5-technologies-et-environnement)
6. [Dataset et compréhension des données](#6-dataset-et-compréhension-des-données)
7. [Architecture de stockage HDFS](#7-architecture-de-stockage-hdfs)
8. [Entrepôt de données Hive](#8-entrepôt-de-données-hive)
9. [Traitement et analyse avec Apache Spark](#9-traitement-et-analyse-avec-apache-spark)
10. [Machine Learning avec Spark MLlib](#10-machine-learning-avec-spark-mllib)
11. [Comparaison des modèles](#11-comparaison-des-modèles)
12. [Importance des variables](#12-importance-des-variables)
13. [Organisation du dépôt](#13-organisation-du-dépôt)
14. [Installation et configuration](#14-installation-et-configuration)
15. [Exécution du pipeline](#15-exécution-du-pipeline)
16. [Résultats et validation](#16-résultats-et-validation)
17. [Captures d'écran](#17-captures-décran)
18. [Limites et perspectives](#18-limites-et-perspectives)
19. [Conclusion](#19-conclusion)

---

# 1. Présentation générale

Le présent projet consiste à concevoir et à mettre en œuvre une plateforme Big Data dédiée à l'analyse et à la prévision du rendement agricole.

L'objectif est de construire une chaîne de traitement complète permettant de passer de données agricoles brutes à des informations exploitables, puis à des prédictions produites par des algorithmes de Machine Learning.

La solution repose sur plusieurs technologies de l'écosystème Hadoop et Apache Spark :

- **Apache Hadoop** : infrastructure de stockage et gestion des données distribuées.
- **HDFS (Hadoop Distributed File System)** : système de fichiers distribué utilisé pour conserver les données.
- **Apache Hive** : entrepôt de données permettant d'organiser et d'interroger les données avec HiveQL.
- **Apache Spark** : moteur de calcul distribué utilisé pour les traitements analytiques.
- **Spark SQL** : module de traitement relationnel et d'analyse des données.
- **Spark MLlib** : bibliothèque de Machine Learning utilisée pour entraîner et évaluer des modèles prédictifs.
- **MySQL** : système de gestion de base de données utilisé comme support du Metastore Hive.

Le projet a été développé dans un environnement Ubuntu 24.04 exécuté sous Windows avec WSL2.

La chaîne développée couvre l'ingestion, le stockage, la structuration, l'analyse, l'entraînement des modèles et la sauvegarde des modèles obtenus.

# 2. Contexte et problématique

## 2.1 Contexte

L'agriculture dépend de nombreux facteurs : les caractéristiques des cultures, les surfaces exploitées, les conditions climatiques, les quantités d'engrais et les produits phytosanitaires utilisés.

L'exploitation de données historiques permet d'étudier les relations entre ces facteurs et les rendements agricoles observés.

Cependant, les données agricoles peuvent être volumineuses, hétérogènes et difficiles à analyser avec des outils traditionnels. Une architecture Big Data permet de structurer le stockage et de réaliser des traitements analytiques reproductibles.

## 2.2 Problématique

La problématique centrale du projet est la suivante :

> Comment concevoir une architecture Big Data capable d'ingérer, de stocker, de structurer et d'analyser des données agricoles afin de construire des modèles de Machine Learning permettant d'estimer le rendement des cultures ?

Cette problématique se décline en plusieurs questions techniques :

- Comment stocker durablement les données agricoles ?
- Comment organiser les données pour faciliter leur interrogation ?
- Comment exploiter les données avec un moteur de calcul adapté ?
- Quels facteurs présentent une importance dans les prédictions ?
- Quel modèle de régression fournit les meilleurs résultats sur un même jeu de test ?
- Comment sauvegarder et recharger un modèle entraîné ?

## 2.3 Périmètre fonctionnel

Le projet se concentre sur les fonctionnalités suivantes :

1. Acquisition d'un jeu de données agricoles historique.
2. Vérification de sa structure et de sa qualité.
3. Ingestion du fichier CSV dans HDFS.
4. Création d'une table brute et d'une table nettoyée dans Hive.
5. Partitionnement analytique par région et saison.
6. Analyse exploratoire avec Spark SQL.
7. Entraînement de modèles de régression avec Spark MLlib.
8. Comparaison des performances.
9. Sauvegarde, rechargement et validation des modèles.
10. Analyse de l'importance des variables du modèle Random Forest.

# 3. Objectifs du projet

## 3.1 Objectif général

Mettre en place une chaîne Big Data intégrée permettant d'exploiter des données agricoles historiques et d'expérimenter des techniques de prédiction du rendement.

## 3.2 Objectifs techniques

| Domaine | Objectif |
|---|---|
| Acquisition | Disposer d'un dataset agricole exploitable |
| Ingestion | Charger les données dans HDFS |
| Stockage | Organiser les données dans un espace distribué |
| Entrepôt | Créer des tables Hive structurées |
| Partitionnement | Organiser les données par région et saison |
| Analyse | Réaliser des analyses avec Spark SQL |
| Machine Learning | Construire des modèles de régression |
| Évaluation | Comparer les modèles avec des métriques communes |
| Persistance | Sauvegarder et recharger les modèles |
| Interprétation | Étudier l'importance des variables |

# 4. Architecture globale de la solution

## 4.1 Vue d'ensemble

L'architecture suit une organisation en couches. Chaque couche assure une responsabilité précise et transmet ses résultats à la couche suivante.

Les principales couches sont :

1. **Couche source** : contient le dataset agricole original.
2. **Couche d'ingestion** : transfère le fichier CSV vers HDFS.
3. **Couche stockage** : conserve les données brutes dans le système de fichiers distribué.
4. **Couche entrepôt** : utilise Hive pour nettoyer, structurer et partitionner les données.
5. **Couche traitement** : utilise Spark SQL pour les analyses.
6. **Couche Machine Learning** : entraîne et évalue les modèles prédictifs.
7. **Couche résultats** : conserve les modèles, métriques, rapports et captures d'écran.

## 4.2 Diagramme d'architecture globale

```mermaid
flowchart TB
    A["Dataset agricole CSV<br/>crop_yield.csv"]
    B["Ingestion des données<br/>Hadoop / HDFS"]
    C[("HDFS<br/>Zone de données brutes")]
    D["Apache Hive<br/>Table crop_yield_raw"]
    E["Nettoyage et transformation<br/>HiveQL"]
    F[("Hive Warehouse<br/>Table ORC partitionnée")]
    G["Apache Spark SQL<br/>Analyse exploratoire"]
    H["Préparation des variables<br/>Feature Engineering"]
    I["Spark MLlib<br/>Entraînement des modèles"]
    J["Évaluation et comparaison<br/>RMSE / MAE / R²"]
    K[("Modèles sauvegardés<br/>Random Forest / Linear Regression")]
    L["Résultats et rapports<br/>Analyses / métriques / captures"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    G --> L
    H --> I
    I --> J
    J --> K
    J --> L
    K --> L
```

## 4.3 Explication des flux

### Flux 1 — Acquisition et ingestion

Le fichier CSV constitue la source initiale. Il est transféré dans HDFS afin de disposer d'un stockage centralisé accessible aux outils de l'écosystème Hadoop.

### Flux 2 — Structuration des données

Hive permet de déclarer une table externe correspondant aux données brutes. Une seconde table est ensuite alimentée après nettoyage et transformation.

Le format ORC est utilisé pour la table analytique afin d'obtenir un stockage en colonnes adapté aux requêtes analytiques.

### Flux 3 — Analyse

Spark lit directement les données ORC stockées dans HDFS. Spark SQL permet de calculer des statistiques descriptives, des agrégations et des corrélations.

### Flux 4 — Prédiction

Les données sont préparées pour l'apprentissage automatique. Les variables catégorielles sont encodées, les variables numériques sont assemblées et les modèles de régression sont entraînés.

### Flux 5 — Évaluation et conservation

Les modèles sont évalués sur un jeu de test. Les métriques sont comparées et les modèles entraînés sont sauvegardés localement dans le dépôt du projet.

## 4.4 Principes architecturaux

La solution applique plusieurs principes :

- **Séparation des responsabilités** : chaque composant possède un rôle précis.
- **Centralisation du stockage** : HDFS constitue l'espace de conservation des données.
- **Structuration analytique** : Hive fournit une organisation logique des données.
- **Traitement spécialisé** : Spark est utilisé pour les calculs et le Machine Learning.
- **Persistance** : les modèles entraînés sont sauvegardés pour être rechargés ultérieurement.
- **Traçabilité** : les scripts, résultats, rapports et captures sont conservés dans le dépôt Git.

# 5. Technologies et environnement

| Technologie | Version / environnement | Rôle dans le projet |
|---|---|---|
| Ubuntu | 24.04 LTS | Système de développement |
| WSL2 | Environnement Linux sous Windows | Exécution d'Ubuntu |
| Java | 17 | Environnement d'exécution |
| Apache Hadoop | 3.5.0 | Écosystème Big Data |
| HDFS | Hadoop 3.5.0 | Stockage des données |
| Apache Hive | 4.1.0 | Entrepôt de données |
| MySQL | 8.0.x | Metastore Hive |
| Apache Spark | 3.5.7 | Traitement distribué |
| Spark SQL | 3.5.7 | Analyse de données |
| Spark MLlib | 3.5.7 | Machine Learning |
| Python | 3.12 | Scripts de traitement |
| PySpark | 3.5.7 | Interface Python de Spark |
| Git | Environnement local | Gestion de versions |
| GitHub | Dépôt distant | Hébergement du code |

## 5.1 Environnement d'exécution

Le développement a été effectué dans Ubuntu 24.04 sous WSL2.

Java 17 est utilisé pour les composants Hadoop, Hive et Spark afin de conserver un environnement d'exécution cohérent.

Les traitements Spark sont exécutés en mode local, avec des ressources limitées adaptées à la machine de développement.

Cette configuration permet de réaliser les expérimentations sans nécessiter un cluster physique de plusieurs machines.

## 5.2 Architecture logicielle et rôles des composants

| Composant | Responsabilité |
|---|---|
| NameNode | Gère les métadonnées et l'espace de noms HDFS |
| DataNode | Stocke les blocs de données HDFS |
| Hive Metastore | Conserve les métadonnées des tables Hive |
| HiveServer2 | Fournit un point d'accès SQL à Hive |
| MySQL | Héberge le catalogue persistant du Metastore |
| Spark Driver | Coordonne l'exécution d'une application Spark |
| Spark Executors | Exécutent les tâches de calcul |
| Spark SQL | Fournit les opérations relationnelles |
| Spark MLlib | Fournit les algorithmes et pipelines ML |

**Remarque :** les rôles NameNode et DataNode sont présentés pour expliquer HDFS. Dans cet environnement de développement, les services sont exécutés sur la même machine WSL2 ; il ne s'agit donc pas d'un cluster multi-nœuds physique.

---

# 6. Dataset et compréhension des données

## 6.1 Source des données

Le projet utilise un jeu de données historique consacré à la production et au rendement agricoles en Inde.

Le fichier principal est :

`data/extracted/india/crop_yield.csv`

Le fichier compressé original est conservé dans :

`data/raw/india/archive.zip`

Le dataset contient des observations relatives à différentes cultures, années, saisons et régions administratives indiennes.

Il s'agit d'un jeu de données historique et non d'un flux de capteurs en temps réel.

## 6.2 Caractéristiques générales

| Indicateur | Valeur |
|---|---:|
| Nombre d'observations | 19 689 |
| Nombre de colonnes | 10 |
| Période couverte | 1997–2020 |
| Nombre de cultures | 55 |
| Nombre d'États / territoires | 30 |
| Nombre de catégories de saison | 6 |
| Valeurs manquantes | 0 |

Le fichier source contient une ligne d'en-tête et 19 689 observations, soit 19 690 lignes physiques.

## 6.3 Dictionnaire des données

| Colonne | Type logique | Description |
|---|---|---|
| Crop | Catégorielle | Culture agricole |
| Crop_Year | Entier | Année de l'observation |
| Season | Catégorielle | Saison agricole |
| State | Catégorielle | État ou territoire indien |
| Area | Numérique | Surface cultivée |
| Production | Numérique | Production agricole |
| Annual_Rainfall | Numérique | Pluviométrie annuelle |
| Fertilizer | Numérique | Quantité d'engrais |
| Pesticide | Numérique | Quantité de pesticides |
| Yield | Numérique | Rendement agricole, variable cible |

## 6.4 Variable cible

La variable `Yield` constitue la variable cible du problème de régression.

Le modèle reçoit les caractéristiques agricoles et climatiques disponibles et cherche à estimer une valeur numérique correspondant au rendement.

Le problème est donc formulé comme un problème de régression supervisée.

## 6.5 Qualité des données

Les vérifications réalisées ont notamment porté sur :

- La structure et les types des colonnes.
- Le nombre total d'observations.
- Les années et catégories disponibles.
- Les valeurs manquantes.
- Les valeurs de rendement nulles.
- La cohérence des catégories utilisées.

Aucune valeur manquante n'a été identifiée dans les dix colonnes du fichier analysé.

Certaines observations présentent un rendement nul. Elles ont été conservées plutôt que supprimées arbitrairement.

Les valeurs extrêmes doivent être interprétées avec prudence, car les cultures peuvent présenter des échelles de rendement très différentes.

## 6.6 Précaution sur les variables explicatives

La colonne `Production` est disponible dans le dataset, mais elle n'est pas utilisée comme variable explicative dans les modèles présentés.

Ce choix permet d'éviter une fuite de cible potentielle : le rendement est étroitement lié à la production et à la surface agricole.

La variable `Yield` reste exclusivement la cible de prédiction.

La pluviométrie annuelle (`Annual_Rainfall`) constitue la variable climatique disponible dans le dataset. Le projet ne prétend donc pas disposer de mesures de température ou d'humidité pour toutes les observations.

## 6.7 Schéma logique des données

```mermaid
erDiagram
    OBSERVATION_AGRICOLE {
        string crop
        int crop_year
        string season
        string state
        double area
        double production
        double annual_rainfall
        double fertilizer
        double pesticide
        double yield
    }
```

# 7. Architecture de stockage HDFS

## 7.1 Présentation de HDFS

HDFS (Hadoop Distributed File System) est le système de fichiers distribué de l'écosystème Hadoop.

Il permet de stocker des fichiers volumineux en les répartissant en blocs sur plusieurs DataNodes dans une architecture distribuée.

Dans ce projet, HDFS sert de couche centrale de stockage pour le dataset agricole et les données transformées.

Même si le projet est exécuté sur une seule machine WSL2, les composants NameNode et DataNode permettent d'étudier et d'utiliser les mécanismes de HDFS.

## 7.2 Architecture interne de HDFS

HDFS repose principalement sur deux composants :

### NameNode

Le NameNode joue le rôle de gestionnaire des métadonnées.

Il conserve notamment :

- L'arborescence des fichiers.
- Les noms et chemins des fichiers.
- La correspondance entre fichiers et blocs.
- Les informations nécessaires à la localisation des blocs.

Le NameNode ne réalise pas lui-même le stockage ordinaire du contenu des fichiers.

### DataNode

Les DataNodes assurent le stockage effectif des blocs de données.

Ils répondent aux opérations de lecture et d'écriture et communiquent avec le NameNode pour signaler leur état.

## 7.3 Diagramme HDFS

```mermaid
flowchart TB
    C["Client Hadoop / Hive / Spark"]
    N["NameNode<br/>Métadonnées et espace de noms"]
    D1[("DataNode<br/>Blocs de données")]
    D2[("DataNode supplémentaire<br/>Architecture distribuée théorique")]

    C -->|"Demande de lecture / écriture"| N
    N -->|"Localisation des blocs"| C
    C -->|"Lecture / écriture des blocs"| D1
    C -.->|"Autres blocs dans un cluster"| D2
    D1 -->|"Rapports de blocs et état"| N
    D2 -.->|"Rapports de blocs et état"| N
```

**Note :** le diagramme présente le principe général de HDFS. L'environnement du projet utilise un seul DataNode local ; le second DataNode est uniquement illustratif et ne représente pas un service réellement déployé.

## 7.4 Organisation des données dans HDFS

Le dataset brut est stocké dans le chemin suivant :

`/agritech/agronomie/raw/agriculture/india/crop_yield.csv`

Les données transformées sont stockées dans le répertoire du warehouse Hive :

`/agritech/agronomie/warehouse/agriculture_dw.db/crop_yield_clean`

Cette séparation distingue :

- La zone brute, qui conserve les données d'origine.
- La zone analytique, qui contient les données nettoyées et structurées.

## 7.5 Arborescence logique

```text
/agritech/
└── agronomie/
    ├── raw/
    │   └── agriculture/
    │       └── india/
    │           └── crop_yield.csv
    │
    └── warehouse/
        └── agriculture_dw.db/
            └── crop_yield_clean/
                ├── region=Central/
                ├── region=East/
                ├── region=North/
                ├── region=Northeast/
                ├── region=South/
                └── region=West/
```

Les sous-répertoires régionaux contiennent eux-mêmes les partitions correspondant aux saisons.

## 7.6 Vérification de l'ingestion

Après le transfert, plusieurs contrôles ont été réalisés :

- Existence du fichier dans HDFS.
- Vérification de sa taille.
- Vérification du nombre de lignes.
- Possibilité de lire le fichier depuis les outils Hadoop.

La taille du fichier transféré est de 1 620 945 octets.

Le fichier contient 19 690 lignes physiques, dont une ligne d'en-tête.

## 7.7 Commandes de diagnostic HDFS

Exemples de commandes utilisées pour examiner le stockage :

```bash
hdfs dfs -ls /agritech/agronomie/raw/agriculture/india/

hdfs dfs -du -h /agritech/agronomie/raw/agriculture/india/

hdfs dfs -ls /agritech/agronomie/warehouse/agriculture_dw.db/

hdfs dfs -count -h /agritech/agronomie/warehouse/agriculture_dw.db/crop_yield_clean
```

Ces commandes permettent respectivement d'inspecter les fichiers, leur occupation, les répertoires et les objets stockés.

---

# 8. Entrepôt de données avec Apache Hive

## 8.1 Rôle de Hive dans l'architecture

Apache Hive est une infrastructure d'entrepôt de données construite au-dessus de l'écosystème Hadoop.

Il permet de définir des structures de tables, de gérer les métadonnées et d'interroger des données stockées dans HDFS à l'aide d'un langage proche du SQL : HiveQL.

Dans ce projet, Hive joue le rôle de couche de structuration entre le stockage brut HDFS et les traitements analytiques réalisés avec Spark.

Hive ne remplace pas HDFS : les fichiers de données restent stockés dans le système de fichiers Hadoop, tandis que Hive gère leur description logique et leur organisation.

## 8.2 Architecture interne de Hive

L'environnement Hive mobilise plusieurs composants.

### HiveServer2

HiveServer2 fournit un service permettant aux clients de se connecter à Hive et d'exécuter des requêtes SQL.

Il constitue le point d'accès utilisé notamment par Beeline.

### Hive Metastore

Le Metastore conserve les métadonnées relatives aux bases, tables, colonnes, partitions et emplacements physiques des données.

Dans notre environnement, les métadonnées persistantes sont hébergées dans MySQL.

### Driver et moteur d'exécution

Lorsqu'une requête HiveQL est soumise, Hive analyse et prépare son exécution.

Le moteur d'exécution prend en charge les opérations nécessaires à la lecture, à la transformation et à l'écriture des données.

Dans ce projet, Hive est configuré pour utiliser le mode local MapReduce, adapté aux ressources limitées de l'environnement WSL2.

### Beeline

Beeline est un client en ligne de commande permettant de se connecter à HiveServer2 à travers JDBC.

Il est utilisé pour lancer les requêtes et contrôler les résultats.

## 8.3 Diagramme d'architecture Hive

```mermaid id="hive-architecture"
flowchart TB
    U["Utilisateur / Administrateur"]
    B["Beeline<br/>Client JDBC"]
    HS["HiveServer2<br/>Port 10000"]
    DR["Hive Driver<br/>Analyse et planification"]
    MS["Hive Metastore<br/>Métadonnées"]
    DB[("MySQL<br/>Stockage persistant des métadonnées")]
    EX["Moteur d'exécution<br/>MapReduce local"]
    HDFS[("HDFS<br/>Fichiers de données")]

    U --> B
    B -->|"JDBC"| HS
    HS --> DR
    DR <-->|"Consultation des métadonnées"| MS
    MS <--> DB
    DR --> EX
    EX <--> HDFS
```

Ce diagramme décrit les responsabilités fonctionnelles des composants. Le moteur local est une configuration d'exécution de ce projet, et non une architecture de cluster MapReduce distribué.

## 8.4 Organisation du Data Warehouse

La base Hive utilisée est :

`agriculture_dw`

Elle contient deux tables principales.

| Table | Fonction | Organisation |
|---|---|---|
| crop_yield_raw | Conservation logique des données sources | Table externe, CSV |
| crop_yield_clean | Données nettoyées pour l'analyse | Table ORC partitionnée |

Cette organisation permet de séparer la source originale de la couche analytique.

## 8.5 Table brute : crop_yield_raw

La table brute expose le fichier CSV stocké dans HDFS à travers une structure relationnelle.

Son emplacement HDFS est :

`/agritech/agronomie/raw/agriculture/india/`

L'utilisation d'une table externe permet à Hive de décrire les données sans imposer leur copie dans un autre répertoire du warehouse.

Les principales caractéristiques de cette couche sont :

- Conservation du format CSV original.
- Déclaration du schéma des colonnes.
- Accès SQL aux observations.
- Séparation entre données physiques et métadonnées.
- Possibilité de réaliser des contrôles avant transformation.

La table brute utilise un mécanisme de lecture CSV compatible avec les séparateurs et les champs du fichier source.

La ligne d'en-tête est prise en compte dans la configuration de lecture et les contrôles de nettoyage.

## 8.6 Nettoyage et transformation

La création de la table analytique nécessite plusieurs transformations :

1. Exclusion de la ligne d'en-tête si elle est interprétée comme une observation.
2. Conversion des champs numériques vers les types appropriés.
3. Conservation des informations de culture, année et État.
4. Normalisation des catégories nécessaires au partitionnement.
5. Affectation de chaque État à une région analytique.
6. Affectation des observations à leur saison.
7. Écriture des résultats dans le format ORC.

Le contrôle de l'en-tête repose notamment sur une condition équivalente à :

```sql
LOWER(TRIM(crop)) <> 'crop'
AND crop IS NOT NULL
```

Cette vérification empêche la ligne d'en-tête de devenir une observation agricole.

## 8.7 Table analytique : crop_yield_clean

La table `crop_yield_clean` constitue la couche structurée utilisée par les traitements analytiques.

Son schéma logique est le suivant :

```sql
CREATE TABLE crop_yield_clean (
    crop STRING,
    crop_year INT,
    state STRING,
    area DOUBLE,
    production DOUBLE,
    annual_rainfall DOUBLE,
    fertilizer DOUBLE,
    pesticide DOUBLE,
    yield DOUBLE
)
PARTITIONED BY (
    region STRING,
    season STRING
)
STORED AS ORC;
```

Les colonnes métier sont conservées dans la partie principale de la table. Les colonnes `region` et `season` sont utilisées comme clés de partition.

## 8.8 Pourquoi utiliser le format ORC ?

ORC (Optimized Row Columnar) est un format de stockage en colonnes conçu pour les traitements analytiques.

Contrairement à un CSV classique, ORC organise les données sous une forme optimisée pour la lecture sélective des colonnes.

Ses avantages comprennent :

- Compression des données.
- Stockage typé.
- Lecture sélective des colonnes.
- Statistiques intégrées.
- Optimisation des opérations analytiques.
- Compatibilité avec Hive et Spark.

Dans notre architecture, ORC représente le format de stockage de la couche analytique.

## 8.9 Partitionnement par région et saison

La table est partitionnée selon deux dimensions :

- `region`
- `season`

Le partitionnement permet d'organiser physiquement les données selon des valeurs métier.

Exemple de structure :

```text
crop_yield_clean/
├── region=Central/
│   └── season=Kharif/
├── region=East/
│   ├── season=Kharif/
│   └── season=Whole Year/
├── region=North/
├── region=Northeast/
├── region=South/
└── region=West/
```

La structure exacte des sous-répertoires dépend des combinaisons réellement présentes dans les données.

Lorsqu'une requête filtre sur une région ou une saison, Hive peut utiliser les métadonnées de partition pour éviter de lire certaines partitions inutiles.

Ce mécanisme est appelé partition pruning.

## 8.10 Convention de regroupement géographique

Le dataset contient une colonne `State`, correspondant aux États et territoires indiens.

Il ne fournit pas directement une colonne `region`.

Une règle de regroupement analytique a donc été définie afin de produire six régions :

| Région analytique | Exemples d'États |
|---|---|
| North | Delhi, Haryana, Punjab, Uttar Pradesh |
| South | Andhra Pradesh, Karnataka, Kerala, Tamil Nadu |
| East | Bihar, Jharkhand, Odisha, West Bengal |
| West | Goa, Gujarat, Maharashtra |
| Central | Chhattisgarh, Madhya Pradesh |
| Northeast | Assam, Manipur, Meghalaya, Nagaland |

Cette classification est une convention utilisée dans le projet pour faciliter l'analyse et le partitionnement. Elle ne doit pas être interprétée comme une classification géographique officielle fournie par le dataset.

Les 30 États et territoires présents dans les données ont été associés à une région, sans observation non mappée.

## 8.11 Partitionnement dynamique

L'insertion dans la table analytique utilise le partitionnement dynamique de Hive.

Le principe consiste à laisser Hive créer les partitions correspondant aux valeurs de `region` et `season` rencontrées dans les données.

Le flux logique est :

```mermaid id="hive-partitions"
flowchart TD
    A["Table brute crop_yield_raw"]
    B["Lecture et validation"]
    C["Transformation des colonnes"]
    D["Détermination de la région"]
    E["Conservation de la saison"]
    F["Insertion dynamique"]
    G["ORC : region=Central / season=..."]
    H["ORC : region=East / season=..."]
    I["ORC : autres combinaisons"]
    A --> B --> C --> D --> E --> F
    F --> G
    F --> H
    F --> I
```

Le partitionnement dynamique évite de créer manuellement chaque combinaison de région et de saison.

## 8.12 Résultats de validation Hive

Les contrôles effectués après insertion ont permis de vérifier :

| Indicateur | Résultat |
|---|---:|
| Nombre total d'observations | 19 689 |
| Nombre de régions | 6 |
| Nombre de partitions région/saison | 31 |
| Nombre d'États non associés à une région | 0 |
| Nombre de fichiers ORC | 31 |

La table analytique est enregistrée dans le warehouse HDFS à l'emplacement :

`hdfs://localhost:9000/agritech/agronomie/warehouse/agriculture_dw.db/crop_yield_clean`

## 8.13 Requêtes de validation

Exemples de requêtes utilisées pour contrôler l'entrepôt :

```sql
-- Vérification du nombre d'observations
SELECT COUNT(*)
FROM agriculture_dw.crop_yield_clean;

-- Répartition par région
SELECT region, COUNT(*) AS total
FROM agriculture_dw.crop_yield_clean
GROUP BY region
ORDER BY region;

-- Répartition par région et saison
SELECT region, season, COUNT(*) AS total
FROM agriculture_dw.crop_yield_clean
GROUP BY region, season
ORDER BY region, season;

-- Rendement moyen par région
SELECT region, AVG(yield) AS average_yield
FROM agriculture_dw.crop_yield_clean
GROUP BY region
ORDER BY average_yield DESC;
```

## 8.14 Contrôle du stockage physique

La validation ne se limite pas aux résultats SQL.

Les métadonnées Hive et les fichiers HDFS ont également été examinés pour vérifier :

- Le type de table.
- Le format ORC.
- Le chemin physique du warehouse.
- Le nombre de partitions.
- Le nombre de fichiers.
- La présence des répertoires régionaux et saisonniers.

Cette double vérification permet de contrôler à la fois la couche logique Hive et le stockage physique HDFS.

---

# 9. Traitement et analyse avec Apache Spark

## 9.1 Présentation d'Apache Spark

Apache Spark est un moteur de traitement de données conçu pour exécuter des calculs analytiques de manière parallèle.

Il fournit plusieurs bibliothèques complémentaires, notamment :

- Spark Core : moteur d'exécution des applications.
- Spark SQL : traitement des données structurées.
- Spark MLlib : algorithmes de Machine Learning.
- PySpark : interface Python permettant de développer des applications Spark.

Dans ce projet, Spark intervient après la structuration des données dans Hive. Il lit directement les fichiers ORC présents dans HDFS, sans devoir exporter préalablement les données vers un fichier local.

## 9.2 Architecture d'exécution Spark

Une application Spark repose principalement sur un Driver et des Executors.

### Spark Driver

Le Driver constitue le processus de coordination de l'application.

Il est chargé notamment de :

- Construire le plan d'exécution.
- Organiser les opérations demandées.
- Coordonner les tâches.
- Suivre l'exécution de l'application.
- Récupérer les résultats nécessaires.

### Spark Executors

Les Executors exécutent les tâches de calcul qui leur sont attribuées.

Dans un cluster Spark, plusieurs Executors peuvent travailler en parallèle sur différentes partitions de données.

Dans notre environnement, Spark fonctionne en mode local. Le Driver et les tâches d'exécution sont donc hébergés sur la même machine WSL2.

## 9.3 Diagramme d'architecture Spark

```mermaid id="spark-architecture"
flowchart TB
    A["Script Python PySpark"]
    B["SparkSession"]
    C["Spark Driver<br/>Planification et coordination"]
    D["Spark SQL<br/>DataFrame et requêtes"]
    E["Tâches de calcul locales<br/>Mode local[1]"]
    F[("HDFS<br/>Données ORC Hive")]
    G["Agrégations et statistiques"]
    H["Résultats analytiques"]

    A --> B --> C
    C --> D
    D --> E
    E <-->|"Lecture ORC"| F
    E --> G --> H
```

Ce schéma représente le chemin suivi par l'application analytique. Il ne décrit pas un déploiement Spark multi-machines : les calculs sont réalisés localement dans l'environnement de développement.

## 9.4 Lecture des données ORC depuis HDFS

Le traitement Spark lit la table analytique directement depuis son emplacement HDFS :

```python
HDFS_PATH = (
    "hdfs://localhost:9000/"
    "agritech/agronomie/warehouse/"
    "agriculture_dw.db/crop_yield_clean"
)

df = (
    spark.read
    .format("orc")
    .load(HDFS_PATH)
)
```

Cette méthode permet de réutiliser les données produites par Hive sans dupliquer le dataset dans un autre fichier CSV.

Spark infère les types des colonnes à partir du format ORC.

## 9.5 Analyse exploratoire avec Spark SQL

Le script principal d'analyse est :

`scripts/analyse_agricole_spark.py`

Il réalise plusieurs opérations :

1. Lecture des données ORC.
2. Vérification du schéma.
3. Comptage des observations.
4. Calcul des effectifs par région.
5. Calcul des rendements moyens.
6. Analyse des cultures présentant les rendements moyens les plus élevés.
7. Calcul des précipitations moyennes par région.
8. Calcul de la corrélation entre pluviométrie et rendement.

Les traitements sont réalisés sur les DataFrames Spark et les opérations analytiques sont exécutées par le moteur Spark SQL.

## 9.6 Analyses réalisées

### Répartition des observations par région

| Région | Observations |
|---|---:|
| Central | 1 760 |
| East | 3 020 |
| North | 4 067 |
| Northeast | 3 888 |
| South | 5 121 |
| West | 1 833 |
| **Total** | **19 689** |

### Rendement moyen par région

| Région | Rendement moyen |
|---|---:|
| South | 192,604 |
| East | 98,829 |
| West | 52,448 |
| Northeast | 44,103 |
| North | 4,204 |
| Central | 2,683 |

Ces moyennes doivent être interprétées avec prudence. Elles agrègent plusieurs cultures dont les unités et les échelles de rendement peuvent être différentes.

### Cultures présentant les rendements moyens les plus élevés

Les cultures identifiées dans l'analyse comprennent notamment :

| Culture | Rendement moyen observé |
|---|---:|
| Coconut | 8 652,000 |
| Sugarcane | 51,727 |
| Banana | 26,851 |
| Tapioca | 16,667 |
| Potato | 13,332 |
| Onion | 13,248 |

Ces résultats sont des statistiques descriptives calculées sur le dataset. Ils ne constituent pas une comparaison agronomique universelle entre cultures.

### Pluviométrie moyenne par région

| Région | Pluviométrie annuelle moyenne |
|---|---:|
| Central | 1 140,44 |
| East | 1 438,27 |
| North | 933,54 |
| Northeast | 2 386,55 |
| South | 1 271,24 |
| West | 1 293,83 |

### Corrélation entre pluviométrie et rendement

La corrélation calculée entre `Annual_Rainfall` et `Yield` est approximativement :

`0,0208`

Cette valeur indique une relation linéaire globale très faible dans le dataset étudié.

Elle ne signifie pas que la pluie n'a aucun effet agronomique. Une analyse plus détaillée devrait tenir compte des cultures, des régions, des saisons et d'autres facteurs climatiques non présents dans le jeu de données.

## 9.7 Diagramme du flux analytique

```mermaid id="spark-analysis-flow"
flowchart TD
    A[("HDFS : Table ORC")]
    B["Lecture avec PySpark"]
    C["Inspection du schéma"]
    D["Comptage des observations"]
    E["Agrégation par région"]
    F["Agrégation par culture"]
    G["Analyse des précipitations"]
    H["Corrélation pluie / rendement"]
    I["Résultats analytiques"]

    A --> B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```

## 9.8 Résultat de cette phase

L'analyse Spark confirme que les données ORC issues de Hive sont accessibles et exploitables par PySpark.

Le traitement a porté sur les 19 689 observations de la table analytique.

Cette phase fournit une première compréhension des données avant leur utilisation dans les algorithmes de Machine Learning.

---

# 10. Machine Learning avec Spark MLlib

## 10.1 Objectif de la modélisation

L'objectif de cette phase est de construire un modèle de régression capable d'estimer le rendement agricole à partir des caractéristiques disponibles dans le dataset.

La variable à prédire est :

`yield`

Les modèles utilisent des caractéristiques agricoles, temporelles, géographiques et climatiques.

Deux algorithmes sont étudiés :

- Régression linéaire (Linear Regression).
- Forêt aléatoire de régression (Random Forest Regressor).

## 10.2 Variables utilisées

### Variables catégorielles

| Variable | Description |
|---|---|
| crop | Culture |
| state | État ou territoire |
| season | Saison |
| region | Région analytique |

### Variables numériques

| Variable | Description |
|---|---|
| crop_year | Année |
| area | Surface cultivée |
| annual_rainfall | Pluviométrie annuelle |
| fertilizer | Engrais |
| pesticide | Pesticides |

### Variable cible

| Variable | Rôle |
|---|---|
| yield | Valeur à prédire |

La colonne `production` est exclue des variables d'entrée afin d'éviter une fuite de cible potentielle.

## 10.3 Préparation des caractéristiques

Les algorithmes de MLlib nécessitent un vecteur numérique représentant les caractéristiques de chaque observation.

Les variables catégorielles et numériques font donc l'objet d'une préparation spécifique.

### StringIndexer

`StringIndexer` transforme les catégories textuelles en indices numériques.

Exemple conceptuel :

```text
Coconut  -> 0
Rice     -> 1
Wheat    -> 2
```

L'ordre réel des indices est déterminé par le traitement Spark et ne doit pas être considéré comme une hiérarchie métier.

### OneHotEncoder

`OneHotEncoder` transforme les indices catégoriels en vecteurs binaires.

Cette représentation permet de ne pas introduire artificiellement un ordre numérique entre les catégories.

### VectorAssembler

`VectorAssembler` rassemble plusieurs colonnes numériques dans un vecteur de caractéristiques.

### StandardScaler

`StandardScaler` permet de normaliser les caractéristiques numériques assemblées.

La configuration utilisée dépend du pipeline :

- La régression linéaire utilise une standardisation avec centrage et réduction.
- Le pipeline de comparaison avec Random Forest utilise une standardisation sans centrage.

## 10.4 Architecture du pipeline MLlib

```mermaid id="mllib-pipeline"
flowchart TD
    A[("DataFrame ORC")]
    B["Sélection des variables"]
    C["StringIndexer<br/>Variables catégorielles"]
    D["OneHotEncoder<br/>Encodage binaire"]
    E["VectorAssembler<br/>Variables numériques"]
    F["StandardScaler"]
    G["VectorAssembler<br/>Vecteur features"]
    H["Modèle de régression"]
    I["Prédictions"]

    A --> B
    B --> C --> D
    B --> E
    D --> G
    E --> F --> G
    G --> H --> I
```

Le pipeline permet de regrouper les opérations de préparation et l'algorithme de Machine Learning dans une même chaîne exécutable.

Cela facilite la réutilisation des mêmes transformations lors de l'entraînement et de la prédiction.

## 10.5 Séparation entraînement / test

Le dataset est divisé en deux sous-ensembles :

- 80 % pour l'entraînement.
- 20 % pour le test.

Lors de l'exécution de comparaison documentée :

| Sous-ensemble | Observations |
|---|---:|
| Entraînement | 15 806 |
| Test | 3 883 |
| Total | 19 689 |

Le jeu d'entraînement sert à ajuster les paramètres du modèle.

Le jeu de test sert à mesurer les performances sur des observations qui n'ont pas servi à ajuster le modèle.

La séparation a été réalisée avec `randomSplit` et une graine initiale fixée à 42.

**Précaution sur la reproductibilité :** une graine fixe ne garantit pas à elle seule une séparation identique si l'ordre de lecture ou la répartition physique des données ORC change. Les résultats doivent donc être associés à leur exécution et à leur jeu de test. Une séparation déterministe fondée sur une clé stable constitue une amélioration prévue.

## 10.6 Régression linéaire

Le premier algorithme est une régression linéaire multivariée.

Il cherche à estimer le rendement à partir d'une combinaison pondérée des variables explicatives.

La configuration utilisée comprend notamment :

- `maxIter = 30`
- `regParam = 0.1`
- `elasticNetParam = 0.0`

Le paramètre de régularisation permet de limiter la complexité du modèle et de réduire certains risques de surapprentissage.

Script associé :

`scripts/entrainement_mllib.py`

## 10.7 Random Forest Regressor

Le deuxième algorithme est une forêt aléatoire de régression.

Random Forest construit plusieurs arbres de décision et combine leurs prédictions pour produire une estimation.

Cette méthode permet de représenter des relations non linéaires et des interactions entre variables.

La configuration utilisée dans le script de comparaison est :

| Paramètre | Valeur |
|---|---:|
| Nombre d'arbres (`numTrees`) | 30 |
| Profondeur maximale (`maxDepth`) | 8 |
| Minimum d'observations par nœud (`minInstancesPerNode`) | 5 |
| Graine (`seed`) | 42 |

Script associé :

`scripts/comparer_modeles_mllib.py`

## 10.8 Diagramme du cycle d'apprentissage

```mermaid id="training-cycle"
flowchart TD
    A[("Données ORC : 19 689 observations")]
    B["Préparation des variables"]
    C["Séparation entraînement / test"]
    D["Jeu d'entraînement : 80 %"]
    E["Jeu de test : 20 %"]
    F["Entraînement Linear Regression"]
    G["Entraînement Random Forest"]
    H["Prédictions sur le jeu de test"]
    I["Calcul RMSE, MAE et R²"]
    J["Comparaison des modèles"]
    K[("Sauvegarde du modèle retenu")]

    A --> B --> C
    C --> D
    C --> E
    D --> F
    D --> G
    F --> H
    G --> H
    E --> H
    H --> I --> J --> K
```

## 10.9 Sauvegarde des modèles

Les modèles entraînés sont sauvegardés dans le répertoire `models/`.

Les chemins utilisés dans le projet sont :

```text
models/
├── linear_regression/
└── random_forest/
```

La sauvegarde permet de conserver les étapes de prétraitement ainsi que le modèle ajusté.

Il est ainsi possible de recharger un pipeline complet sans réentraîner systématiquement le modèle.

## 10.10 Rechargement et validation

Deux scripts de test ont été développés :

- `scripts/test_chargement_modele.py`
- `scripts/test_chargement_random_forest.py`

Ils permettent de vérifier que les modèles sauvegardés peuvent être chargés à nouveau et utilisés pour produire des prédictions.

Le test du pipeline Random Forest a notamment confirmé :

- Le chargement du modèle sauvegardé.
- La présence de 9 étapes dans le pipeline rechargé.
- La lecture des 19 689 observations ORC.
- La production de prédictions.
- L'absence de prédictions négatives lors de cette validation.

Cette dernière observation décrit le jeu de données testé. Elle ne constitue pas une garantie mathématique que le modèle ne produira jamais de valeur négative sur de nouvelles données.

---

# 11. Comparaison des modèles

## 11.1 Indicateurs d'évaluation

Les modèles de régression sont comparés à l'aide de trois métriques complémentaires.

### RMSE — Root Mean Squared Error

Le RMSE mesure la racine carrée de la moyenne des erreurs au carré.

Il pénalise davantage les erreurs importantes.

Une valeur plus faible indique généralement de meilleures prédictions.

### MAE — Mean Absolute Error

Le MAE mesure la moyenne des valeurs absolues des écarts entre les valeurs réelles et les prédictions.

Il est exprimé dans la même unité que la variable cible.

Une valeur plus faible est préférable.

### R² — Coefficient de détermination

Le coefficient R² mesure la proportion de variance de la cible expliquée par le modèle selon le jeu de données évalué.

Un R² plus élevé indique généralement une meilleure capacité explicative sur le jeu de test.

Un R² proche de 1 est souhaitable, mais ne suffit pas à lui seul pour juger un modèle.

## 11.2 Résultats expérimentaux

Les résultats suivants proviennent de la même exécution de comparaison et du même jeu de test.

| Modèle | RMSE | MAE | R² |
|---|---:|---:|---:|
| Linear Regression | 447,2159 | 66,5980 | 0,7365 |
| Random Forest | 294,6672 | 22,8170 | 0,8856 |

## 11.3 Interprétation

Sur cette exécution, Random Forest obtient :

- Un RMSE inférieur à celui de la régression linéaire.
- Un MAE inférieur à celui de la régression linéaire.
- Un coefficient R² supérieur.

Ces résultats indiquent que Random Forest est le meilleur des deux modèles comparés sur le jeu de test de cette exécution.

La différence de performances est cohérente avec la capacité des forêts aléatoires à modéliser des relations non linéaires.

Il ne faut cependant pas conclure que ce modèle est universellement supérieur pour toute culture, toute région ou tout nouveau jeu de données.

## 11.4 Visualisation des résultats

```mermaid id="model-selection"
flowchart TD
    A["Jeu de test commun"]
    B["Linear Regression"]
    C["Random Forest"]
    D["Comparaison RMSE"]
    E["Comparaison MAE"]
    F["Comparaison R²"]
    G["Random Forest : meilleur résultat observé"]
    A --> B
    A --> C
    B --> D
    C --> D
    B --> E
    C --> E
    B --> F
    C --> F
    D --> G
    E --> G
    F --> G
```

## 11.5 Précautions d'interprétation

Les résultats doivent être interprétés en tenant compte de plusieurs limites :

- Les performances dépendent de la composition du jeu de test.
- Le dataset combine des cultures aux rendements très différents.
- Un RMSE élevé peut traduire l'influence de quelques erreurs importantes.
- Un bon R² global ne garantit pas une bonne précision pour chaque culture.
- Les résultats ne démontrent pas une relation de causalité entre les variables et le rendement.

Une évaluation complémentaire par culture, région et saison permettrait de mieux comprendre les erreurs du modèle.

---

# 12. Importance des variables du modèle Random Forest

## 12.1 Objectif

Après l'entraînement du modèle Random Forest, les importances des caractéristiques ont été extraites afin d'identifier les variables qui contribuent le plus aux décisions du modèle.

Cette analyse permet de mieux comprendre quelles caractéristiques sont les plus utilisées par la forêt dans ses décisions.

## 12.2 Extraction des importances

Le script utilisé est :

`scripts/inspecter_random_forest.py`

Il recharge le modèle sauvegardé, inspecte les arbres de la forêt et extrait le vecteur d'importance des caractéristiques.

Le modèle analysé comprend :

- 30 arbres de décision.
- Une profondeur maximale configurée à 8.
- 106 caractéristiques après préparation et encodage.

Les résultats sont exportés dans :

`reports/random_forest_feature_importance.csv`

## 12.3 Principales caractéristiques

Les premières importances obtenues sont :

| Rang | Caractéristique | Importance |
|---:|---|---:|
| 1 | crop_vec_Coconut | 0,799474 |
| 2 | area | 0,032637 |
| 3 | season_vec_Whole Year | 0,022434 |
| 4 | pesticide | 0,022314 |
| 5 | annual_rainfall | 0,018538 |
| 6 | fertilizer | 0,015918 |
| 7 | state_vec_West Bengal | 0,015853 |
| 8 | crop_year | 0,011911 |
| 9 | region_vec_South | 0,011423 |
| 10 | state_vec_Karnataka | 0,009908 |

## 12.4 Interprétation

La caractéristique associée à la culture Coconut présente une importance très dominante dans le modèle.

Cette importance élevée doit être interprétée à la lumière de la structure du dataset, dans lequel le rendement moyen de la noix de coco est très différent de celui de nombreuses autres cultures.

Le modèle semble donc fortement utiliser l'identité de la culture pour distinguer les niveaux de rendement.

La surface cultivée, la saison, les pesticides, la pluviométrie et les engrais apparaissent également parmi les variables importantes.

## 12.5 Diagramme conceptuel des importances

```mermaid id="importance-flow"
flowchart TD
    A["Modèle Random Forest entraîné"]
    B["Extraction du vecteur featureImportances"]
    C["Association des indices aux noms des variables"]
    D["Classement décroissant"]
    E["Export CSV"]
    F["Interprétation des caractéristiques"]

    A --> B --> C --> D --> E --> F
```

## 12.6 Limites de l'importance des variables

L'importance fournie par Random Forest ne constitue pas une preuve de causalité.

Une variable importante n'est pas nécessairement une cause directe de l'augmentation ou de la diminution du rendement.

Les variables catégorielles encodées peuvent produire plusieurs caractéristiques distinctes. Une importance associée à une modalité, comme `crop_vec_Coconut`, représente cette modalité encodée et non l'ensemble des cultures.

La forte importance de Coconut peut également refléter les différences d'échelle de rendement entre cultures.

Une étude complémentaire pourrait utiliser des méthodes comme la permutation des caractéristiques ou SHAP afin d'examiner plus finement les contributions du modèle.

---

# 13. Organisation du dépôt

## 13.1 Structure du projet

Le dépôt est organisé afin de séparer les données, les scripts, les modèles, les rapports et les éléments de documentation.

```text
Projet16-Agriculture/
├── data/
│   ├── raw/
│   │   └── india/
│   │       └── archive.zip
│   └── extracted/
│       └── india/
│           └── crop_yield.csv
│
├── scripts/
│   ├── analyse_agricole_spark.py
│   ├── entrainement_mllib.py
│   ├── comparer_modeles_mllib.py
│   ├── inspecter_random_forest.py
│   ├── test_chargement_modele.py
│   ├── test_chargement_random_forest.py
│   └── test_spark_local.py
│
├── models/
│   ├── linear_regression/
│   └── random_forest/
│
├── reports/
│   └── random_forest_feature_importance.csv
│
├── docs/
│   └── screenshots/
│       └── phase01/
│
├── .venv/
├── .gitignore
└── README.md
```

Cette arborescence représente l'organisation logique du projet. Certains fichiers techniques générés par Spark peuvent apparaître dans les répertoires de modèles.

## 13.2 Description des répertoires

| Répertoire | Responsabilité |
|---|---|
| `data/raw/` | Archive d'origine |
| `data/extracted/` | Dataset CSV extrait |
| `scripts/` | Scripts Python et PySpark |
| `models/` | Modèles MLlib sauvegardés |
| `reports/` | Résultats exportés et rapports |
| `docs/` | Documentation du projet |
| `docs/screenshots/` | Preuves visuelles des étapes |

Le répertoire `.venv/` contient l'environnement Python virtuel local. Il n'est pas nécessaire de le versionner, car il peut être recréé à partir des dépendances.

## 13.3 Dépôt GitHub

Le code source et les éléments du projet sont hébergés dans un dépôt GitHub public :

[Projet 16 — Prévision du rendement agricole — Mouad JEMALI](https://github.com/etudesmouad-cmyk/Projet16-Prevision-Rendement-Agricole-Mouad-JEMALI)

Le dépôt Git permet de conserver l'historique des modifications et de partager les scripts et la documentation.

---

# 14. Installation et configuration

## 14.1 Prérequis

L'environnement de développement utilisé comprend :

- Ubuntu 24.04 sous WSL2.
- Java 17.
- Hadoop 3.5.0.
- Hive 4.1.0.
- MySQL pour le Metastore.
- Python 3.12.
- Apache Spark 3.5.7.
- PySpark 3.5.7.
- Un espace disque suffisant pour le dataset et les modèles.

Les versions mentionnées correspondent à l'environnement de développement utilisé dans ce projet.

## 14.2 Récupération du dépôt

```bash
git clone https://github.com/etudesmouad-cmyk/Projet16-Prevision-Rendement-Agricole-Mouad-JEMALI.git

cd Projet16-Prevision-Rendement-Agricole-Mouad-JEMALI
```

## 14.3 Configuration Java

Java 17 est utilisé pour les composants Hadoop, Hive et Spark.

```bash
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"

java -version
```

## 14.4 Création de l'environnement Python

Créer et activer un environnement virtuel Python :

```bash
python3 -m venv .venv
source .venv/bin/activate
python --version
```

Mettre à jour pip et installer toutes les dépendances déclarées dans `requirements.txt` :

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Les principales bibliothèques sont fixées dans `requirements.txt` afin de faciliter la reproductibilité :

- Streamlit 1.68.0 : interface web interactive.
- Pandas 2.2.3 : manipulation des données.
- PySpark 3.5.7 : traitements distribués et Machine Learning.
- ReportLab 5.1.3 : génération de documents PDF.

Vérifier la cohérence de l'environnement :

```bash
pip check
```


La configuration Python de Spark peut être définie ainsi :

```bash
export HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop
export PYSPARK_PYTHON="$PWD/.venv/bin/python"
export SPARK_LOCAL_IP=127.0.0.1
```

## 14.5 Configuration des ressources

La machine de développement disposant de ressources mémoire limitées, Spark est exécuté en mode local avec une configuration modérée.

Les principaux paramètres utilisés comprennent :

- Un seul thread local de calcul (`local[1]`).
- 512 Mo de mémoire Driver.
- Deux partitions de shuffle.
- Désactivation de l'interface Web Spark lorsque cela est nécessaire.

Ces paramètres sont adaptés à l'environnement WSL2 du projet et ne constituent pas une configuration recommandée pour un cluster de production.

---

## 14.6 Lancement de l’interface AgriTech Dashboard

L’application repose sur Streamlit et propose sept pages : tableau de bord, analyses agricoles, climat, machine learning, prédiction, explorateur de données et présentation du projet.

Vérifier que HDFS, le warehouse ORC et le modèle Random Forest sont accessibles avant le lancement.

Depuis la racine du dépôt :

```bash
source .venv/bin/activate
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
export HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop
export SPARK_LOCAL_IP=127.0.0.1
export PYSPARK_PYTHON="$PWD/.venv/bin/python"
python -m streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

Ouvrir ensuite http://localhost:8501 dans le navigateur.


# 15. Exécution du pipeline

## 15.1 Vue globale des étapes

La reproduction du pipeline suit l'ordre suivant :

```mermaid id="reproduction-pipeline"
flowchart TD
    A["1. Préparer l'environnement"]
    B["2. Démarrer les services Hadoop"]
    C["3. Vérifier HDFS"]
    D["4. Démarrer Hive Metastore"]
    E["5. Démarrer HiveServer2"]
    F["6. Vérifier les tables Hive"]
    G["7. Exécuter l'analyse Spark SQL"]
    H["8. Entraîner et comparer les modèles"]
    I["9. Recharger le modèle Random Forest"]
    J["10. Examiner les importances"]
    K["11. Consulter les rapports et captures"]

    A --> B --> C --> D --> E --> F
    F --> G --> H --> I --> J --> K
```

## 15.2 Démarrage de Hadoop

Avant de lancer les traitements, le service HDFS doit être disponible.

Exemple de commandes :

```bash
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"

hdfs --daemon start namenode
hdfs --daemon start datanode

jps
```

La commande `jps` permet de vérifier les processus Java actifs.

Contrôle de l'accès HDFS :

```bash
hdfs dfs -ls /
```

Le démarrage des services dépend de leur état actuel. Il faut éviter de démarrer une seconde instance si un NameNode ou DataNode fonctionne déjà.

## 15.3 Démarrage du Metastore et de HiveServer2

MySQL doit être disponible avant le démarrage du Metastore.

Le Metastore et HiveServer2 doivent ensuite être lancés selon la configuration Hive de l'environnement.

Vérification des ports :

```bash
ss -lntp | grep -E ':9083|:10000|:10002'
```

Les ports utilisés dans cet environnement sont :

| Port | Service |
|---|---|
| 9083 | Hive Metastore |
| 10000 | HiveServer2 |
| 10002 | Interface Web HiveServer2 |

Les ports indiquent les points d'écoute habituels de la configuration utilisée.

## 15.4 Vérification de Hive avec Beeline

Une fois HiveServer2 disponible, Beeline permet de vérifier la base et la table analytique.

```bash
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"

beeline -u "jdbc:hive2://localhost:10000/agriculture_dw" \
  -n mouad \
  -e "SELECT COUNT(*) FROM crop_yield_clean;"
```

Le résultat attendu pour la table construite dans ce projet est de 19 689 observations.

## 15.5 Exécution de l'analyse Spark

Activer l'environnement Python :

```bash
cd ~/Projet16-Agriculture
source .venv/bin/activate

export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"

export HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop
export PYSPARK_PYTHON="$PWD/.venv/bin/python"
export SPARK_LOCAL_IP=127.0.0.1
```

Lancer le script d'analyse :

```bash
python scripts/analyse_agricole_spark.py
```

Ce script lit les données ORC dans HDFS et produit les résultats analytiques décrits dans la section Spark SQL.

## 15.6 Entraînement et comparaison

Pour exécuter l'entraînement et la comparaison :

```bash
python scripts/entrainement_mllib.py
```

Puis :

```bash
python scripts/comparer_modeles_mllib.py
```

Le second script entraîne les modèles de comparaison et calcule leurs métriques sur un jeu de test commun à cette exécution.

Les modèles sauvegardés sont conservés dans `models/`.

## 15.7 Rechargement des modèles

Pour tester le modèle de régression linéaire :

```bash
python scripts/test_chargement_modele.py
```

Pour tester le modèle Random Forest :

```bash
python scripts/test_chargement_random_forest.py
```

Ces scripts vérifient que les pipelines sauvegardés peuvent être rechargés et utilisés pour produire des prédictions.

## 15.8 Analyse des importances

Pour extraire les importances du modèle Random Forest :

```bash
python scripts/inspecter_random_forest.py
```

Le résultat exporté est conservé dans :

`reports/random_forest_feature_importance.csv`

**Important :** les scripts d'entraînement peuvent écraser les modèles précédemment sauvegardés selon leur configuration. Il convient donc de conserver les résultats utiles avant de relancer une expérimentation.

---

# 16. Résultats et validation du projet

## 16.1 Synthèse des résultats

La chaîne développée a permis de traiter les données agricoles depuis leur ingestion jusqu'à l'entraînement de modèles prédictifs.

Les principaux résultats obtenus sont :

| Étape | Résultat |
|---|---|
| Acquisition | Dataset agricole CSV disponible |
| Ingestion HDFS | Fichier brut de 1 620 945 octets |
| Structuration Hive | 19 689 observations nettoyées |
| Partitionnement | 31 partitions région/saison |
| Régions | 6 régions analytiques |
| Analyse Spark SQL | Traitement des 19 689 observations |
| Machine Learning | Deux modèles de régression entraînés |
| Comparaison | Random Forest meilleur sur le test comparatif |
| Persistance | Modèles sauvegardés localement |
| Validation | Rechargement et production de prédictions |
| Interprétation | Importances des variables exportées en CSV |

## 16.2 Validation de la chaîne de données

Les contrôles réalisés ont permis de vérifier successivement :

1. La disponibilité du fichier CSV source.
2. La présence du fichier dans HDFS.
3. L'accessibilité de la table brute dans Hive.
4. La création de la table analytique ORC.
5. La présence des partitions régionales et saisonnières.
6. L'accès aux fichiers ORC depuis Spark.
7. L'exécution des agrégations analytiques.
8. L'entraînement des modèles.
9. La sauvegarde et le rechargement des modèles.

Cette succession de contrôles apporte une preuve du fonctionnement des différentes couches de l'architecture.

## 16.3 Résultats du modèle retenu

Sur le jeu de test de l'exécution comparative, Random Forest obtient :

| Métrique | Valeur |
|---|---:|
| RMSE | 294,6672 |
| MAE | 22,8170 |
| R² | 0,8856 |

Ces résultats constituent les mesures expérimentales obtenues dans l'environnement du projet. Ils ne représentent pas une garantie de performance sur de nouvelles données.

## 16.4 Validation du rechargement

Le modèle Random Forest a été sauvegardé dans le répertoire local :

`models/random_forest/`

Le script de test a permis de recharger le pipeline et de générer des prédictions sur les données ORC.

Le test a confirmé que le modèle sauvegardé reste exploitable après son entraînement.

## 16.5 Éléments de preuve

Les preuves du travail réalisé sont constituées de :

- Captures de l'environnement Ubuntu et des outils installés.
- Captures de l'ingestion HDFS.
- Captures des tables Hive et des partitions.
- Captures des traitements Spark.
- Captures de l'entraînement et de la comparaison des modèles.
- Captures du rechargement du modèle.
- Captures de l'importance des variables.

---

# 17. Captures d'écran

## 17.1 Emplacement

Les captures d'écran sont regroupées dans :

`docs/screenshots/phase01/`

Elles documentent les principales étapes de réalisation et les résultats obtenus.

## 17.2 Inventaire des preuves visuelles

| Fichier | Description |
|---|---|
| `01-system-info.png` | Informations système et environnement Ubuntu |
| `02-bigdata-stack.png` | Présentation de la pile Big Data |
| `03-storage-windows.png` | Vérification de l'espace disque |
| `04-hadoop-hive-diagnostic.png` | Diagnostic Hadoop et Hive |
| `05-docker-storage-diagnostic.png` | Diagnostic de l'environnement de stockage |
| `06-existing-agritech-data.png` | Inventaire des données disponibles |
| `07-hdfs-hive-validation.png` | Première validation HDFS/Hive |
| `11-hdfs-hive-warehouse.png` | Entrepôt de données Hive |
| `12-hdfs-project-structure.png` | Structure des répertoires HDFS |
| `14-kaggle-dataset-quality.png` | Contrôle du dataset |
| `15-hdfs-agriculture-ingestion.png` | Ingestion du dataset agricole |
| `16-hive-crop-yield-table.png` | Création de la table agricole |
| `17-hive-mapreduce-count-success.png` | Exécution d'une requête de comptage Hive |
| `18-hive-clean-partition-validation.png` | Validation de la table nettoyée et partitionnée |
| `20-spark-hdfs-orc-analysis.png` | Analyse Spark des données ORC |
| `22-spark-mllib-model-load-prediction.png` | Rechargement d'un modèle MLlib |
| `23-spark-mllib-model-comparison.png` | Comparaison des modèles |
| `24-spark-random-forest-model-validation.png` | Validation du modèle Random Forest |
| `25-random-forest-feature-importance.png` | Importance des variables |

Les variantes suffixées par `(1)`, `(2)` ou `(3)` correspondent à des captures supplémentaires conservées dans le dossier.

## 17.3 Consultation des captures

Depuis la racine du projet :

```bash
ls -lh docs/screenshots/phase01/
```

Pour compter les captures PNG :

```bash
find docs/screenshots/phase01/ -maxdepth 1 -type f -iname '*.png' | wc -l
```

Pour vérifier les formats :

```bash
file docs/screenshots/phase01/*.png
```

Les captures permettent de compléter les explications techniques et de documenter visuellement les étapes importantes.

---


## 17.4. Interface AgriTech Dashboard

Cette phase présente l'interface de visualisation et d'exploitation des
données agricoles développée avec Python et Streamlit.

L'application complète la chaîne Big Data en proposant une interface
accessible pour consulter les données, analyser les résultats et utiliser
le modèle de prédiction sauvegardé.

### 17.4.1. Analyses agricoles

La page d'analyses agricoles permet d'explorer les rendements selon les
régions, les cultures, les saisons et les années.

![Dashboard des analyses agricoles](docs/screenshots/phase01/26-agricultural-analyses-dashboard.png)

*Figure 26 — Interface d'analyse agricole et visualisation des indicateurs.*

### 17.4.2. Analyse climatique

Cette page exploite la variable de précipitations annuelles disponible
dans le dataset. Elle permet d'étudier les variations de pluviométrie et
leur relation statistique avec les rendements.

Le dataset utilisé ne contient pas de mesures de température ni
d'humidité. Les analyses climatiques présentées sont donc limitées aux
précipitations.

![Analyse climatique](docs/screenshots/phase01/27-climate-analysis-dashboard.png)

*Figure 27.1 — Vue générale de l'analyse climatique.*

![Analyse climatique : deuxième vue](<docs/screenshots/phase01/27-climate-analysis-dashboard(2).png>)

*Figure 27.2 — Vue complémentaire de l'analyse climatique.*

![Analyse climatique : troisième vue](<docs/screenshots/phase01/27-climate-analysis-dashboard(3).png>)

*Figure 27.3 — Exploration complémentaire des données de précipitations.*

![Analyse climatique : quatrième vue](<docs/screenshots/phase01/27-climate-analysis-dashboard(4).png>)

*Figure 27.4 — Autre état de la page d'analyse climatique.*

### 17.4.3. Machine Learning

La page Machine Learning présente les résultats de comparaison entre
la régression linéaire et le modèle Random Forest entraînés avec Spark
MLlib.

Les deux modèles sont comparés sur le même découpage des données de
test. Le Random Forest obtient les meilleures métriques sur cette
expérimentation.

![Dashboard Machine Learning](docs/screenshots/phase01/28-machine-learning-dashboard.png)

*Figure 28.1 — Tableau de bord des performances des modèles.*

![Machine Learning : deuxième vue](<docs/screenshots/phase01/28-machine-learning-dashboard(2).png>)

*Figure 28.2 — Vue complémentaire des résultats Machine Learning.*

![Machine Learning : troisième vue](<docs/screenshots/phase01/28-machine-learning-dashboard(3).png>)

*Figure 28.3 — Visualisation complémentaire des métriques.*

![Machine Learning : quatrième vue](<docs/screenshots/phase01/28-machine-learning-dashboard(4).png>)

*Figure 28.4 — Présentation complémentaire des résultats et des variables.*

### 17.4.4. Prédiction du rendement agricole

La page de prédiction met à disposition un formulaire permettant de
renseigner les caractéristiques d'une situation agricole et d'obtenir
une estimation à partir du pipeline Random Forest sauvegardé.

Le modèle chargé est le modèle Spark MLlib entraîné lors de la phase
de modélisation. La prédiction repose sur le pipeline de préparation
des caractéristiques et le modèle de régression.

![Formulaire de prédiction](docs/screenshots/phase01/29-yield-prediction-form.png)

*Figure 29.1 — Formulaire de prédiction du rendement agricole.*

![Prédiction : deuxième vue](<docs/screenshots/phase01/29-yield-prediction-form(2).png>)

*Figure 29.2 — Vue complémentaire du formulaire de prédiction.*

![Prédiction : troisième vue](<docs/screenshots/phase01/29-yield-prediction-form(3).png>)

*Figure 29.3 — Autre état de l'interface de prédiction.*

![Prédiction : quatrième vue](<docs/screenshots/phase01/29-yield-prediction-form(4).png>)

*Figure 29.4 — Vue supplémentaire de la page de prédiction.*

### 17.4.5. Explorateur de données

L'explorateur permet de consulter les observations agricoles après
filtrage. Il propose une vue tabulaire et une fonctionnalité
d'exportation des données affichées.

![Explorateur de données](docs/screenshots/phase01/30-data-explorer-dashboard.png)

*Figure 30.1 — Vue générale de l'explorateur de données.*

![Filtres de l'explorateur](docs/screenshots/phase01/30-data-explorer-filters.png)

*Figure 30.2 — Filtres de recherche des observations.*

![Tableau des observations](docs/screenshots/phase01/30-data-explorer-table.png)

*Figure 30.3 — Consultation des observations agricoles.*

![Export des données](docs/screenshots/phase01/30-data-explorer-export.png)

*Figure 30.4 — Fonctionnalité d'exportation des données.*

### 17.4.6. Présentation générale du projet

La page À propos présente les objectifs, l'architecture Big Data,
les technologies, les résultats expérimentaux et les limites du projet.

![Présentation du projet](docs/screenshots/phase01/31-about-project-overview.png)

*Figure 31.1 — Présentation générale d'AgriTech Dashboard.*

![Architecture du projet](docs/screenshots/phase01/31-about-architecture.png)

*Figure 31.2 — Architecture fonctionnelle de la solution.*

![Technologies utilisées](docs/screenshots/phase01/31-about-technologies.png)

*Figure 31.3 — Présentation des technologies utilisées.*

![Résultats du projet](docs/screenshots/phase01/31-about-results.png)

*Figure 31.4 — Synthèse des résultats expérimentaux.*

### 17.4.7. Bilan de la documentation visuelle

Les séries 26 à 31 ajoutent 21 captures consacrées à l'interface
AgriTech Dashboard. Elles complètent les preuves des phases
d'installation, d'ingestion, de stockage, de traitement et de
modélisation présentées précédemment.

Au total, le dossier `docs/screenshots/phase01/` contient 45 fichiers
PNG conservés dans le dépôt du projet.

# 18. Limites et perspectives

## 18.1 Limites de l'environnement

Le projet a été développé dans un environnement WSL2 sur une seule machine.

Les composants Hadoop et les traitements Spark sont donc exécutés localement. Cette réalisation permet de valider les mécanismes techniques, mais elle ne constitue pas un déploiement sur un cluster physique multi-nœuds.

Les ressources mémoire disponibles ont également influencé les paramètres d'exécution.

## 18.2 Limites du dataset

Le jeu de données utilisé concerne l'agriculture indienne et couvre plusieurs années, cultures, saisons et États.

Il présente certaines limites :

- Il s'agit de données historiques.
- La pluviométrie annuelle est la seule variable climatique directement disponible.
- Les données de température et d'humidité ne sont pas présentes dans le dataset principal.
- Les unités et les échelles de rendement peuvent différer selon les cultures.
- Les résultats dépendent de la qualité et de la représentativité des observations.

Le projet ne prétend donc pas fournir une prévision universelle applicable à toutes les exploitations agricoles.

## 18.3 Limites de la modélisation

Les modèles étudiés sont des modèles expérimentaux.

La séparation aléatoire des données et l'organisation physique des fichiers peuvent influencer les résultats obtenus.

Une séparation déterministe fondée sur une clé stable, une validation croisée et une évaluation séparée par culture permettraient de renforcer la reproductibilité.

Les résultats globaux doivent également être complétés par une analyse des erreurs par culture, région et saison.

## 18.4 Perspectives techniques

Plusieurs évolutions peuvent être envisagées :

### Déploiement sur un cluster distribué

Déployer Hadoop et Spark sur plusieurs machines permettrait d'étudier le stockage distribué, la réplication HDFS et l'exécution parallèle à plus grande échelle.

### Orchestration des traitements

Un outil comme Apache Airflow pourrait être intégré afin d'automatiser les étapes d'ingestion, de transformation, d'analyse et d'entraînement.

### Visualisation

Un tableau de bord Zeppelin ou une interface légère Streamlit pourrait permettre de consulter les indicateurs agricoles, les résultats analytiques et les prédictions.

Ces interfaces constitueraient une couche de visualisation supplémentaire, sans remplacer HDFS, Hive ou Spark.

### Enrichissement des données climatiques

L'intégration de données météorologiques complémentaires, telles que la température et l'humidité, permettrait d'étudier plus précisément les facteurs climatiques.

Cette extension nécessiterait une source de données fiable et une correspondance géographique et temporelle cohérente.

### Amélioration du Machine Learning

Les travaux futurs pourraient inclure :

- Une séparation déterministe des données.
- Une validation croisée.
- Une optimisation des hyperparamètres.
- Une évaluation par culture et région.
- Une analyse détaillée des résidus.
- Des méthodes d'explicabilité comme SHAP.
- Un suivi des performances des modèles dans le temps.

### Automatisation DevOps

Une chaîne CI/CD pourrait être ajoutée pour automatiser les tests des scripts, vérifier la qualité du code et contrôler les changements avant leur intégration.

---

# 19. Conclusion

Ce projet a permis de concevoir et de mettre en œuvre une chaîne Big Data consacrée à l'analyse et à la prévision du rendement agricole.

La solution développée associe les capacités de stockage de Hadoop HDFS, les fonctionnalités d'entrepôt de données d'Apache Hive et les capacités analytiques et prédictives d'Apache Spark.

Le dataset agricole a été ingéré dans HDFS, structuré dans Hive au format ORC et partitionné selon les dimensions région et saison.

Les analyses Spark SQL ont permis d'étudier la répartition des observations, les rendements moyens et les données de pluviométrie.

La phase de Machine Learning a permis d'entraîner et de comparer une régression linéaire et un modèle Random Forest. Sur l'exécution comparative documentée, Random Forest a obtenu les meilleurs résultats parmi les deux modèles étudiés.

Enfin, la sauvegarde, le rechargement et l'inspection des modèles ont permis de valider la persistance des pipelines MLlib.

Au-delà de la réalisation technique, ce travail a permis de mettre en pratique plusieurs concepts fondamentaux du Big Data : stockage distribué, entrepôt de données, partitionnement, traitement parallèle, analyse SQL et apprentissage automatique.

La solution constitue une base expérimentale qui pourra être enrichie par un déploiement distribué, des données climatiques supplémentaires, une meilleure reproductibilité des expériences et une interface de visualisation.

---

# Auteur

**Mouad JEMALI**

Master DevOps et Cloud Computing  
UAE — Faculté Polydisciplinaire de Larache

**Projet académique : Projet 16 — Prévision du rendement agricole**

---

<p align="center">
  <strong>Fin de la documentation technique</strong>
</p>

## Rapport académique

Le rapport complet du projet, comprenant 31 pages et 45 figures,
est disponible ici :

[Consulter le rapport PDF](reports/Rapport_Projet16_Previsions_Rendement_Agricole.pdf).
