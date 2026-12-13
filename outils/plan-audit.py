# Génère ../plan-audit.xlsx : plan d'audit complet du jeu (python3 plan-audit.py)
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule

A = []  # (axe, contrôle, risque visé, méthode, outil, critère de réussite, priorité, type, durée h)
def axe(nom, *c):
    for x in c: A.append((nom,) + x)

axe("1. Règles et mécaniques",
 ("Chaque règle affichée correspond au code", "Règles fausses ou périmées après un changement d'équilibrage", "Relire l'écran Règles et l'aide, comparer chaque chiffre aux constantes du code", "regles.js, plan.js", "Aucun écart entre texte et valeur réelle", "P1", "Mixte", 2),
 ("Énergie : clics jour, nuit, week-end, sprint final, seuil 20 %, arrêt maladie", "Énergie qui dépasse les bornes, ralentissement non appliqué", "Cas chiffrés du plan de test + bornes sur parties aléatoires", "plan.js, fuzz.js", "Valeurs attendues au centième ; jamais < 0 ni > maximum", "P1", "Auto", 1),
 ("Café, dormir, week-ends maison / bureau, énergie maximale réduite", "Récupération incohérente, cumul des week-ends au bureau", "Cas chiffrés par héros", "plan.js", "Café +5 % (+8 % Gabriel), maximum 100/80/60 %", "P1", "Auto", 1),
 ("Visites : probabilités par phase (10/30/50/60/85 %) et plafonds par période", "Événements trop fréquents ou absents, Direction projet hors règle", "Tirages forcés + comptage sur 500 parties", "plan.js (T045), balance.js", "Écart < 2 points aux probabilités du tableau ; Direction ≤ 1 par semaine", "P1", "Auto", 2),
 ("Besoins, fausses bonnes idées, arbitrages et réunions gaps", "Qualité ou avancement mal appliqués, pioche vide", "Chaque choix A/B/C sur vrai besoin et sur piège", "plan.js", "Gains/pertes conformes aux fiches ; réunion toutes les 3 semaines", "P1", "Auto", 1),
 ("Tickets (traité / TMA / retour TMA), ateliers, régressions, imprévus, bonnes nouvelles", "Effets des atouts mal appliqués (Hugues, Samuel)", "Cas chiffrés par héros", "plan.js", "Valeurs du tableau des règles, atouts ÷2 appliqués", "P1", "Auto", 1),
 ("b.workchoc : +5 % d'avancement, +0,5 qualité, mission offerte François, pause pendant arrêt", "Mission qui ne s'arrête pas, bonus appliqué hors mission", "Cas T030–T033, T099", "plan.js", "79 clics pour +5 % ; bonus uniquement en mission", "P1", "Auto", 0.5),
 ("Go/no-go : GO réussi/raté, NO-GO −5 % / +2 qualité", "Bonus mal compté, comité déclenché deux fois", "Cas chiffrés + parties complètes", "plan.js, verifgo.js", "+200 / −200 / 0 ; un seul comité par partie", "P1", "Auto", 0.5),
 ("Calendrier : jours ouvrés, week-ends, phases, go-live", "Décalage de jour, phase annoncée deux fois", "Parties complètes avec journal des jours", "coherence.js", "Jours cohérents du début au go-live", "P2", "Auto", 1),
)
axe("2. Équilibrage",
 ("Écart entre héros, toutes stratégies", "Un héros nettement plus fort ou plus faible", "19 stratégies × 4 héros × 20 parties", "balance.js, agg2.py", "Écart de moyenne < 300 points en jeu expert", "P1", "Auto", 2),
 ("Valeur de chaque atout (Négociateur, Flash, Œil de lynx, Antiwrike)", "Atout inutile ou dominant", "Comparer chaque héros avec et sans son atout (variantes du jeu)", "balance.js", "Chaque atout vaut entre +100 et +500 points", "P2", "Auto", 3),
 ("Stratégies dominantes (nuits, week-ends, refus systématique, TMA)", "Une seule façon de bien jouer", "Comparer les stratégies types entre elles", "balance.js, strats.js", "Au moins deux styles différents atteignent l'or", "P1", "Auto", 2),
 ("Intérêt de b.workchoc (0, 1, 2 missions)", "Mission jamais rentable ou toujours rentable", "smart / smart0BW / smart2BW / sain0BW / sainSmart", "balance.js", "1 mission ≈ neutre à positive, 2 missions perdantes", "P2", "Auto", 1),
 ("Rentabilité du GO selon la qualité", "GO toujours ou jamais intéressant", "Taux de réussite et gain moyen par tranche de qualité", "balance.js", "GO rentable dès ~75 % de qualité seulement", "P2", "Auto", 1),
 ("Médailles : répartition selon le niveau de joueur", "Platine trop facile ou inaccessible", "Profils débutant / humain / expert", "agg2.py", "Débutant ≈ bronze, humain ≈ argent-or, expert ≈ or-platine", "P1", "Auto", 0.5),
 ("Variance d'une partie à l'autre", "Score trop dépendant du hasard", "Écart-type par stratégie", "agg2.py", "Écart-type < 600 points en jeu expert", "P3", "Auto", 0.5),
 ("Partie réelle jouée par un humain", "La simulation ne reflète pas le ressenti", "3 parties complètes par 2 joueurs, chronométrées et commentées", "—", "Durée, difficulté et lisibilité jugées correctes", "P1", "Manuel", 4),
)
axe("3. Score et classement",
 ("Score affiché = score envoyé = score enregistré", "Classement différent de l'écran de fin", "Partie complète contre la base locale", "e2e.js", "Trois valeurs identiques", "P1", "Auto", 0.5),
 ("Formule du score (qualité 30→90, coût, délai jours entiers, bonus GO)", "Écart client / serveur après un changement", "Jeu de scores calculés des deux côtés", "plan.js (T067), attaques.sh", "Formule identique dans le jeu et dans le trigger Supabase", "P1", "Auto", 0.5),
 ("Bornes : score 0–10 200, records ≤ 10 200", "Score légitime refusé ou score impossible accepté", "Insertion de scores limites sur la base locale", "attaques.sh, records.js", "10 200 accepté, 10 300 refusé", "P1", "Auto", 0.5),
 ("Médailles et seuils affichés (5 000 / 7 000 / 8 000 / 9 000)", "Médaille différente entre fin de partie, classement et succès", "Scores aux seuils exacts", "plan.js (T068)", "Même médaille partout", "P2", "Auto", 0.5),
 ("Classement par personnage, pseudo, égalités", "Tri faux, doublons, pseudo d'un autre joueur", "Requêtes sur la vue classement", "attaques.sh", "Tri correct, un pseudo par joueur", "P2", "Auto", 0.5),
 ("Version Supabase en ligne = scripts du dépôt", "SQL collé en partie ou ancienne version en production", "Comparer les définitions en ligne (trigger, contraintes, fonctions) aux fichiers sql/", "Éditeur SQL Supabase", "Aucune différence", "P1", "Manuel", 1),
)
axe("4. Sécurité et anti-triche",
 ("Droits du rôle anon (RLS, lecture seule de la vue classement)", "Lecture ou modification directe des tables", "Tentatives select/update/delete en anon", "attaques.sh", "Toutes refusées", "P1", "Auto", 0.5),
 ("Score falsifié (valeurs impossibles, partie trop courte, partie rejouée)", "Triche au classement", "Envois forgés : détail incohérent, partie < 2 min, même partie deux fois", "attaques.sh", "Tous refusés ou recalculés", "P1", "Auto", 0.5),
 ("Limites d'envoi (2 min par joueur, 30 par minute)", "Spam du classement", "Rafales d'envois", "attaques.sh", "Envois en trop refusés", "P2", "Auto", 0.25),
 ("Pseudos : longueur, caractères de contrôle, réservation", "Pseudo injurieux, usurpation, affichage cassé", "Pseudos limites et pseudo déjà pris", "attaques.sh, chevauchements.js", "Refus ou affichage propre", "P2", "Auto", 0.5),
 ("Fonctions security definer (search_path, paramètres)", "Escalade de droits", "Relecture des fonctions SQL", "advisor.sql, Supabase Advisor", "search_path fixé, aucun avertissement", "P1", "Mixte", 1),
 ("Code joueur (transfert entre appareils)", "Récupération du compte d'un autre joueur", "Codes inconnus, codes devinés, essais en rafale", "codejoueur.js", "Codes inconnus refusés, pas d'énumération possible", "P2", "Auto", 0.5),
 ("Clé Supabase publique et injection dans la page", "Clé avec trop de droits, XSS via pseudo ou texte", "Vérifier que seule la clé anon est présente ; pseudos avec balises", "grep, chevauchements.js", "Clé anon uniquement ; texte affiché sans interprétation HTML", "P1", "Mixte", 0.5),
)
axe("5. Sauvegarde et reprise",
 ("Rechargement aux moments clés (nuit, café, fiche ouverte, réunion, arrêt, week-end, go-live)", "Partie perdue ou bloquée après rechargement", "Rechargement scénarisé", "reload.js", "État identique avant et après", "P1", "Auto", 0.5),
 ("Sauvegardes des anciennes versions (missions en jours, anciennes listes de besoins)", "Plantage ou valeurs aberrantes après mise à jour", "Charger des sauvegardes d'anciennes versions", "vrtest.js, reload.js", "Reprise propre, valeurs converties", "P1", "Auto", 0.5),
 ("Stockage indisponible (navigation privée, quota plein)", "Écran blanc", "Bloquer localStorage", "—", "Jeu jouable sans sauvegarde, message clair", "P2", "Manuel", 0.5),
 ("Succès, pièces, boutique et records sur un autre appareil", "Progression perdue", "Synchronisation avec le code joueur", "succesync.js", "Tout est retrouvé", "P2", "Auto", 0.5),
)
axe("6. Interface et textes",
 ("Textes coupés, débordements, chevauchements (320 à 1920 px)", "Texte illisible sur petit téléphone", "Captures de tous les écrans à plusieurs tailles", "shots.js, chevauchements.js", "Aucun texte coupé ni superposé", "P1", "Auto", 1),
 ("Orthographe et cohérence des textes (549 textes)", "Fautes, termes différents pour la même chose", "Relecture de textes-du-jeu.xlsx", "textes-du-jeu.xlsx", "Zéro faute, vocabulaire unique", "P2", "Manuel", 3),
 ("Tutoriel et bulles d'aide", "Étape qui pointe le mauvais élément, info périmée", "Dérouler le tutoriel en entier sur téléphone et ordinateur", "onboarding.js, verifbulles.js", "Chaque bulle cible le bon élément, textes à jour", "P1", "Mixte", 1),
 ("Messages en jeu (effets affichés = effets appliqués)", "Message « +2 » alors que +1,5 appliqué", "Comparer chaque message aux variations réelles", "verifinfos.js", "Aucun écart", "P1", "Auto", 0.5),
 ("Rapport de fin (détail délai, qualité, coût)", "Totaux qui ne se recoupent pas", "Parties aléatoires", "coherence.js", "Sommes exactes", "P1", "Auto", 0.5),
 ("Écrans hors partie (accueil, classement, boutique, succès, règles, pause)", "Bouton inactif, écran vide hors ligne", "Parcours complet, en ligne et hors ligne", "plan-ui.js", "Tout fonctionne, message clair hors ligne", "P2", "Mixte", 1),
)
axe("7. Accessibilité",
 ("Jeu au clavier seul", "Action impossible sans souris", "Partie complète au clavier", "a11y.js", "Toutes les actions accessibles", "P2", "Mixte", 1),
 ("Contrastes et taille des textes", "Texte illisible", "Mesure des contrastes", "a11y.js", "Contraste ≥ 4,5:1 sur les textes utiles", "P2", "Auto", 0.5),
 ("Lecteur d'écran (VoiceOver, NVDA)", "Fenêtres non annoncées", "Parcours accueil, fiche, rapport", "—", "Fenêtres et boutons annoncés", "P3", "Manuel", 1),
 ("Réduction des animations, son coupé par défaut respecté", "Gêne pour les joueurs sensibles", "Option système activée", "—", "Animations réduites, préférence son mémorisée", "P3", "Manuel", 0.5),
)
axe("8. Performance et robustesse",
 ("Fluidité sur téléphone d'entrée de gamme", "Saccades", "Mesure des images par seconde, CPU ralenti ×4", "perf.js", "≥ 30 images/s", "P2", "Mixte", 1),
 ("Mémoire sur une longue partie", "Fuite, ralentissement en fin de partie", "Partie complète avec relevés mémoire", "mem.js", "Pas de hausse continue", "P2", "Auto", 0.5),
 ("Parties aléatoires sans blocage ni erreur console", "Jeu figé dans un état rare", "1 000 parties aux choix aléatoires", "fuzz.js", "0 blocage, 0 erreur", "P1", "Auto", 2),
 ("Réseau lent ou coupé pendant l'envoi du score", "Score perdu ou envoyé deux fois", "Couper le réseau en fin de partie puis le rétablir", "—", "Nouvel essai propre, pas de doublon", "P2", "Manuel", 0.5),
 ("Poids et temps de chargement de la page", "Chargement long sur mobile", "Mesure du poids et du premier affichage", "perf.js", "Premier affichage < 3 s en 4G", "P3", "Auto", 0.5),
)
axe("9. Appareils et navigateurs",
 ("Chrome, Safari iOS, Firefox, Edge", "Différences de rendu ou de son", "Une partie courte sur chacun", "—", "Aucune différence bloquante", "P1", "Manuel", 2),
 ("Téléphone en portrait et paysage, tablette, grand écran", "Mise en page cassée", "Jouer quelques jours dans chaque format", "shots.js", "Boutons accessibles, rien ne déborde", "P2", "Mixte", 1),
 ("Zoom navigateur 50–200 %", "Éléments hors écran", "Parcours à plusieurs zooms", "—", "Jeu utilisable", "P3", "Manuel", 0.5),
)
axe("10. Code et maintenance",
 ("Code mort et constantes inutilisées", "Confusion lors des prochains changements", "Recherche des constantes et fonctions sans appel", "grep", "Aucune constante orpheline", "P3", "Mixte", 1),
 ("Valeurs d'équilibrage centralisées et commentées", "Même valeur codée à plusieurs endroits", "Inventaire des valeurs (énergie, qualité, probabilités)", "grep", "Une seule source par valeur", "P2", "Manuel", 1),
 ("Erreurs et avertissements dans la console", "Bug silencieux", "Relever la console pendant les tests automatiques", "harness.js", "Aucune erreur", "P1", "Auto", 0.25),
 ("Outils d'audit à jour (README, plan de test, stratégies)", "Tests qui vérifient d'anciennes règles", "Relancer toute la suite après chaque changement", "README.md", "Suite entièrement verte", "P2", "Auto", 1),
)
axe("11. Mise en ligne et données",
 ("Déploiement GitHub Pages et cache navigateur", "Joueurs bloqués sur l'ancienne version", "Vérifier la version servie après une mise en ligne", "—", "Nouvelle version servie en moins de 5 min", "P2", "Manuel", 0.5),
 ("Ordre jeu / SQL lors d'un changement de score", "Scores refusés pendant la transition", "Procédure : SQL compatible avant, jeu après", "—", "Aucun score légitime refusé", "P1", "Manuel", 0.25),
 ("Données personnelles (pseudo, identifiant joueur, stockage local)", "Collecte non nécessaire, absence d'information", "Inventaire de ce qui est stocké et envoyé", "—", "Données minimales, mention claire dans les règles", "P2", "Manuel", 1),
 ("Sauvegarde de la base Supabase", "Perte du classement", "Vérifier l'export ou la sauvegarde automatique", "Supabase", "Restauration possible", "P3", "Manuel", 0.5),
)

