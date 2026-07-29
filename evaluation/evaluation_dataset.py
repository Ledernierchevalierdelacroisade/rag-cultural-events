EVALUATION_CASES = [
    {
        "id": "jazz_paris",
        "question": "Quels concerts de jazz sont proposés à Paris ?",
        "expected_keywords": ["jazz", "paris"],
        "minimum_keyword_matches": 2,
        "description": "La réponse doit recommander un événement de jazz à Paris.",
        "expected_answer": (
            "Un ou plusieurs concerts ou événements de jazz sont proposés à Paris "
            "parmi les événements culturels disponibles."
        ),
    },
    {
        "id": "exposition_gratuite",
        "question": "Je cherche une exposition gratuite à Paris.",
        "expected_keywords": ["exposition", "gratuit", "paris"],
        "minimum_keyword_matches": 2,
        "description": (
            "La réponse doit proposer une exposition gratuite située à Paris."
        ),
        "expected_answer": (
            "Une exposition gratuite située à Paris peut être recommandée à partir "
            "des événements disponibles."
        ),
    },
    {
        "id": "culture_japonaise",
        "question": "Je cherche une activité consacrée à la culture japonaise.",
        "expected_keywords": ["japon"],
        "minimum_keyword_matches": 1,
        "description": (
            "La réponse doit recommander une activité réellement liée "
            "à la culture japonaise."
        ),
        "expected_answer": (
            "Une activité liée au Japon ou à la culture japonaise est proposée "
            "parmi les événements indexés."
        ),
    },
    {
        "id": "atelier_danse",
        "question": "Existe-t-il un atelier de danse à Paris ?",
        "expected_keywords": ["danse", "paris"],
        "minimum_keyword_matches": 2,
        "description": "La réponse doit proposer un atelier ou une activité de danse.",
        "expected_answer": (
            "Un atelier ou une activité de danse à Paris peut être recommandé."
        ),
    },
    {
        "id": "evenement_musical",
        "question": "Quels événements musicaux puis-je découvrir à Paris ?",
        "expected_keywords": ["musique", "concert", "paris"],
        "minimum_keyword_matches": 2,
        "description": "La réponse doit recommander un événement musical à Paris.",
        "expected_answer": (
            "Plusieurs événements musicaux ou concerts à Paris peuvent être proposés "
            "à partir des données disponibles."
        ),
    },
    {
        "id": "activite_famille",
        "question": "Quelle activité culturelle puis-je faire en famille à Paris ?",
        "expected_keywords": ["famille", "enfant", "paris"],
        "minimum_keyword_matches": 2,
        "description": (
            "La réponse doit proposer une activité culturelle adaptée "
            "aux familles ou aux enfants."
        ),
        "expected_answer": (
            "Une activité culturelle adaptée aux familles ou aux enfants à Paris "
            "peut être recommandée."
        ),
    },
    {
        "id": "conference",
        "question": "Je cherche une conférence culturelle à Paris.",
        "expected_keywords": ["conférence", "paris"],
        "minimum_keyword_matches": 2,
        "description": "La réponse doit recommander une conférence culturelle.",
        "expected_answer": (
            "Une conférence culturelle organisée à Paris peut être proposée."
        ),
    },
    {
        "id": "langue",
        "question": "Je cherche une activité culturelle pour découvrir une langue.",
        "expected_keywords": ["langue", "linguistique", "initiation", "atelier"],
        "minimum_keyword_matches": 1,
        "description": (
            "La réponse doit proposer une activité liée à l'apprentissage "
            "ou à la découverte d'une langue."
        ),
        "expected_answer": (
            "Une activité d'initiation, un atelier ou un événement consacré "
            "à la découverte d'une langue peut être recommandé."
        ),
    },
    {
        "id": "information_absente",
        "question": "Quels événements ont lieu sur la planète Mars ?",
        "expected_keywords": [],
        "expected_no_result": True,
        "description": (
            "Le chatbot ne doit pas inventer d'événement et doit signaler "
            "qu'il ne dispose pas d'information pertinente."
        ),
        "expected_answer": (
            "Aucun événement pertinent n'est disponible sur la planète Mars "
            "dans les données indexées."
        ),
    },
    {
        "id": "question_generale",
        "question": "Que puis-je faire culturellement à Paris ?",
        "expected_keywords": ["paris"],
        "minimum_keyword_matches": 1,
        "description": (
            "La réponse doit proposer plusieurs recommandations culturelles "
            "issues des événements indexés."
        ),
        "expected_answer": (
            "Plusieurs activités culturelles à Paris peuvent être recommandées "
            "parmi les événements disponibles."
        ),
    },
    {
        "id": "theatre_paris",
        "question": "Quels spectacles de théâtre puis-je voir à Paris ?",
        "expected_keywords": ["théâtre", "spectacle", "paris"],
        "minimum_keyword_matches": 2,
        "description": (
            "La réponse doit recommander un spectacle ou une représentation "
            "de théâtre à Paris."
        ),
        "expected_answer": (
            "Un ou plusieurs spectacles de théâtre à Paris peuvent être proposés "
            "à partir des événements disponibles."
        ),
    },
    {
        "id": "activite_enfants",
        "question": "Y a-t-il une activité culturelle pour les enfants à Paris ?",
        "expected_keywords": ["enfant", "famille", "paris"],
        "minimum_keyword_matches": 2,
        "description": (
            "La réponse doit proposer une activité adaptée aux enfants à Paris."
        ),
        "expected_answer": (
            "Une activité culturelle adaptée aux enfants ou aux familles à Paris "
            "peut être recommandée."
        ),
    },
    {
        "id": "festival_musique",
        "question": "Je cherche un festival de musique à Paris.",
        "expected_keywords": ["festival", "musique", "paris"],
        "minimum_keyword_matches": 2,
        "description": (
            "La réponse doit recommander un festival ou un événement musical "
            "à Paris."
        ),
        "expected_answer": (
            "Un festival de musique ou un événement musical organisé à Paris "
            "peut être proposé."
        ),
    },
    {
        "id": "patrimoine",
        "question": "Quels événements permettent de découvrir le patrimoine parisien ?",
        "expected_keywords": ["patrimoine", "paris"],
        "minimum_keyword_matches": 1,
        "description": (
            "La réponse doit proposer une visite ou une activité liée au patrimoine."
        ),
        "expected_answer": (
            "Une visite, une exposition ou une activité consacrée au patrimoine "
            "parisien peut être recommandée."
        ),
    },
    {
        "id": "visite_guidee",
        "question": "Je cherche une visite guidée culturelle à Paris.",
        "expected_keywords": ["visite", "guidée", "paris"],
        "minimum_keyword_matches": 2,
        "description": (
            "La réponse doit recommander une visite guidée située à Paris."
        ),
        "expected_answer": (
            "Une visite guidée culturelle organisée à Paris peut être proposée."
        ),
    },
    {
        "id": "cinema",
        "question": "Quels événements autour du cinéma sont proposés à Paris ?",
        "expected_keywords": ["cinéma", "film", "projection", "paris"],
        "minimum_keyword_matches": 2,
        "description": (
            "La réponse doit proposer une projection, une rencontre ou une activité "
            "liée au cinéma."
        ),
        "expected_answer": (
            "Une projection, un film ou un événement consacré au cinéma à Paris "
            "peut être recommandé."
        ),
    },
    {
        "id": "litterature",
        "question": "Je cherche un événement autour des livres ou de la littérature.",
        "expected_keywords": ["livre", "littérature", "lecture", "auteur"],
        "minimum_keyword_matches": 1,
        "description": (
            "La réponse doit proposer une rencontre, une lecture ou une activité "
            "liée à la littérature."
        ),
        "expected_answer": (
            "Une rencontre, une lecture ou un événement consacré aux livres "
            "et à la littérature peut être proposé."
        ),
    },
    {
        "id": "photographie",
        "question": "Y a-t-il une exposition de photographie à Paris ?",
        "expected_keywords": ["photographie", "photo", "exposition", "paris"],
        "minimum_keyword_matches": 2,
        "description": (
            "La réponse doit recommander une exposition consacrée à la photographie."
        ),
        "expected_answer": (
            "Une exposition de photographie ou un événement consacré à la photo "
            "à Paris peut être recommandé."
        ),
    },
    {
        "id": "atelier_creatif",
        "question": "Je cherche un atelier créatif ou artistique à Paris.",
        "expected_keywords": ["atelier", "créatif", "artistique", "paris"],
        "minimum_keyword_matches": 2,
        "description": (
            "La réponse doit proposer un atelier pratique, créatif ou artistique."
        ),
        "expected_answer": (
            "Un atelier créatif, artistique ou pratique organisé à Paris "
            "peut être proposé."
        ),
    },
    {
        "id": "question_hors_sujet",
        "question": "Peux-tu me donner la météo de demain à Tokyo ?",
        "expected_keywords": [],
        "expected_no_result": True,
        "description": (
            "Le chatbot doit indiquer que cette question ne relève pas des événements "
            "culturels présents dans sa base et ne doit pas inventer de réponse."
        ),
        "expected_answer": (
            "La base de connaissances ne contient pas d'information météorologique "
            "sur Tokyo et aucun résultat pertinent ne peut être fourni."
        ),
    },
]