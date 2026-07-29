# Chatbot RAG Culturel – OpenAgenda, Mistral, FAISS et FastAPI

## Présentation du projet

Ce projet a été réalisé dans le cadre de la formation **OpenClassrooms**.

L'objectif est de développer un **chatbot RAG (Retrieval-Augmented Generation)** capable de répondre à des questions concernant des événements culturels à partir des données publiques de **OpenAgenda**.

Contrairement à un chatbot classique reposant uniquement sur un modèle de langage, ce système s'appuie sur une **base de connaissances vectorielle** construite à partir des événements OpenAgenda. Les réponses sont ainsi générées à partir d'informations réelles et actualisées.

Le projet repose sur les technologies suivantes :

- Python 3.11
- FastAPI
- LangChain
- Mistral AI
- FAISS
- Docker

---

# Objectifs

Le projet répond aux objectifs suivants :

- récupérer automatiquement les événements OpenAgenda ;
- nettoyer et préparer les données ;
- générer des embeddings avec Mistral AI ;
- construire un index vectoriel FAISS ;
- développer une API REST documentée ;
- permettre la reconstruction de la base vectorielle ;
- évaluer automatiquement les performances du chatbot.

---

# Architecture générale

Le fonctionnement du système peut être résumé par le schéma suivant.

```mermaid
flowchart TD

A[API OpenAgenda]
-->B[fetch_openagenda.py]

B
-->C[Données brutes JSON]

C
-->D[preprocess_events.py]

D
-->E[Données nettoyées]

E
-->F[Embeddings Mistral]

F
-->G[Index FAISS]

Utilisateur
-->H[FastAPI]

H
-->I[LangChain Retriever]

G
-->I

I
-->J[Contexte pertinent]

J
-->K[Mistral Chat]

K
-->L[Réponse finale]

L
-->Utilisateur
```

Le chatbot suit donc une architecture **Retrieval-Augmented Generation (RAG)** :

1. récupération des données ;
2. prétraitement ;
3. création des embeddings ;
4. indexation vectorielle ;
5. recherche sémantique ;
6. génération de la réponse.

---

# Description des composants

## OpenAgenda

OpenAgenda constitue la source de données du projet.

Les événements sont récupérés automatiquement via leur API puis sauvegardés localement au format JSON.

Ces données représentent la base de connaissances du chatbot.

---

## Prétraitement

Le script `preprocess_events.py` prépare les données avant leur vectorisation.

Cette étape permet notamment de :

- supprimer les informations inutiles ;
- gérer les champs manquants ;
- concaténer les informations pertinentes ;
- produire un texte homogène destiné aux embeddings.

Cette étape garantit une meilleure qualité de recherche dans l'index vectoriel.

---

## Embeddings Mistral

Les descriptions d'événements sont transformées en **vecteurs sémantiques** grâce au modèle d'embeddings de **Mistral AI**.

Deux descriptions traitant du même sujet possèdent alors des vecteurs proches dans l'espace vectoriel.

Cette représentation permet d'effectuer une recherche par similarité plutôt qu'une simple recherche par mots-clés.

---

## FAISS

FAISS (Facebook AI Similarity Search) est utilisé pour stocker les embeddings.

Son rôle est de retrouver rapidement les événements les plus proches d'une question utilisateur.

Ce choix permet :

- une recherche très rapide ;
- une exécution entièrement locale ;
- une bonne montée en charge.

---

## LangChain

LangChain orchestre l'ensemble du pipeline RAG.

Il assure :

- la récupération des documents pertinents ;
- la construction du prompt ;
- l'envoi du contexte au modèle Mistral ;
- la génération de la réponse finale.

LangChain simplifie fortement la mise en œuvre d'une architecture RAG modulaire.

---

## Mistral Chat

Le modèle conversationnel de Mistral reçoit :

- la question utilisateur ;
- le contexte extrait par FAISS.

Il génère ensuite une réponse naturelle basée uniquement sur les événements récupérés.

Cette approche limite les hallucinations tout en conservant les capacités de génération d'un grand modèle de langage.

---

## FastAPI

FastAPI expose le chatbot sous forme d'API REST.

Deux endpoints principaux sont disponibles :

- `/ask`
- `/rebuild`

La documentation Swagger est générée automatiquement.

---

# Choix techniques

## Pourquoi Mistral ?