wb = openpyxl.Workbook()
F = "Arial"
th = Side(style="thin", color="BFBFBF"); bd = Border(left=th, right=th, top=th, bottom=th)
hdr = PatternFill("solid", fgColor="1F3864"); hf = Font(name=F, bold=True, color="FFFFFF")
inp = PatternFill("solid", fgColor="FFF7D6")

# --- Synthèse ---
sy = wb.active; sy.title = "Synthèse"
sy["A1"] = "Plan d'audit complet · BPE Simulator"; sy["A1"].font = Font(name=F, bold=True, size=14)
sy["A2"] = "Objectif : vérifier que le jeu est juste, équilibré, sûr et agréable sur tous les appareils, et que le classement en ligne est fiable."
sy["A3"] = "Mode d'emploi : remplir les colonnes jaunes de l'onglet « Contrôles » (Statut, Constat, Action). Les compteurs ci-dessous se mettent à jour seuls."
for c in ("A2", "A3"): sy[c].font = Font(name=F, italic=True); sy[c].alignment = Alignment(wrap_text=True)
sy.merge_cells("A2:H2"); sy.merge_cells("A3:H3"); sy.row_dimensions[2].height = 30; sy.row_dimensions[3].height = 30
H = ["Axe", "Contrôles", "P1", "Automatisés", "Durée (h)", "Faits", "Anomalies", "Avancement"]
for j, h in enumerate(H, 1):
    c = sy.cell(5, j, h); c.font = hf; c.fill = hdr; c.border = bd; c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
