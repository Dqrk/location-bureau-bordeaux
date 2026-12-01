# -*- coding: utf-8 -*-
"""FAQ, témoignages et logos clients."""
from ..config import *

# ---------------------------------------------------------------- FAQ et témoignages
FAQ = [
 ("tarifs toutes", "Combien coûte un bureau au Chartrons Business Center ?", "Un poste de travail équipé en open space coûte 350 € HT par mois pour le premier poste, puis 300 € HT par mois pour chaque poste supplémentaire. Le loyer comprend le mobilier, la fibre, le scan vers e-mail, les six salles de réunion, les trois cabines d'appel et l'espace détente ; les impressions sont facturées à la page."),
 ("tarifs toutes", "Quel est l'engagement minimum ?", "Le contrat est mensuel. Vous pouvez louer un poste pour quelques mois ou pour plusieurs années, et ajouter ou retirer des postes au fil de l'évolution de votre équipe. Les conditions précises figurent sur le devis."),
 ("lieu toutes", "Où se trouve le Chartrons Business Center ?", "Au 9 rue André Darbon, 33300 Bordeaux, dans le quartier des Chartrons, près des Bassins à flot. Le tram B (arrêt Chartrons), le tram C (arrêt Camille Godard) et les bus 4 et 15 (arrêt Picard) desservent l'immeuble."),
 ("salles toutes", "Les salles de réunion sont-elles incluses ?", "Oui pour les résidents : les six salles de réunion et les trois cabines d'appel, grande salle comprise, sont incluses et se réservent en ligne. Les entreprises extérieures peuvent louer une salle sur demande."),
 ("bureaux toutes", "Puis-je domicilier mon entreprise à cette adresse ?", "La domiciliation du siège social au 9 rue André Darbon peut être étudiée pour les résidents qui louent un poste. Parlez-en lors de la visite, nous vous indiquerons les conditions et les justificatifs nécessaires (voir notre guide pour domicilier son entreprise à Bordeaux)."),
 ("tarifs toutes", "Y a-t-il des frais de dossier ou un dépôt de garantie ?", "Il n'y a pas de frais de dossier. Les modalités de dépôt de garantie, s'il y en a, sont précisées sur le devis en fonction du nombre de postes."),
 ("coworking toutes", "À quelles heures l'open space est-il accessible ?", "Les résidents disposent d'un accès sécurisé et peuvent venir travailler en dehors des horaires de bureau, y compris le week-end, dans le respect du règlement intérieur. Les visites se font du lundi au vendredi sur rendez-vous."),
 ("coworking toutes", "Qui travaille dans l'open space ?", "Des indépendants, des fondateurs de start-up du numérique, des agences, des consultants en ressources humaines, des avocats et des gestionnaires de patrimoine. L'immeuble abrite aussi un incubateur éco-créatif de jeunes entreprises."),
 ("salles toutes", "Les salles sont-elles équipées pour la visioconférence ?", "Les salles de réunion disposent d'un écran de présentation, de l'audioconférence et de la fibre : vous y branchez votre ordinateur pour une visioconférence avec votre propre outil. Pour une visio en solo, les trois cabines d'appel sont plus adaptées."),
 ("salles toutes", "Peut-on louer une salle sans être résident ?", "Oui, sur demande. Indiquez-nous la date, la durée et le nombre de participants par téléphone ou via le formulaire de contact, et nous vous confirmons la disponibilité et le tarif dans la journée."),
 ("tarifs toutes", "Les prix sont-ils hors taxes ?", "Oui, tous les tarifs sont indiqués hors taxes, la TVA de 20 % s'ajoute sur la facture."),
 ("bureaux toutes", "Le parking est-il compris ?", "Le local vélos, scooters et motos est inclus. La place de parking voiture en garage couvert est une option à 130 € HT par mois."),
 ("accueil lieu toutes", "L'immeuble est-il accessible aux personnes à mobilité réduite ?", "Oui. L'immeuble dispose d'un ascenseur desservant l'open space au troisième étage et de circulations adaptées aux personnes à mobilité réduite."),
 ("accueil toutes", "Peut-on visiter avant de s'engager ?", "Oui, et nous le recommandons. Une visite dure environ 30 minutes, du lundi au vendredi sur rendez-vous. Appelez le " + TEL + " ou utilisez le formulaire de contact."),
]
FAQ += [
 ("accueil toutes", "Coworking, bureau pour une équipe ou salle de réunion : que louer aux Chartrons ?", "Un indépendant loue un poste de coworking à 350 € HT par mois. Une équipe de 2 à 10 personnes regroupe ses postes dans l'open space, à 300 € HT le poste supplémentaire. Une entreprise extérieure réserve une salle de réunion à la demi-journée ou à la journée."),
 ("accueil toutes", "Combien de temps faut-il pour s'installer ?", "Quelques jours : après la visite, nous envoyons un devis au nombre de postes, puis votre bureau, votre fauteuil, votre accès Wi-Fi et votre badge sont prêts à votre arrivée."),
 ("bureaux toutes", "Quelle est la taille d'un poste de travail ?", "Chaque poste comprend un bureau neuf de 160 × 80 cm avec cloison de courtoisie et un fauteuil ergonomique synchrone réglable, dans l'open space de 700 m²."),
 ("bureaux toutes", "Combien de postes une équipe peut-elle regrouper ?", "De 2 à 10 postes regroupés dans l'open space, à 300 € HT par mois le poste supplémentaire ; un poste de plus s'ajoute en quelques jours quand vous recrutez."),
 ("coworking toutes", "Puis-je louer un poste de coworking pour un seul mois ?", "Oui, le contrat est mensuel : un indépendant peut louer un poste pour un mois, une saison ou plusieurs années, sans engagement de surface."),
 ("coworking toutes", "Proposez-vous du flex office à la demande ?", "Oui. Le flex office à la demande permet de réserver un poste équipé en open space pour une demi-journée ou une journée, ponctuellement ou quelques jours par mois, sans engagement. Vous disposez des mêmes services que les résidents : fibre, Wi-Fi, imprimante, espace détente. Le tarif dépend du nombre de jours ; contactez-nous avec vos dates."),
 ("coworking toutes", "Le coworking comprend-il les salles de réunion ?", "Oui, les six salles et les trois cabines sont incluses pour les coworkers et se réservent en ligne : une cabine pour passer un appel au calme, une salle pour recevoir un client."),
]
TEMOIGNAGES = [
 ("Julien Pellegrain", "Les Horaires", "Ces bureaux modernes, spacieux et lumineux sont idéaux pour les travailleurs indépendants."),
 ("Sophie Pallas", "Oenopia", "Un peu réticente par principe aux espaces ouverts et à la cohabitation, j'ai pourtant essayé le coworking au Chartrons Business Center. Et j'y suis restée."),
 ("Christian Perron", "CRC, entrepreneur", "Plus qu'un bureau, c'est un vrai cadre de vie digne d'une start-up qui s'offre à vous."),
 ("Mariette Brenier", "Studio Malette Graphique", "J'apprécie notamment la salle de repos qui permet d'échanger autour d'un thé ou d'un café."),
 ("Benoît Droulin", "Azendoo", "Le Chartrons Business Center a su nous offrir des conditions idéales pour accueillir notre start-up."),
 ("Robert Gough", "Mevia, Alumn Force", "Le midi on voit du monde, ça permet de s'aérer la tête et de rencontrer des gens."),
 ("Sophie Brillaud", "Fimco", "C'est toute l'énergie que ça diffuse, l'échange avec des personnes qui ont des métiers complètement différents."),
]
LOGOS = ["Azendoo", "Alumn Force", "Oenopia", "Fimco", "Studio Malette Graphique", "Les Horaires", "Bergamotte", "Solaris Gestion", "Trafficlabs", "Cedrus Partners", "LeMagIT", "Clément Sélection", "Mouton Volé"]