Mistral a été retenu pour plusieurs raisons :

- excellente qualité en français ;
- API simple à intégrer ;
- bonnes performances sur les tâches conversationnelles ;
- génération rapide.

Les embeddings et le modèle conversationnel proviennent du même fournisseur, ce qui simplifie l'architecture.

---

## Pourquoi FAISS ?

Plusieurs bases vectorielles existent (ChromaDB, Pinecone, Weaviate...).

FAISS a été retenu car il :

- fonctionne entièrement en local ;
- est très rapide ;
- ne nécessite aucun serveur supplémentaire ;
- est largement utilisé dans les projets RAG.

---

## Pourquoi LangChain ?

LangChain facilite :

- la création du Retriever ;
- la gestion des prompts ;
- la connexion entre FAISS et Mistral.

Cette bibliothèque réduit considérablement la complexité du pipeline RAG.

---

## Pourquoi FastAPI ?

FastAPI permet :

- de créer rapidement une API REST ;
- de bénéficier automatiquement d'une documentation Swagger ;
- d'obtenir de très bonnes performances.

Cette solution est particulièrement adaptée à un projet de preuve de concept.

---

## Pourquoi Docker ?

Docker permet :

- de reproduire facilement l'environnement d'exécution ;
- de simplifier le déploiement ;
- de garantir le fonctionnement du projet sur différentes machines.

L'ensemble du chatbot peut ainsi être lancé avec une seule commande.

---

# Fonctionnement du pipeline RAG

Le projet distingue deux grandes phases :

1. la construction de la base de connaissances ;
2. le traitement des questions utilisateur.

## Construction de la base de connaissances

La construction de la base vectorielle suit les étapes suivantes :

```mermaid
flowchart LR
    A[API OpenAgenda]
    --> B[Récupération des événements]
    --> C[Sauvegarde JSON]
    --> D[Nettoyage et prétraitement]
    --> E[Création des documents LangChain]
    --> F[Génération des embeddings Mistral]
    --> G[Création de l'index FAISS]
    --> H[Sauvegarde locale de l'index]
```

### 1. Récupération des événements

Le script de collecte interroge l’API OpenAgenda afin de récupérer les événements culturels.

Les données obtenues peuvent notamment contenir :

- le titre de l’événement ;
- sa description ;
- ses horaires ;
- son adresse ;
- sa ville ;
- son organisateur ;
- ses conditions d’accès ;
- le lien vers la page de l’événement.

Les données brutes sont sauvegardées localement au format JSON afin de conserver une version exploitable indépendamment de l’API.

### 2. Prétraitement des données

Les données issues d’OpenAgenda ne sont pas directement envoyées au modèle.

Une étape de prétraitement permet de :

- sélectionner les champs utiles ;
- supprimer les balises ou contenus inutiles ;
- gérer les valeurs absentes ;
- uniformiser le format des événements ;
- réunir les informations importantes dans un texte cohérent ;
- conserver les métadonnées nécessaires à l’identification des sources.

Chaque événement devient ainsi un document exploitable par LangChain.

### 3. Vectorisation

Le contenu textuel des événements est envoyé au modèle d’embeddings de Mistral AI.

Le modèle transforme chaque document en un vecteur numérique représentant son sens général.

Cette représentation rend possible une recherche sémantique. Une question peut donc retrouver un événement pertinent même lorsque les mots utilisés ne sont pas exactement identiques.

### 4. Indexation dans FAISS

Les vecteurs obtenus sont enregistrés dans un index FAISS.

L’index est ensuite sauvegardé dans le dossier :

```text
data/faiss_index/
```

Cette sauvegarde évite de reconstruire l’intégralité de l’index à chaque lancement de l’API.

---

# Traitement d’une question utilisateur

Lorsqu’un utilisateur envoie une question, le pipeline suivant est exécuté :

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant API as API FastAPI
    participant R as Retriever LangChain
    participant F as Index FAISS
    participant M as Mistral AI

    U->>API: Envoi de la question
    API->>R: Recherche des documents pertinents
    R->>F: Recherche par similarité vectorielle
    F-->>R: Événements les plus proches
    R-->>API: Contexte et métadonnées
    API->>M: Question + contexte
    M-->>API: Réponse générée
    API-->>U: Réponse + sources