axes = list(dict.fromkeys(a[0] for a in A))
R = "Contrôles!$B$2:$B$%d" % (len(A) + 1)
col = lambda L: "Contrôles!$%s$2:$%s$%d" % (L, L, len(A) + 1)
for i, ax in enumerate(axes):
    r = 6 + i
    sy.cell(r, 1, ax)
    sy.cell(r, 2, f'=COUNTIF({R},A{r})')
    sy.cell(r, 3, f'=COUNTIFS({R},A{r},{col("H")},"P1")')
    sy.cell(r, 4, f'=COUNTIFS({R},A{r},{col("I")},"Auto")')
    sy.cell(r, 5, f'=SUMIF({R},A{r},{col("J")})')
    sy.cell(r, 6, f'=COUNTIFS({R},A{r},{col("K")},"Fait")+COUNTIFS({R},A{r},{col("K")},"Anomalie")')
    sy.cell(r, 7, f'=COUNTIFS({R},A{r},{col("K")},"Anomalie")')
    sy.cell(r, 8, f'=IF(B{r}=0,0,F{r}/B{r})')
t = 6 + len(axes)
sy.cell(t, 1, "Total")
for j, L in enumerate("BCDEFG", 2): sy.cell(t, j, f"=SUM({L}6:{L}{t-1})")
sy.cell(t, 8, f"=IF(B{t}=0,0,F{t}/B{t})")
for r in range(6, t + 1):
    for j in range(1, 9):
        c = sy.cell(r, j); c.border = bd; c.font = Font(name=F, bold=(r == t))
        if j > 1: c.alignment = Alignment(horizontal="center")
    sy.cell(r, 5).number_format = "0.0"; sy.cell(r, 8).number_format = "0%"
