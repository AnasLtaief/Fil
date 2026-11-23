"""Bilingual text for the synthetic demo data (English and French).

Everything here is invented. Student and staff names (and the keys S-01 ... S-20)
do not refer to real people.
"""

# Case descriptions, keyed by scenario
DESCRIPTIONS = {
    "A1": {
        "en": "Absent from most tutorials over the last month and no longer answering messages on the course group.",
        "fr": "Absent à la plupart des TD depuis un mois et ne répond plus aux messages sur le groupe du cours.",
    },
    "A2": {
        "en": "Missed two of the last three sessions and failed the mid-term after solid results last semester. "
              "Seems withdrawn in class.",
        "fr": "A manqué deux des trois dernières séances et a échoué au partiel alors que ses résultats du semestre "
              "dernier étaient solides. Semble en retrait en cours.",
    },
    "A3": {
        "en": "Grades dropped sharply between the first and second assessments; did not sit one quiz.",
        "fr": "Les notes ont nettement baissé entre la première et la deuxième évaluation ; absent à un test.",
    },
    "A4": {
        "en": "Three project deliverables submitted late or not at all this month. Work quality is fine when submitted.",
        "fr": "Trois livrables de projet rendus en retard ou non rendus ce mois-ci. La qualité est correcte quand le "
              "travail est rendu.",
    },
    "A5": {
        "en": "Mentioned after class that things are difficult at home at the moment. Noticeably quieter than usual.",
        "fr": "A mentionné après le cours que la situation est difficile à la maison en ce moment. Nettement plus "
              "silencieux que d'habitude.",
    },
    "A6": {
        "en": "Asked several times whether the programme matches the career they want; unsure about the internship "
              "choice.",
        "fr": "A demandé plusieurs fois si la filière correspond au métier visé ; hésite sur le choix du stage.",
    },
    "A7": {
        "en": "Something seems off lately but nothing specific in grades or attendance yet. Flagging so someone can "
              "check in.",
        "fr": "Quelque chose semble ne pas aller ces derniers temps, sans signal précis dans les notes ou "
              "l'assiduité. Je le signale pour qu'on prenne contact.",
    },
    "A8": {
        "en": "Often sits alone, has stopped joining group work, and missed four sessions.",
        "fr": "Reste souvent seul, ne participe plus aux travaux de groupe et a manqué quatre séances.",
    },
    "B1": {
        "en": "I am struggling with the algorithms course and I am afraid of failing the next exam. I would like help "
              "to catch up.",
        "fr": "J'ai des difficultés en algorithmique et j'ai peur d'échouer au prochain examen. J'aimerais de l'aide "
              "pour rattraper mon retard.",
    },
    "B2": {
        "en": "I have been feeling very overwhelmed for a few weeks and I cannot concentrate anymore. I would like to "
              "talk to someone.",
        "fr": "Je me sens complètement dépassé depuis quelques semaines et je n'arrive plus à me concentrer. "
              "J'aimerais parler à quelqu'un.",
    },
    "B3": {
        "en": "I need help with my enrolment certificate and a delay in my scholarship payment.",
        "fr": "J'ai besoin d'aide pour mon certificat d'inscription et un retard de versement de ma bourse.",
    },
    "B4": {
        "en": "I would like advice on choosing my summer internship and preparing my CV.",
        "fr": "J'aimerais des conseils pour choisir mon stage d'été et préparer mon CV.",
    },
    "B5": {
        "en": "I never manage to finish my work on time. I would like methods to organise my week.",
        "fr": "Je n'arrive jamais à finir mon travail à temps. J'aimerais des méthodes pour organiser ma semaine.",
    },
    "B7": {
        "en": "Exam stress is affecting my sleep and I keep putting off revision. I do not know who to ask.",
        "fr": "Le stress des examens perturbe mon sommeil et je repousse sans cesse mes révisions. Je ne sais pas à "
              "qui m'adresser.",
    },
}

ASSESSMENT_NOTES = {
    "academic": {
        "en": "Met the student. Gaps in prerequisites from last year explain most of the difficulty. Motivated to "
              "catch up.",
        "fr": "Entretien avec l'étudiant. Des lacunes sur les prérequis de l'an dernier expliquent l'essentiel des "
              "difficultés. Motivé pour rattraper.",
    },
    "attendance": {
        "en": "Absences linked to a long commute and a part-time job. Agreed to look for a workable schedule.",
        "fr": "Absences liées à un long trajet et à un emploi à temps partiel. Accord pour chercher un emploi du "
              "temps tenable.",
    },
    "study_methods": {
        "en": "Work is understood but poorly planned. Would benefit from a structured weekly method.",
        "fr": "Le contenu est compris mais le travail est mal planifié. Une méthode hebdomadaire structurée aiderait.",
    },
    "wellbeing": {
        "en": "Personal context discussed in confidence. Student agrees to meet the counselling service.",
        "fr": "Contexte personnel abordé en toute confidentialité. L'étudiant accepte de rencontrer le service "
              "d'écoute.",
    },
    "administrative": {
        "en": "Purely administrative issue; documents identified.",
        "fr": "Question purement administrative ; documents identifiés.",
    },
    "orientation": {
        "en": "Interested in data roles; needs help comparing internship offers.",
        "fr": "Intéressé par les métiers de la donnée ; a besoin d'aide pour comparer les offres de stage.",
    },
}