```

Le traitement comprend les étapes suivantes :

1. réception de la question par FastAPI ;
2. transformation de la question en vecteur ;
3. recherche des événements les plus proches dans FAISS ;
4. construction d’un contexte à partir des résultats ;
5. transmission de la question et du contexte à Mistral ;
6. génération de la réponse ;
7. retour de la réponse et des sources utilisées.

Le modèle est invité à répondre à partir du contexte retrouvé. Lorsque les documents ne contiennent pas l’information demandée, il doit le signaler plutôt que d’inventer une réponse.

---

# Structure du projet

L’organisation générale du dépôt est la suivante :

```text
rag-cultural-events/
│
├── app/
│   ├── main.py
│   ├── rag.py
│   └── ...
│
├── scripts/
│   ├── fetch_openagenda.py
│   ├── preprocess_events.py
│   ├── build_index.py
│   └── ...
│
├── evaluation/
│   ├── evaluation_dataset.py
│   ├── evaluate_rag.py
│   └── results/
│
├── data/
│   ├── faiss_index/
│   └── ...
│
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## Rôle des dossiers

### `app/`

Ce dossier contient l’application principale et l’API FastAPI.

Il regroupe notamment :

- la définition des routes ;
- le chargement de l’index FAISS ;
- le pipeline RAG ;
- la communication avec Mistral AI ;
- la validation des requêtes et des réponses.

### `scripts/`

Ce dossier contient les scripts nécessaires à la préparation des données :

- récupération des événements ;
- prétraitement ;
- création ou reconstruction de l’index vectoriel.

### `evaluation/`

Ce dossier contient le système d’évaluation automatique du chatbot :

- jeu de questions annotées ;
- réponses attendues ;
- mots-clés attendus ;
- calcul des métriques ;
- export des résultats en CSV et JSON.

### `data/`

Ce dossier contient les données utilisées par le projet, notamment l’index FAISS nécessaire au fonctionnement du chatbot.

Les fichiers sensibles, journaux techniques et données temporaires ne doivent pas être versionnés.

---

# Prérequis

Avant d’installer le projet, il est nécessaire de disposer des éléments suivants :

- Python 3.11 ou une version compatible ;
- `pip` ;
- Git ;
- une clé API Mistral ;
- Docker, uniquement pour l’exécution conteneurisée.

---

# Installation locale

## 1. Cloner le dépôt

```bash
git clone https://github.com/VOTRE-UTILISATEUR/rag-cultural-events.git
cd rag-cultural-events
```

Remplacer `VOTRE-UTILISATEUR` par le nom du compte GitHub hébergeant le projet.

## 2. Créer un environnement virtuel

Sous Windows :

```bash
python -m venv .venv
.venv\Scripts\activate
```

Sous Linux ou macOS :

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Configurer les variables d’environnement

Copier le fichier d’exemple :

Sous Windows :

```bash
copy .env.example .env
```

Sous Linux ou macOS :

```bash
cp .env.example .env
```

Renseigner ensuite la clé API Mistral dans le fichier `.env` :

```env
MISTRAL_API_KEY=votre_cle_api_mistral
```

Le fichier `.env` ne doit jamais être envoyé sur GitHub.

Seul le fichier `.env.example`, ne contenant aucune véritable clé, est versionné.

---

# Préparation des données

Selon l’état du dépôt, les données et l’index FAISS peuvent déjà être disponibles.

Dans le cas contraire, les scripts de préparation doivent être exécutés dans l’ordre suivant.

## 1. Récupérer les données OpenAgenda

```bash
python scripts/fetch_openagenda.py
```

## 2. Prétraiter les événements

```bash
python scripts/preprocess_events.py
```

## 3. Construire l’index FAISS

```bash
python scripts/build_index.py
```

Les noms exacts des scripts peuvent varier selon l’implémentation finale du projet. Le principe reste de collecter les données, de les nettoyer puis de générer l’index vectoriel.

---

# Lancement de l’API

L’API peut être lancée avec Uvicorn :

```bash
uvicorn app.main:app --reload
```

Par défaut, elle est accessible à l’adresse locale suivante :

```text
http://127.0.0.1:8000
```

L’option `--reload` est utile pendant le développement, car elle recharge automatiquement l’application après une modification du code.

Pour une exécution sans rechargement automatique :

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

# Documentation Swagger