for L, w in zip("ABCDEFGH", [34, 11, 8, 13, 11, 9, 12, 13]): sy.column_dimensions[L].width = w

r = t + 2
sy.cell(r, 1, "Déroulé proposé").font = Font(name=F, bold=True, size=12)
etapes = [
 ("1. Préparation (0,5 j)", "Remettre les outils à jour (instrument.py, base locale avec tous les scripts SQL), relire les règles actuelles."),
 ("2. Contrôles automatiques (1 j)", "Lancer plan.js, plan-ui.js, attaques.sh, e2e.js, reload.js, coherence.js, fuzz.js, puis les simulations d'équilibrage (≈ 2 h de calcul)."),
 ("3. Contrôles manuels (1 j)", "Parties réelles, navigateurs et appareils, lecteur d'écran, relecture des textes, comparaison Supabase en ligne / dépôt."),
 ("4. Analyse (0,5 j)", "Classer les anomalies (bloquant, gênant, mineur), chiffrer l'impact des déséquilibres."),
 ("5. Restitution", "Rapport d'audit : constats, priorités, corrections proposées ; corrections validées une par une avant mise en ligne."),
]
for i, (a, b) in enumerate(etapes):
    sy.cell(r + 1 + i, 1, a).font = Font(name=F, bold=True)
    c = sy.cell(r + 1 + i, 2, b); c.font = Font(name=F); c.alignment = Alignment(wrap_text=True, vertical="top")
    sy.merge_cells(start_row=r + 1 + i, start_column=2, end_row=r + 1 + i, end_column=8); sy.row_dimensions[r + 1 + i].height = 30
