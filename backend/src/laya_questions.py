# Move this to choice <=

RISK_DEFINITIONS = {
    "Transversal": (
        "Au moins deux risques naturels distincts sont traités dans "
        "une approche intégrée de prévention ou de résilience."
    ),
    "Canicule et chaleur": (
        "Canicules, vagues de chaleur, îlots de chaleur urbains "
        "ou surchauffe des bâtiments."
    ),
    "Sécheresse": (
        "Sécheresse météorologique, agricole ou hydrologique, "
        "pénurie d'eau ou tensions sur la ressource hydrique."
    ),
    "Inondation pluviale": (
        "Inondations dues aux pluies intenses, au ruissellement "
        "ou au débordement des réseaux d'assainissement. "
        "Exclure les crues de cours d'eau."
    ),
    "Inondation fluviale": (
        "Crues et débordements de fleuves, rivières et autres "
        "cours d'eau."
    ),
    "Submersion marine et érosion côtière": (
        "Submersions marines, érosion du littoral ou recul du trait de côte."
    ),
    "Retrait-gonflement des argiles": (
        "Variations d'humidité des sols argileux provoquant "
        "des mouvements de terrain ou des dommages aux bâtiments."
    ),
    "Incendie et dépérissement forestier": (
        "Feux de forêt, incendies de végétation ou dépérissement "
        "des arbres et écosystèmes forestiers."
    ),
    "Tempête et vent violent": (
        "Tempêtes, vents violents et rafales extrêmes."
    ),
    "Mouvement de terrain": (
        "Glissements de terrain, éboulements, chutes de blocs, "
        "effondrements ou coulées de boue. Exclure le retrait-gonflement "
        "des argiles."
    ),
    "Grêle": (
        "Épisodes de grêle et réduction des dommages causés "
        "aux personnes, cultures, bâtiments et infrastructures."
    )
}


def make_risk_question(label, definition):
    return {
        "type": "choice",
        "instructions": (
            f"Déterminez si l'initiative traite directement le risque : "
            f"{label}. {definition} "
            "Répondez A (OUI) uniquement si le risque constitue un "
            "objectif explicite et que des actions concrètes de prévention, "
            "d'adaptation, de protection, de surveillance ou de gestion "
            "sont décrites. "
            "Répondez B (NON) si le risque est seulement mentionné, "
            "si les actions ne lui sont pas directement liées "
            "ou si les informations sont insuffisantes. "
            "Ne faites aucune déduction à partir du seul contexte climatique."
        ),
        "criteria": {
            "A": "Le risque est directement traité par des actions concrètes.",
            "B": "Le risque n'est pas directement traité ou les preuves sont insuffisantes."
        }
    }


RISK_QUESTIONS = {
    label: make_risk_question(label, definition)
    for label, definition in RISK_DEFINITIONS.items()
}

QUESTIONS = {
    label: make_risk_question(label, definition)
    for label, definition in RISK_DEFINITIONS.items()
}