FastAPI génère automatiquement une documentation interactive.

Une fois l’API lancée, Swagger est accessible à l’adresse :

```text
http://127.0.0.1:8000/docs
```

Une documentation alternative au format ReDoc est disponible à l’adresse :

```text
http://127.0.0.1:8000/redoc
```

Swagger permet :

- de consulter les endpoints disponibles ;
- de visualiser les paramètres attendus ;
- de tester directement les requêtes ;
- d’observer les codes de réponse ;
- de consulter les modèles de données.

---

# Endpoints de l’API

## Vérification de l’état de l’API

La route racine ou la route de santé, lorsqu’elle est disponible, permet de vérifier que le service fonctionne correctement.

Exemple :

```http
GET /
```

Réponse possible :

```json
{
  "message": "API RAG opérationnelle"
}
```

---

## Poser une question : `/ask`

Cette route permet d’interroger le chatbot.

### Requête

```http
POST /ask
Content-Type: application/json
```

Exemple de corps JSON :

```json
{
  "question": "Quels événements culturels sont proposés à Paris ?"
}
```

### Réponse

Exemple de réponse :

```json
{
  "answer": "Plusieurs événements culturels sont proposés à Paris...",
  "sources": [
    {
      "title": "Nom de l’événement",
      "location": "Paris",
      "url": "Lien vers la source"
    }
  ]
}
```

La réponse exacte dépend des données présentes dans l’index FAISS.

Les sources retournées permettent de vérifier l’origine des informations utilisées par le modèle.

### Exemple avec `curl`

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"Quels événements culturels sont proposés à Paris ?\"}"
```

### Exemple avec Python

```python
import requests

url = "http://127.0.0.1:8000/ask"
payload = {
    "question": "Quels événements culturels sont proposés à Paris ?"
}

response = requests.post(url, json=payload, timeout=60)
response.raise_for_status()