r = r + 2 + len(etapes)
sy.cell(r, 1, "Gravité des anomalies").font = Font(name=F, bold=True, size=12)
for i, (a, b) in enumerate([("Bloquant", "Partie impossible, score faux au classement, faille de sécurité"), ("Gênant", "Règle fausse, déséquilibre net, affichage cassé sur un appareil courant"), ("Mineur", "Faute, détail visuel, amélioration de confort")]):
    sy.cell(r + 1 + i, 1, a).font = Font(name=F, bold=True)
    sy.cell(r + 1 + i, 2, b).font = Font(name=F); sy.merge_cells(start_row=r + 1 + i, start_column=2, end_row=r + 1 + i, end_column=8)

# --- Contrôles ---
ws = wb.create_sheet("Contrôles")
H = ["ID", "Axe", "Contrôle", "Risque visé", "Méthode", "Outil", "Critère de réussite", "Priorité", "Type", "Durée (h)", "Statut", "Constat", "Gravité", "Action / correction"]
ws.append(H)
for i, (ax, ctl, ris, met, out, cri, pri, typ, dur) in enumerate(A, 1):
    ws.append([f"A{i:02d}", ax, ctl, ris, met, out, cri, pri, typ, dur, "À faire", "", "", ""])
# exemple de remplissage sur la première ligne
ws["K2"] = "Fait"; ws["L2"] = "Exemple : 0 écart relevé entre l'écran Règles et le code (relu le 13/12)"; ws["M2"] = ""
for c in ws[1]: c.font = hf; c.fill = hdr; c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center"); c.border = bd
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical="top"); c.font = Font(name=F); c.border = bd
    for k in (10, 11, 12, 13): row[k].fill = inp