OTHER_QUESTIONS = {
        "type_initiative": {
            "type": "choice",
            "instructions": (
                "Quelle est la nature principale de l'initiative décrite dans le texte ? "
                "Identifiez ce qui est concrètement proposé, développé ou mis en œuvre. "
                "Choisissez une seule catégorie. Ne confondez pas la nature de "
                "l'initiative avec le type d'organisation qui la porte."
            ),
            "criteria": {
                "outil ou service": (
                    "Outil numérique ou physique, application, plateforme, logiciel, "
                    "système technique ou service proposé aux utilisateurs."
                ),
                "initiative de terrain": (
                    "Action concrète mise en œuvre sur le terrain : projet local, "
                    "aménagement, intervention, expérimentation territoriale, "
                    "chantier ou opération concrète."
                ),
                "source d'information": (
                    "Dispositif dont la fonction principale est de fournir, centraliser "
                    "ou diffuser des informations, des données ou des indicateurs : "
                    "observatoire, portail, base de données ou cartographie."
                ),
                "guide ou méthode": (
                    "Document ou démarche méthodologique visant à accompagner les "
                    "acteurs : guide pratique, référentiel, protocole, méthode, "
                    "recommandations ou outil d'aide à la décision."
                ),
                "entreprise": (
                    "Entreprise ou structure commerciale dont l'activité, le produit "
                    "ou la solution constitue directement l'initiative présentée."
                )
            }
        },

        "type_porteur_initiative": {
            "type": "choice",
            "instructions": (
                "Quel type d'organisation est principalement responsable du "
                "développement, du financement ou de la mise en œuvre de l'initiative ? "
                "Identifiez le porteur principal et non les simples partenaires. "
                "Choisissez une seule catégorie."
            ),
        "criteria": {
            "collectivite": (
                "Collectivité territoriale ou administration locale : commune, "
                "ville, intercommunalité, département, région ou établissement "
                "public de coopération intercommunale."
            ),
            "entreprise": (
                "Entreprise privée, société commerciale, bureau d'études "
                "ou acteur économique privé."
            ),
            "etat_et_operateur_public": (
                "État, ministère, administration nationale, établissement public "
                "ou opérateur public national."
            ),
            "association": (
                "Association à but non lucratif, ONG, fondation ou organisation "
                "de la société civile."
            ),
            "recherche": (
                "Université, laboratoire, institut de recherche ou organisme "
                "scientifique."
            ),
            "mixte": (
                "Initiative portée conjointement par plusieurs organisations "
                "de catégories différentes, sans porteur principal clairement "
                "identifiable."
            )
        }
    },

    "maturite": {
        "type": "choice",
        "instructions": (
            "Quel est le niveau de maturité de l'initiative au moment décrit "
            "dans le texte ? Évaluez son état réel d'avancement, et non son "
            "niveau d'ambition ou ses objectifs futurs. Choisissez une seule "
            "catégorie."
        ),
        "criteria": {
            "idee": (
                "Concept, proposition ou projet envisagé, sans expérimentation "
                "ni mise en œuvre concrète documentée."
            ),
            "experimentation": (
                "Initiative en phase de test, de pilote, de démonstration ou "
                "d'expérimentation, généralement à une échelle limitée."
            ),
            "déployé": (
                "Initiative effectivement mise en œuvre ou opérationnelle, "
                "mais sans évaluation formalisée de ses résultats clairement "
                "documentée."
            ),
            "déployé et évalué avec résultats": (
                "Initiative mise en œuvre et ayant fait l'objet d'une évaluation "
                "documentée, avec des résultats, indicateurs ou retours "
                "d'expérience disponibles."
            )
        }
    },

    "domaine": {
        "type": "choice",
        "instructions": (
            "Quel est le principal domaine d'application de l'initiative ? "
            "Identifiez le secteur ou la politique publique principalement "
            "concerné par les actions décrites. Ne choisissez pas un domaine "
            "simplement parce qu'il est mentionné de manière secondaire. "
            "Choisissez une seule catégorie."
        ),
        "criteria": {
            "bâtiment": (
                "Bâtiments résidentiels, tertiaires ou publics, construction, "
                "rénovation, performance et adaptation du bâti."
            ),
            "espace public et urbanisme": (
                "Aménagement urbain, planification territoriale, espaces publics, "
                "végétalisation, sols urbains et aménagement du territoire."
            ),
            "eau": (
                "Gestion de la ressource en eau, assainissement, réseaux, "
                "hydrologie, cours d'eau, eaux pluviales et gestion des inondations."
            ),
            "agriculture et alimentation": (
                "Agriculture, élevage, systèmes alimentaires, irrigation, "
                "adaptation des pratiques agricoles et sécurité alimentaire."
            ),
            "forêt et biodiversité": (
                "Gestion forestière, espaces naturels, biodiversité, écosystèmes, "
                "restauration écologique et protection des milieux naturels."
            ),
            "santé et social": (
                "Santé publique, prévention sanitaire, vulnérabilité des "
                "populations, protection sociale et accompagnement des personnes."
            ),
            "mobilité et infrastructures": (
                "Transport, mobilité, routes, voies ferrées, réseaux techniques "
                "et infrastructures de communication ou d'énergie."
            ),
            "économie et emploi": (
                "Activités économiques, entreprises, développement économique, "
                "emploi, tourisme, assurance et résilience économique."
            ),
            "culture et patrimoine": (
                "Patrimoine culturel, monuments, sites historiques, équipements "
                "culturels et préservation du patrimoine."
            ),
            "gouvernance et organisation": (
                "Politiques publiques, planification, gestion des risques, "
                "coordination des acteurs, gouvernance, sensibilisation, "
                "formation et organisation institutionnelle."
            )
        }
    }
}

QUESTIONS.update(OTHER_QUESTIONS)