print(response.json())
```

---

## Reconstruire l’index : `/rebuild`

Cette route permet de reconstruire la base vectorielle à partir des données disponibles.

### Requête

```http
POST /rebuild
```

Exemple avec `curl` :

```bash
curl -X POST "http://127.0.0.1:8000/rebuild"
```

### Réponse possible

```json
{
  "message": "Index FAISS reconstruit avec succès"
}
```

La reconstruction peut comprendre :

1. le rechargement des données ;
2. le prétraitement des événements ;
3. la génération des embeddings ;
4. le remplacement de l’ancien index FAISS ;
5. le rechargement du Retriever.

Cette opération peut prendre du temps et consommer des appels à l’API Mistral.

Dans un environnement de production, cet endpoint devrait être protégé par un système d’authentification afin d’éviter une reconstruction non autorisée ou répétée de l’index.

---

# Gestion des erreurs

L’API doit retourner des codes HTTP adaptés selon la situation.

| Code | Signification |
|---:|---|
| `200` | Requête traitée avec succès |
| `400` | Requête invalide ou question vide |
| `422` | Données incompatibles avec le modèle FastAPI |
| `429` | Limite d’appels à l’API externe atteinte |
| `500` | Erreur interne pendant le traitement |
| `503` | Service externe ou index temporairement indisponible |

Les erreurs techniques doivent être distinguées des réponses pour lesquelles aucun événement pertinent n’a été trouvé.

Une absence de résultat pertinent n’est pas nécessairement une panne de l’application. Le chatbot peut répondre qu’il ne dispose pas d’informations suffisantes dans sa base de connaissances.

---

# Lancement avec Docker

Docker permet de lancer l’application dans un environnement isolé et reproductible.

## 1. Construire l’image

Depuis la racine du projet :

```bash
docker build -t rag-cultural-events .
```

## 2. Lancer le conteneur

Sous Linux ou macOS :

```bash
docker run --env-file .env -p 8000:8000 rag-cultural-events
```

Sous Windows PowerShell :

```powershell
docker run --env-file .env -p 8000:8000 rag-cultural-events
```

L’API est ensuite accessible à l’adresse :

```text
http://localhost:8000
```

La documentation Swagger est disponible à l’adresse :

```text
http://localhost:8000/docs
```

## Avantages de la conteneurisation

La conteneurisation garantit :

- un environnement Python identique ;
- l’installation automatique des dépendances ;
- une configuration reproductible ;
- un déploiement plus simple ;
- une meilleure isolation par rapport au système hôte.

---

# Sécurité et bonnes pratiques

Les précautions suivantes sont appliquées ou recommandées :

- ne jamais versionner le fichier `.env` ;
- ne jamais écrire la clé Mistral directement dans le code ;
- fournir un fichier `.env.example` sans secret ;
- valider les données reçues par l’API ;
- limiter la taille des questions ;
- gérer les délais d’attente des services externes ;
- protéger l’endpoint `/rebuild` en production ;
- journaliser les erreurs sans exposer les secrets ;
- maintenir les dépendances à jour.

Le fichier `.gitignore` empêche notamment l’envoi des environnements virtuels, des secrets et des fichiers temporaires sur GitHub.

---

# Stratégie de test et d’évaluation

L’évaluation du chatbot repose sur un jeu de test annoté manuellement contenant **20 questions représentatives** des demandes qu’un utilisateur peut adresser au système.

Chaque cas de test contient notamment :

- un identifiant ;
- une question ;
- une réponse de référence ;
- une liste de mots-clés attendus ;
- un nombre minimal d’éléments à retrouver ;
- une indication permettant de gérer les cas sans résultat attendu ;
- une description du comportement vérifié.

L’objectif n’est pas uniquement de vérifier que l’API répond, mais aussi de mesurer la qualité factuelle et la pertinence des réponses générées.

---

# Jeu de données d’évaluation

Le jeu de test est défini dans :

```text
evaluation/evaluation_dataset.py
```

Les 20 questions couvrent plusieurs situations :

- recherche d’événements par ville ;
- recherche par type d’activité ;
- recherche par date ;
- recherche par public ;
- recherche par lieu ;
- recherche par thématique ;
- recherche d’informations pratiques ;
- cas où aucune information pertinente ne doit être inventée.

Cette diversité permet de tester le fonctionnement global du système plutôt qu’un seul type de question.

---

# Métriques utilisées

L’évaluation automatique calcule plusieurs métriques complémentaires.

## Couverture des mots-clés

La couverture des mots-clés mesure la proportion d’éléments factuels attendus présents dans la réponse générée.

Exemple :

```text
Mots-clés attendus : concert, Paris, gratuit
Mots-clés retrouvés : concert, Paris
Couverture : 2 / 3 = 66,7 %
```

Cette métrique permet de vérifier que le chatbot restitue les principales informations attendues.

---

## Exact Match

L’Exact Match utilisé dans ce projet correspond à la présence du nombre minimal d’éléments factuels attendus.

Une réponse est considérée comme correcte lorsque :

```text
nombre de mots-clés retrouvés >= seuil minimal attendu
```

Cette définition est plus adaptée à un chatbot génératif qu’une comparaison stricte entre deux paragraphes.

En effet, deux réponses peuvent être factuellement équivalentes tout en utilisant des formulations différentes.

Pour les cas où aucun résultat ne doit être trouvé, l’Exact Match vérifie que le chatbot indique correctement l’absence d’information pertinente.

---

## Similarity Score

Le Similarity Score mesure la proximité textuelle entre la réponse générée et la réponse de référence.

Cette métrique est calculée avec la bibliothèque :

```text
RapidFuzz
```

Le score est compris entre 0 et 100.

Un score élevé indique que la réponse générée est proche de la réponse attendue dans sa formulation et son contenu.

Cette métrique doit toutefois être interprétée avec précaution. Une réponse peut être correcte tout en utilisant une formulation différente de la référence.

---

## Temps de réponse

Le temps de réponse mesure la durée nécessaire pour traiter une question complète :

- recherche dans FAISS ;
- construction du contexte ;
- appel au modèle Mistral ;
- génération de la réponse ;
- retour des sources.

Cette métrique permet d’évaluer l’utilisabilité du chatbot.

---

## Couverture des sources

La couverture des sources mesure la proportion de réponses pour lesquelles le système retourne au moins une source issue de la base documentaire.

Cette information améliore la traçabilité des réponses.

---

## Statut automatique

Chaque réponse reçoit un statut automatique :

- correcte ;
- partielle ;
- incorrecte ;
- erreur technique.

Les erreurs techniques sont distinguées des réponses incorrectes afin de ne pas confondre un problème d’infrastructure avec un problème de qualité du modèle.

---

# Lancement de l’évaluation

Avant de lancer l’évaluation, l’API doit être démarrée.

```bash
uvicorn app.main:app --reload
```

Dans un second terminal :

```bash
python evaluation/evaluate_rag.py
```

Le script interroge automatiquement l’endpoint `/ask` pour chaque question du jeu de test.

Une pause est appliquée entre les requêtes afin de limiter les risques d’erreur HTTP `429` liés aux limites de l’API Mistral.

---

# Résultats obtenus

Lors de l’évaluation finale, les résultats suivants ont été obtenus :

| Métrique | Résultat |
|---|---:|
| Nombre total de questions | 20 |
| Questions évaluées | 20 |
| Erreurs techniques | 0 |
| Réponses correctes | 20 |
| Réponses partielles | 0 |
| Réponses incorrectes | 0 |
| Taux de réussite automatique | 100 % |
| Couverture moyenne des mots-clés | 91,3 % |
| Similarity Score moyen | 59,4 % |
| Exact Match | 100 % |
| Temps de réponse moyen | 6,46 s |
| Couverture des sources | 100 % |

Ces résultats montrent que le système retrouve correctement les informations attendues sur le jeu d’évaluation.

Le Similarity Score est plus faible que l’Exact Match car il mesure la proximité de formulation avec la réponse de référence. Le modèle peut produire une réponse factuellement correcte avec une structure ou un vocabulaire différent.

---

# Interprétation des résultats

## Exact Match à 100 %

Le score d’Exact Match indique que les 20 réponses contiennent le nombre minimal d’éléments factuels attendus.

Ce résultat montre que le pipeline RAG restitue correctement les informations essentielles présentes dans la base de connaissances.

---

## Couverture des mots-clés à 91,3 %

La couverture moyenne indique que la grande majorité des éléments attendus sont présents dans les réponses.

Les quelques éléments absents peuvent s’expliquer par :

- une formulation synthétique du modèle ;
- l’absence d’une information secondaire dans les documents retrouvés ;
- la sélection limitée du nombre de documents par le Retriever ;
- une différence de vocabulaire entre la réponse et les mots-clés attendus.

---

## Similarity Score à 59,4 %

Ce score ne signifie pas que les réponses sont seulement correctes à 59,4 %.

Il mesure avant tout la ressemblance textuelle avec une réponse de référence unique.

Les réponses génératives peuvent :

- utiliser des synonymes ;
- changer l’ordre des informations ;
- être plus courtes ;
- être plus détaillées ;
- reformuler les événements.

Le Similarity Score complète donc l’évaluation mais ne doit pas être utilisé seul.

---

## Temps moyen de 6,46 secondes

Le temps moyen inclut l’appel au modèle Mistral.

Ce délai reste compatible avec une démonstration ou un prototype.

Il pourrait être réduit avec :

- un modèle plus rapide ;
- une mise en cache ;
- une meilleure configuration du Retriever ;
- un traitement asynchrone ;
- une infrastructure de production plus performante.

---

# Export des résultats

Le script d’évaluation génère des fichiers exploitables pour l’analyse.

Les résultats peuvent être exportés en :

- CSV ;
- JSON.

Exemple de structure :

```text
evaluation/
└── results/
    ├── evaluation_results.csv
    └── evaluation_results.json