for L, w in zip("ABCDEFGHIJKLMN", [6, 22, 38, 32, 38, 20, 32, 8, 9, 9, 11, 34, 10, 30]): ws.column_dimensions[L].width = w
ws.freeze_panes = "D2"; ws.auto_filter.ref = f"A1:N{len(A)+1}"
n = len(A) + 1
dv = DataValidation(type="list", formula1='"À faire,En cours,Fait,Anomalie,Non applicable"', allow_blank=True); ws.add_data_validation(dv); dv.add(f"K2:K{n}")
dv2 = DataValidation(type="list", formula1='"Bloquant,Gênant,Mineur"', allow_blank=True); ws.add_data_validation(dv2); dv2.add(f"M2:M{n}")
ws.conditional_formatting.add(f"K2:K{n}", CellIsRule(operator="equal", formula=['"Anomalie"'], fill=PatternFill("solid", fgColor="F8CBAD")))
ws.conditional_formatting.add(f"K2:K{n}", CellIsRule(operator="equal", formula=['"Fait"'], fill=PatternFill("solid", fgColor="C6EFCE")))
ws.conditional_formatting.add(f"H2:H{n}", CellIsRule(operator="equal", formula=['"P1"'], font=Font(name=F, bold=True, color="C00000")))

# --- Outils ---
wo = wb.create_sheet("Outils")
wo.append(["Outil (dossier outils/)", "Rôle", "Commande"])
for x in [
 ("plan.js / plan-ui.js", "Règles du jeu chiffre par chiffre, puis interface", "python3 instrument.py travail/plan/game2.html && node plan.js"),
 ("balance.js + agg2.py", "Simulations d'équilibrage par stratégie et héros", "node balance.js smart,smart0BW francois,gabriel,hugues,samuel 20"),
 ("fuzz.js", "Parties aléatoires : bornes, blocages, erreurs", "node fuzz.js 100 0"),
 ("coherence.js", "Recoupement des chiffres du rapport de fin", "node coherence.js 20 0"),
 ("reload.js / vrtest.js", "Sauvegarde et reprise, anciennes versions", "node reload.js"),
 ("e2e.js / records.js / codejoueur.js / succesync.js", "Classement, records, code joueur sur base locale", "./sql/base-locale.sh && node e2e.js"),
 ("attaques.sh", "Tentatives de triche et d'accès non autorisé (base locale)", "./attaques.sh"),
 ("shots.js / chevauchements.js", "Captures de tous les écrans, textes coupés ou superposés", "node shots.js 320,390,1280"),
 ("a11y.js / perf.js / mem.js", "Accessibilité, fluidité, mémoire", "node perf.js"),
 ("regles.js / verifinfos.js / verifbulles.js / onboarding.js", "Textes des règles, messages, bulles et tutoriel", "node regles.js"),
]: wo.append(list(x))
for c in wo[1]: c.font = hf; c.fill = hdr; c.border = bd
for row in wo.iter_rows(min_row=2):
    for c in row: c.font = Font(name=F); c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = bd
for L, w in zip("ABC", [42, 50, 62]): wo.column_dimensions[L].width = w

wb.save(__import__("os").path.join(__import__("os").path.dirname(__file__), "..", "plan-audit.xlsx"))
print(len(A), "contrôles,", len(axes), "axes")