REFERRAL_REASONS = {
    "academic": {"en": "Targeted help on prerequisites.", "fr": "Aide ciblée sur les prérequis."},
    "attendance": {"en": "Agree a realistic attendance plan.", "fr": "Établir un plan d'assiduité réaliste."},
    "study_methods": {"en": "Planning and time management.", "fr": "Planification et gestion du temps."},
    "wellbeing": {"en": "Confidential support beyond our role.", "fr": "Soutien confidentiel hors de notre rôle."},
    "administrative": {"en": "Scholarship file to unblock.", "fr": "Dossier de bourse à débloquer."},
    "orientation": {"en": "Internship and CV advice.", "fr": "Conseils stage et CV."},
}

ACTIONS = {
    "academic": [
        {"en": "Book three tutoring sessions before the exam", "fr": "Réserver trois séances de tutorat avant l'examen"},
        {"en": "Share last year's practice exercises", "fr": "Partager les exercices d'entraînement de l'an dernier"},
    ],
    "attendance": [
        {"en": "Follow-up meeting with the student", "fr": "Entretien de suivi avec l'étudiant"},
        {"en": "Check attendance after two weeks", "fr": "Vérifier l'assiduité après deux semaines"},
    ],
    "study_methods": [
        {"en": "Enrol in the time management workshop", "fr": "Inscrire à l'atelier gestion du temps"},
        {"en": "Agree a deadline plan for the project", "fr": "Convenir d'un calendrier de rendus pour le projet"},
    ],
    "wellbeing": [
        {"en": "Confirm the first counselling appointment took place",
         "fr": "Confirmer que le premier rendez-vous d'écoute a eu lieu"},
    ],
    "administrative": [
        {"en": "Send the scholarship file to student affairs", "fr": "Transmettre le dossier de bourse au bureau des "
                                                                     "affaires estudiantines"},
    ],
    "orientation": [
        {"en": "Meeting with the professional relations office",
         "fr": "Rendez-vous avec le bureau des relations professionnelles"},
    ],
}

ACTION_DONE_COMMENT = {"en": "Done, the student attended.", "fr": "Fait, l'étudiant était présent."}

DECISION_REASONS = {
    "rejected": {
        "en": "Grade drop is explained by an exam timetable clash already fixed by the department. Monitor only.",
        "fr": "La baisse s'explique par un conflit d'emploi du temps d'examens déjà corrigé par le département. "
              "Simple suivi.",
    },
    "modified": {
        "en": "Exams start in two weeks, so this cannot wait: urgency raised to medium.",
        "fr": "Les examens commencent dans deux semaines, ce n'est pas différable : urgence portée à moyenne.",
    },
}

OUTCOME_NOTES = {
    "resolved": {
        "en": "Situation back to normal; the student confirmed the support helped.",
        "fr": "Situation revenue à la normale ; l'étudiant confirme que l'accompagnement a aidé.",
    },
    "partly_resolved": {
        "en": "Clear progress, but one module remains at risk. Student knows to come back if needed.",
        "fr": "Progrès nets, mais un module reste à risque. L'étudiant sait qu'il peut revenir.",
    },
    "referred_onward": {
        "en": "Now followed by the counselling service; our case is closed.",
        "fr": "Désormais suivi par le service d'écoute ; notre dossier est clos.",
    },
}

RESOURCES = [
    # code, type, category, name_en, name_fr, student_visible
    ("tutoring", "tutoring", "academic", "Peer tutoring programme", "Programme de tutorat par les pairs", True),
    ("advising", "advisor_meeting", "attendance", "Academic advising office", "Bureau du conseil académique", True),
    ("coaching", "coaching", "study_methods", "Study skills coaching", "Coaching méthodes de travail", True),
    ("workshop", "workshop", "study_methods", "Time management workshop", "Atelier gestion du temps", True),
    ("counselling", "counselling", "wellbeing", "Student counselling service",
     "Service d'écoute et de soutien psychologique", True),
    ("student_affairs", "admin_office", "administrative", "Student affairs office",
     "Bureau des affaires estudiantines", True),
    ("financial_aid", "admin_office", "administrative", "Scholarships and financial aid",
     "Bourses et aides financières", True),
    ("pro_relations", "professional_relations", "orientation", "Professional relations and internships",
     "Relations professionnelles et stages", True),
]


# Short feedback comments left by students after closure (invented)
FEEDBACK_COMMENTS = {
    5: {"en": "I was heard quickly and knew what would happen next.",
        "fr": "J'ai été écouté rapidement et je savais ce qui allait se passer ensuite."},
    4: {"en": "Helpful. The follow-up call was reassuring.",
        "fr": "Très utile. L'appel de suivi était rassurant."},
    3: {"en": "The support helped but took a bit long to start.",
        "fr": "L'accompagnement a aidé mais a mis un peu de temps à démarrer."},
}