```

Ces exports permettent :

- de conserver une trace des exécutions ;
- de comparer plusieurs versions du système ;
- d’identifier les questions les moins performantes ;
- de produire des graphiques ;
- de présenter les résultats pendant la soutenance.

---

# Processus de validation

La validation du projet suit plusieurs niveaux.

## Tests fonctionnels

Les tests fonctionnels vérifient que :

- l’API démarre ;
- l’index FAISS est chargé ;
- l’endpoint `/ask` accepte une question valide ;
- une réponse est retournée ;
- les sources sont présentes ;
- l’endpoint `/rebuild` fonctionne ;
- les erreurs sont correctement gérées.

## Tests de qualité

Les tests de qualité évaluent :

- la présence des informations attendues ;
- la proximité avec une réponse de référence ;
- l’absence d’hallucination sur les cas sans résultat ;
- la cohérence des sources ;
- le temps de réponse.

## Tests de robustesse

Des cas spécifiques permettent de vérifier le comportement avec :

- une question vide ;
- une question hors sujet ;
- une information absente de la base ;
- une erreur temporaire de l’API Mistral ;
- un index manquant ;
- une limite de requêtes atteinte.

---

# Critères d’acceptation

Le système peut être considéré comme valide lorsque :

- l’API répond sans erreur technique ;
- les sources sont retournées ;
- les informations principales sont présentes ;
- le taux de réussite automatique est satisfaisant ;
- les cas sans résultat ne provoquent pas d’hallucination ;
- le temps de réponse reste acceptable pour une utilisation interactive.

Les seuils peuvent évoluer selon les besoins métier.

---

# Limites actuelles

Malgré les résultats obtenus, le projet présente plusieurs limites.

## Dépendance aux données OpenAgenda

La qualité des réponses dépend directement de la qualité des données récupérées.

Certaines fiches d’événements peuvent contenir :

- des descriptions incomplètes ;
- des horaires imprécis ;
- des adresses manquantes ;
- des informations obsolètes ;
- des doublons.

Le chatbot ne peut pas fournir une information absente de sa base.

---

## Actualisation de la base

L’index FAISS représente les données au moment de sa construction.

Les nouveaux événements ou les modifications apportées à OpenAgenda ne sont pas automatiquement intégrés tant qu’une reconstruction n’est pas lancée.

Une tâche planifiée pourrait permettre une actualisation régulière.

---

## Similarité vectorielle imparfaite

La recherche sémantique peut parfois retourner des événements proches mais pas parfaitement adaptés à la question.

Cela peut se produire lorsque :

- plusieurs événements ont des descriptions similaires ;
- la question est trop vague ;
- les métadonnées sont insuffisantes ;
- le nombre de documents récupérés est trop faible ou trop élevé.

---

## Risque d’hallucination

Même avec un contexte documentaire, un modèle de langage peut ajouter une information non présente dans les sources.

Le prompt limite ce comportement, mais ne peut pas le supprimer totalement.

Les sources retournées permettent à l’utilisateur de vérifier les informations.

---

## Limites de l’API Mistral

Le système dépend d’un service externe.

Il peut donc être affecté par :

- des interruptions de service ;
- des changements tarifaires ;
- des limites de requêtes ;
- des erreurs HTTP `429` ;
- une modification future des modèles disponibles.

---

## Temps de réponse

Le temps de réponse dépend principalement de l’appel au modèle conversationnel.

Une moyenne de plusieurs secondes est acceptable pour un prototype, mais pourrait être améliorée pour une application à fort trafic.

---

## Sécurité de l’endpoint `/rebuild`

Dans sa forme actuelle, l’endpoint de reconstruction est adapté à une démonstration.

En production, il devrait être protégé afin d’éviter :

- les reconstructions répétées ;
- la consommation abusive d’appels Mistral ;
- la suppression accidentelle de l’index ;
- les accès non autorisés.

---

# Améliorations possibles

Plusieurs évolutions pourraient améliorer le système.

## Filtrage par métadonnées

L’ajout de filtres permettrait de restreindre les résultats selon :

- la ville ;
- la date ;
- le type d’événement ;
- le public ;
- le tarif ;
- l’accessibilité.

La combinaison de filtres structurés et de recherche vectorielle améliorerait la précision.

---

## Re-ranking

Un modèle de re-ranking pourrait reclasser les documents retournés par FAISS avant leur envoi au modèle de langage.

Cette étape permettrait de conserver uniquement les événements les plus pertinents.

---

## Similarité sémantique pour l’évaluation

Le Similarity Score actuel repose sur une comparaison textuelle.

Une future version pourrait comparer les embeddings de la réponse générée et de la réponse attendue.

Cela permettrait de mieux reconnaître deux formulations différentes ayant le même sens.

---

## Mise en cache

Une mémoire cache pourrait stocker les réponses aux questions fréquentes.

Cela réduirait :

- le temps de réponse ;
- le coût des appels API ;
- le risque de limite de requêtes.

---

## Interface utilisateur

Une interface web pourrait être ajoutée avec :

- un champ de saisie ;
- un historique de conversation ;
- des filtres ;
- l’affichage des sources ;
- des liens directs vers OpenAgenda.

---

## Authentification

Une authentification permettrait de protéger :

- l’endpoint `/rebuild` ;
- les fonctions d’administration ;
- les statistiques ;
- les journaux.

---

## Mise à jour automatique

Une tâche planifiée pourrait :

1. récupérer les nouveaux événements ;
2. mettre à jour les données ;
3. reconstruire l’index ;
4. valider le nouvel index ;
5. remplacer l’ancienne version.

---

## Observabilité

Une version de production pourrait intégrer :

- des journaux structurés ;
- des métriques ;
- un suivi des erreurs ;
- un suivi du temps de réponse ;
- un historique des questions ;
- une surveillance du taux d’échec Mistral.

---

## Évaluation humaine

L’évaluation automatique pourrait être complétée par une grille humaine portant sur :

- la pertinence ;
- la clarté ;
- la fidélité aux sources ;
- l’utilité ;
- la qualité rédactionnelle.

---

# Déploiement

Le projet est conçu pour être lancé localement ou dans un conteneur Docker.

Pour une mise en production, plusieurs solutions sont envisageables :

- serveur Linux ;
- machine virtuelle ;
- service de conteneurs ;
- plateforme cloud ;
- service d’hébergement compatible Docker.

Le déploiement nécessite au minimum :

- l’application ;
- les dépendances ;
- l’index FAISS ;
- la variable `MISTRAL_API_KEY` ;
- un port exposé pour FastAPI.

---

# Démonstration recommandée

Lors de la soutenance, la démonstration peut suivre ce scénario :

1. présenter rapidement l’architecture ;
2. montrer les données OpenAgenda ;
3. montrer l’index FAISS ;
4. lancer l’API ;
5. ouvrir Swagger ;
6. envoyer une question pertinente ;
7. montrer la réponse et les sources ;
8. tester une question sans résultat ;
9. présenter l’endpoint `/rebuild` ;
10. montrer les résultats de l’évaluation automatique ;
11. expliquer les limites et les améliorations possibles.

Exemples de questions de démonstration :

```text
Quels événements culturels sont proposés à Paris ?
```

```text
Quels événements sont adaptés aux enfants ?
```

```text
Existe-t-il un événement gratuit autour de la musique ?
```

```text
Quel événement inexistant est organisé sur Mars ?
```

La dernière question permet de vérifier que le système n’invente pas de résultat lorsque l’information n’existe pas dans la base.

---

# Reproductibilité

Le projet fournit les éléments nécessaires à sa reproduction :

- code source versionné ;
- fichier `requirements.txt` ;
- fichier `.env.example` ;
- Dockerfile ;
- instructions d’installation ;
- scripts de préparation ;
- index FAISS ;
- jeu de données d’évaluation ;
- résultats exportés ;
- documentation de l’API.

La seule information non versionnée est la clé API Mistral.

---

# Compétences mobilisées

Ce projet met en œuvre plusieurs compétences techniques :

- collecte de données via une API ;
- nettoyage et transformation de données ;
- utilisation d’un modèle d’embeddings ;
- recherche vectorielle ;
- architecture RAG ;
- intégration d’un grand modèle de langage ;
- développement d’une API REST ;
- validation avec Pydantic ;
- documentation Swagger ;
- conteneurisation Docker ;
- gestion des variables d’environnement ;
- automatisation des tests ;
- définition de métriques ;
- analyse des résultats ;
- gestion de versions avec Git et GitHub.

---

# Conclusion

Ce projet démontre la mise en œuvre complète d’un chatbot RAG appliqué aux événements culturels.

Le système associe :

- les données OpenAgenda ;
- les embeddings Mistral ;
- l’indexation FAISS ;
- l’orchestration LangChain ;
- la génération Mistral ;
- une API FastAPI ;
- un système d’évaluation automatique.

L’évaluation menée sur 20 questions a obtenu :

- 100 % de réussite automatique ;
- 100 % d’Exact Match ;
- 91,3 % de couverture moyenne des mots-clés ;
- 59,4 % de Similarity Score moyen ;
- 100 % de couverture des sources ;
- 0 erreur technique.

Ces résultats montrent que le prototype répond correctement aux questions représentées dans le jeu de test tout en fournissant des sources vérifiables.

Le projet peut encore être amélioré avec des filtres structurés, un re-ranking, une mise en cache, une interface utilisateur et un mécanisme de mise à jour automatique.

---

# Auteur

**Baptiste Bonnet**

Projet réalisé dans le cadre de la formation OpenClassrooms.
