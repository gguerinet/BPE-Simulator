import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
from collections import Counter

# (domaine, priorité, titre, préparation, étapes, résultat attendu)
C = []
def d(dom, *cas):
    for c in cas: C.append((dom,) + c)

d("Accueil et premier lancement",
 ("P1","Premier lancement","Navigateur sans données du jeu (fenêtre privée)","Ouvrir le jeu","L'accueil s'affiche sans erreur ; le pseudo est demandé avant de jouer"),
 ("P1","Saisie du pseudo","Premier lancement","Saisir un pseudo puis Valider","Le pseudo est accepté et affiché sur l'accueil"),
 ("P2","Pseudo vide ou trop long","Premier lancement","Laisser le pseudo vide, puis essayer de taper plus de 20 caractères","Valider reste grisé tant que le pseudo est vide ; la saisie s'arrête à 20 caractères"),
 ("P2","Pseudo déjà pris","Un autre joueur a déjà envoyé un score avec ce pseudo","Saisir ce pseudo sur un autre appareil","Message « pseudo déjà pris », un autre pseudo est demandé"),
 ("P2","Pseudo très long","Pseudo « WWWWWWWWWWWWWWWWWWWW »","Regarder l'accueil, le classement, le bandeau en partie, le rapport","Le pseudo est coupé proprement (…) et ne déborde d'aucun encart"),
 ("P1","Choix du héros","Accueil","Choisir successivement François, Gabriel, Hugues, Samuel","Rôle, atout et texte de l'atout corrects pour chacun ; le héros choisi est mis en valeur"),
 ("P2","Changer de pseudo","Pseudo déjà saisi","Modifier le pseudo depuis l'accueil","Le nouveau pseudo est utilisé pour la partie suivante"),
)
d("Tutoriel",
 ("P1","Proposition du tutoriel","Premier lancement d'une partie","Lancer une partie","« Un petit tutoriel ? » s'affiche avec Suivre / Passer / Ne plus me le proposer"),
 ("P1","Dérouler le tutoriel","Tutoriel lancé","Faire Suivant jusqu'au bout, puis Précédent sur quelques étapes","10 étapes, chaque bulle pointe le bon élément, Commencer lance la partie"),
 ("P2","Passer le tutoriel","Tutoriel lancé","Cliquer sur Passer à l'étape 3","La partie démarre normalement"),
 ("P2","Ne plus me le proposer","Proposition affichée","Choisir « Ne plus me le proposer », puis relancer une partie","La proposition ne revient plus"),
 ("P2","Tutoriel depuis la pause","Partie en cours","Pause > Tutoriel","Le tutoriel s'ouvre puis la partie reprend dans le même état"),
 ("P2","Version téléphone / ordinateur","Un téléphone et un ordinateur","Lire l'étape b.workchoc sur les deux","« Touche W » seulement sur ordinateur"),
)
d("Partie : avancer et énergie",
 ("P1","Clic sur le bureau","Partie lancée","Cliquer / taper plusieurs fois, puis garder Espace enfoncée","L'avancement monte, l'énergie baisse (~0,33 % par clic le jour)"),
 ("P1","Passage à la nuit","Partie lancée","Cliquer jusqu'à la fin de la journée","La nuit tombe ; bulle « Première fois » ; un clic coûte deux fois plus d'énergie"),
 ("P1","Dormir","La nuit","Bouton Dormir (ou D)","On passe au lendemain matin, +8 % d'énergie au plus"),
 ("P2","Dormir le jour","Le jour","Regarder le bouton Dormir","Bouton grisé « Possible la nuit »"),
 ("P1","Café","Énergie < 95 %","Bouton Café (ou C)","+5 % d'énergie (+8 % avec Gabriel) ; bouton indisponible ensuite « Prêt dans 2 j »"),
 ("P2","Café pendant 2 jours","Café bu","Avancer d'un jour puis de deux","Café indisponible le jour suivant, à nouveau disponible au bout de 2 jours"),
 ("P2","Fatigue sous 20 %","Énergie entre 10 et 20 %","Cliquer","Clics ralentis, « + » en rouge, avancement réduit de 40 %"),
 ("P2","Somnolence sous 10 %","Énergie < 10 %","Cliquer","Message « Je devrais dormir cette nuit… » ; un clic sur quatre environ donne « zzz… » sans avancer"),
 ("P1","Arrêt maladie","Énergie qui tombe à 0 %","Continuer à cliquer jusqu'à 0 %","Fenêtre « Arrêt maladie ! » : 4 jours perdus, retour avec 40 % d'énergie"),
 ("P2","Énergie maximale","Après un week-end au bureau","Regarder la barre d'énergie lundi","Maximum à 80 % (puis 60 %… si on recommence), affiché dans l'infobulle"),
 ("P2","Sprint final","Avancement ≥ 85 %, la nuit","Cliquer","« + » cyan, avancement ×1,5 par clic, énergie qui fond 4 fois plus vite qu'en journée"),
 ("P2","Phases du projet","Partie en cours","Passer 10 %, 30 %, 60 %, 85 % et 95 %","Annonce de chaque nouvelle phase, avec titre et sous-titre"),
)
d("Week-ends",
 ("P1","Fenêtre du week-end","Arriver un samedi","Lire la fenêtre","« C'est le week-end ! » avec Rentrer / Rester"),
 ("P1","Rentrer à la maison","Fenêtre du week-end","Choisir Rentrer","2 jours passent, +40 % d'énergie (sans dépasser le maximum), retour lundi"),
 ("P1","Rester au bureau","Fenêtre du week-end","Choisir Rester et cliquer","Avancement possible, énergie ×2 par clic ; lundi, énergie maximale −20 %"),
 ("P2","Cumul des week-ends au bureau","Deux week-ends de suite au bureau","Regarder le maximum d'énergie","100 → 80 → 60 % ; revient à 100 % après un week-end à la maison"),
)
d("b.workchoc",
 ("P1","Appeler un consultant","Partie en cours","Bouton b.workchoc (ou W)","Le consultant arrive, chaque clic compte double, coût +5 000 € dans le bandeau ; il repart quand il a apporté 5 % d'avancement en plus (badge « Boost : x % »)"),
 ("P1","François : première mission offerte","Héros François","Appeler b.workchoc deux fois (après la fin de la première)","1re mission « Offerte » ; 2e à 5 000 € ; chacune apporte 5 %"),
 ("P2","Une mission à la fois","Consultant en mission","Regarder le bouton","« En mission », % restant à apporter, impossible d'en appeler un autre"),
 ("P2","Mission en pause pendant un arrêt ou un week-end à la maison","Consultant en mission","Tomber en arrêt maladie ou rentrer le week-end","Le % restant ne bouge pas ; la mission reprend au retour"),
)
d("Visiteurs",
 ("P1","Besoin : accepter","Avancement entre 5 et 60 %","Visiteur « BESOIN », choisir A","Vrai besoin : qualité +1 à +3, avancement −1 à −3 % ; fausse bonne idée : qualité en baisse"),
 ("P1","Besoin : refuser","Visiteur besoin","Choisir B","Vrai besoin : qualité −2 ; fausse bonne idée : « Bien vu »"),
 ("P1","Besoin : arbitrer","Visiteur besoin","Choisir C","Énergie −10 % (−5 % Samuel) ; tranché à la réunion gaps suivante"),
 ("P1","Réunion gaps","Au moins un besoin en arbitrage, toutes les 3 semaines","Attendre la réunion","Fenêtre « DIVALIFE · ARBITRAGES » : ACCEPTÉ/REFUSÉ et impact juste"),
 ("P1","Ticket : traiter","Visiteur « TICKET »","Choisir A","Énergie −10 %, qualité +1,5"),
 ("P1","Ticket : TMA","Visiteur ticket","Choisir B","Qualité −1 (−0,5 Hugues) ; le ticket peut revenir « rouvert »"),
 ("P2","Ticket rouvert","Au moins un ticket envoyé à la TMA","Jouer jusqu'à son retour","« TICKET ROUVERT », visiteur furieux, rappel du ticket d'origine"),
 ("P1","Atelier : suivre","Avancement entre 30 et 85 %","Visiteur « ATELIER PMO », choisir A","Énergie −12 %, avancement −1 % (−0,5 % Samuel)"),
 ("P1","Atelier : sécher","Visiteur atelier","Choisir B","Qualité −2"),
 ("P1","Direction projet : accepter","Avancement ≥ 50 %, en semaine","Visiteur « DIRECTION PROJET », choisir A","Le week-end suivant est pour une autre société : pas de repos ni d'avancement, maximum −20 % lundi"),
 ("P1","Direction projet : refuser","Visiteur direction","Choisir B","Qualité −2"),
 ("P2","Direction : une fois par semaine","Direction déjà vue cette semaine","Jouer le reste de la semaine","Pas de deuxième Direction dans la même semaine (lundi→vendredi)"),
 ("P1","Go/no-go : GO","Passer 95 %","Choisir A","Pourcentage de réussite affiché ; verdict au go-live : +200 ou −200 points"),
 ("P1","Go/no-go : NO-GO","Passer 95 %","Choisir B","Avancement −5 %, qualité +2, 0 point"),
 ("P2","Pas de visite la nuit ni le week-end","Nuit / week-end","Observer","Aucun visiteur ; ils reviennent le matin suivant"),
 ("P2","Touches A, B, C","Fiche visiteur ouverte, ordinateur","Répondre au clavier","La bonne réponse est prise ; Entrée ou Échap ferme les messages"),
 ("P2","Comment choisir ?","Fiche visiteur","Ouvrir le bouton « i »","Explication lisible ; le jeu est figé pendant la lecture ; « Compris » ramène à la fiche"),
)
d("Événements",
 ("P2","Régression","Avancement ≥ 30 %","Attendre une régression","Bannière « RÉGRESSION », qualité −1 à −3 (moitié pour Hugues)"),
 ("P2","Imprévu","Avancement ≥ 30 %","Attendre un imprévu","Bannière « IMPRÉVU », l'avancement recule (moitié pour Samuel)"),
 ("P2","Bonne nouvelle","Avancement ≥ 30 %","Attendre une bonne nouvelle","Bannière « BONNE NOUVELLE », bouton « Super ! », coup de pouce appliqué"),
 ("P3","Plafond par période","Partie longue","Compter les événements","Au plus 2 régressions, 2 imprévus et 2 bonnes nouvelles par période de 12 jours de travail"),
)
d("Pause, règles et paramètres",
 ("P1","Menu pause","Partie en cours","Bouton pause, P ou Échap","Le temps s'arrête ; Reprendre / Règles détaillées / Tutoriel / Retour au menu / Abandonner"),
 ("P1","Règles détaillées","Menu pause","Ouvrir chaque volet","Aucune valeur manquante, chiffres conformes au jeu (café +5 / +8 Gabriel, NO-GO −5 % +2…)"),
 ("P1","Retour au menu puis reprise","Partie en cours","Pause > Retour au menu, puis reprendre la partie","La partie reprend exactement où elle était"),
 ("P2","Abandonner","Menu pause","Abandonner la partie > Confirmer","La partie est supprimée, aucun score envoyé"),
 ("P2","Son","Accueil ou partie","Régler musique et effets, touche M","Volumes appliqués et retenus après rechargement"),
 ("P3","Zoom du bureau","Téléphone","Pincer pour zoomer, recharger","Zoom limité au bureau et retenu"),
)
d("Sauvegarde et reprise",
 ("P1","Recharger en pleine partie","Partie en cours","Recharger la page","La partie se reprend : avancement, énergie, qualité, jour identiques"),
 ("P1","Recharger avec une fiche ouverte","Fiche visiteur affichée","Recharger","La fiche revient (pas de visiteur perdu ni gagné)"),
 ("P2","Recharger la nuit / pendant un café / un arrêt","Situations correspondantes","Recharger","L'état est repris sans perte ni bonus"),
 ("P2","Fermer pendant les confettis du go-live","Go-live en cours","Fermer l'onglet puis rouvrir","Le résultat est conservé, le GO ne peut pas être retenté"),
 ("P3","Ancienne sauvegarde","Sauvegarde d'une version précédente","Ouvrir la nouvelle version","Reprise sans erreur"),
)
d("Fin de partie et score",
 ("P1","Go-live","Atteindre 100 %","Observer","Confettis, verdict du GO s'il y a lieu, puis rapport Comex"),
 ("P1","Calcul du score","Rapport Comex","Vérifier les 3 notes","Délai : parfait jusqu'à J+90, nul à J+170 (jours entiers) ; qualité : nulle à 30 %, parfaite à 90 % ; coût : 100/95/85/65/25/0"),
 ("P1","Médaille","Rapport Comex","Comparer score et médaille","Bronze 5 000, argent 7 000, or 8 000, platine 9 000"),
 ("P1","Score enregistré = score affiché","Partie de plus de 2 minutes","Ouvrir le classement en ligne","Même score que le rapport, avec la tête du héros à côté du pseudo"),
 ("P2","Partie trop courte","Finir en moins de 2 minutes (outil de test)","Regarder le classement","Score refusé avec message clair"),
 ("P2","Détail de la qualité","Rapport Comex","Lire le détail","Départ 50 % + tickets, ateliers, besoins, régressions, bonnes nouvelles, direction, go/no-go = qualité finale"),
 ("P2","Records personnels","Plusieurs parties finies","Ouvrir les records sur l'accueil","Les 10 meilleurs scores, du plus haut au plus bas ; retrouvés sur un autre appareil avec le code joueur"),
 ("P2","Rejouer","Rapport Comex","Relancer une partie","Nouvelle partie propre, rien de l'ancienne"),
)
d("Succès, pièces et boutique",
 ("P1","Succès débloqué","Finir une partie","Regarder les succès","« Premier go-live » débloqué ; les autres selon la partie"),
 ("P2","Pièces","Fin de partie","Regarder le solde","Pièces de la médaille et des succès ajoutées, à réclamer"),
 ("P1","Acheter et poser un objet","Assez de pièces","Boutique > acheter > poser","Solde débité, objet posé"),
 ("P1","Aperçu du bureau","Objets posés","Bouton Aperçu à côté de Fermer","Le bureau avec tous les objets posés ; Échap ferme l'aperçu puis la boutique"),
 ("P2","Gros solde, petit écran","Solde 999 999, écran 320 px","Ouvrir la boutique","Barre du bas sur deux lignes au besoin, rien ne déborde"),
 ("P2","Objet posé en partie","Objet posé","Lancer une partie","L'objet est visible dans le bureau"),
)
d("Code joueur et multi-appareil",
 ("P1","Récupérer sa progression","Code joueur d'un appareil A","Sur un appareil B, saisir le code","Pseudo, succès, pièces et objets retrouvés"),
 ("P2","Code invalide","Appareil B","Saisir un code faux","Message clair, rien n'est écrasé"),
)
d("Classement en ligne",
 ("P1","Affichage du classement","Accueil","Ouvrir le classement","Top 10, meilleur score par pseudo et par héros, tête du héros à côté du pseudo"),
 ("P2","Sans réseau","Couper le réseau","Ouvrir le classement, finir une partie","Le jeu reste jouable ; un message indique que le classement ou l’envoi du score est indisponible"),
 ("P3","Envois rapprochés","Deux parties finies à moins de 2 minutes d'écart","Regarder le classement","Le 2e envoi est refusé proprement"),
)
d("Héros",
 ("P2","François","Héros François","b.workchoc","1re mission offerte, chaque mission apporte 5 %"),
 ("P2","Gabriel","Héros Gabriel","Café","+8 % au lieu de +5 %"),
 ("P2","Hugues","Héros Hugues","Ticket en TMA, régression","Pertes de qualité divisées par deux"),
 ("P2","Samuel","Héros Samuel","Besoin accepté, imprévu, arbitrage, atelier","Avancement perdu ÷2 (atelier 0,5 %) ; arbitrage −5 % d'énergie"),
)
d("Affichage et appareils",
 ("P1","Petit téléphone (320 px)","Téléphone ou mode responsive","Accueil, partie, fiches, pause, rapport, boutique","Aucun texte coupé, aucun chevauchement, pas de défilement horizontal"),
 ("P2","Très petit écran (280 px)","Mode responsive","Mêmes écrans","Éléments secondaires masqués, rien ne déborde"),
 ("P2","Paysage téléphone","Téléphone en paysage","Jouer quelques jours","Jeu utilisable, boutons accessibles"),
 ("P2","Tablette et grand écran","Tablette, écran 1920 px","Mêmes écrans","Mise en page centrée et lisible"),
 ("P2","Navigateurs","Chrome, Safari iOS, Firefox, Edge","Une partie courte sur chacun","Aucune différence de comportement"),
)
d("Accessibilité",
 ("P2","Clavier seul","Ordinateur","Jouer sans souris (Espace, C, D, W, A/B/C, P, M, Entrée, Échap)","Tout est faisable au clavier, focus visible"),
 ("P3","Lecteur d'écran","VoiceOver ou NVDA","Parcourir accueil, fiche visiteur, rapport","Fenêtres annoncées, boutons nommés"),
 ("P3","Réduction des animations","Option « réduire les animations » du système","Jouer","Animations réduites, jeu jouable"),
)
d("Performance",
 ("P2","Fluidité","Téléphone d'entrée de gamme","Jouer 5 minutes","Pas de saccade visible"),
 ("P3","Longue partie","Partie complète","Surveiller la mémoire (outils du navigateur)","Pas de hausse continue"),
)
d("b.workchoc",
 ("P1","Qualité en plus pendant une mission","Consultant en mission","Traiter un ticket soi-même, accepter un vrai besoin, refuser une fausse bonne idée ; puis envoyer un ticket à la TMA","+0,5 de qualité en plus sur les trois premiers (« dont +0,5 grâce au consultant »), rien en plus pour la TMA ni sans consultant ; ligne « Consultant b.workchoc » dans le rapport"),
)

wb = openpyxl.Workbook()
ws = wb.active; ws.title = "Cas de test"
H = ["ID","Domaine","Priorité","Cas","Préparation","Étapes","Résultat attendu","Appareil / navigateur","Statut","Commentaire"]
ws.append(H)
cnt = Counter()
pref = {}
for dom,pri,tit,prep,et,res in C:
    p = pref.setdefault(dom, "".join(w[0] for w in dom.replace(",","").split()[:2]).upper())
    cnt[dom]+=1
    ws.append([f"T{len(ws['A']):03d}",dom,pri,tit,prep,et,res,"","À faire",""])
for c,w in zip("ABCDEFGHIJ",[7,24,8,28,30,36,46,18,11,30]): ws.column_dimensions[c].width=w
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment=Alignment(wrap_text=True,vertical="top")
    for i in (7,8,9): row[i].fill=PatternFill("solid",fgColor="FFF7D6")
for c in ws[1]: c.font=Font(bold=True)
ws.freeze_panes="E2"
n=ws.max_row
t=Table(displayName="Cas",ref=f"A1:J{n}"); t.tableStyleInfo=TableStyleInfo(name="TableStyleLight9",showRowStripes=True); ws.add_table(t)
dv=DataValidation(type="list",formula1='"À faire,OK,KO,Bloqué,Non applicable"',allow_blank=True); ws.add_data_validation(dv); dv.add(f"I2:I{n}")
for v,col in [("OK","C6EFCE"),("KO","FFC7CE"),("Bloqué","FFEB9C")]:
    ws.conditional_formatting.add(f"I2:I{n}",CellIsRule(operator="equal",formula=[f'"{v}"'],fill=PatternFill("solid",fgColor=col)))

cf = wb.create_sheet("Configurations")
cf.append(["Configuration","Largeur","Exemple","Priorité"])
for r in [("Petit téléphone","320 px","iPhone SE","P1"),("Téléphone courant","375–390 px","iPhone 13/15, Pixel","P1"),("Très petit écran","280 px","Galaxy Fold plié","P3"),("Téléphone paysage","667–844 px","iPhone tourné","P2"),("Tablette","768–1024 px","iPad","P2"),("Ordinateur portable","1280–1440 px","Chrome, Firefox, Edge","P1"),("Grand écran","1920 px","","P3"),("Safari iOS","—","iPhone","P1"),("Sans réseau","—","mode avion","P2")]: cf.append(list(r))
for c,w in zip("ABCD",[24,14,24,10]): cf.column_dimensions[c].width=w
for c in cf[1]: c.font=Font(bold=True)

au = wb.create_sheet("Tests automatiques")
au.append(["Outil (dossier outils/)","Ce qu'il vérifie","Commande","Quand le lancer"])
for r in [
 ("installer.sh + instrument.py","Prépare la copie de test du jeu","./installer.sh puis python3 instrument.py","Une fois, puis après chaque modification"),
 ("fuzz.js","Parties aux choix au hasard : blocages, bornes d'énergie, qualité, avancement","node fuzz.js 10 0","Chaque modification des règles"),
 ("coherence.js","Le rapport de fin se recoupe (avancement, qualité, journal, arrêts)","node coherence.js 8 0","Chaque modification des règles"),
 ("reload.js","Rechargement à 8 moments clés","node reload.js","Chaque modification de la sauvegarde"),
 ("vrtest.js","Reprise des anciennes sauvegardes","node vrtest.js","Avant chaque mise en ligne"),
 ("balance.js + agg.py","Équilibrage : scores moyens par stratégie et héros","node balance.js smart,humain2,debutant francois,gabriel,hugues,samuel 4","Chaque modification d'équilibrage"),
 ("chevauchements.js","Chevauchements et débordements sur 9 tailles d'écran","node chevauchements.js","Chaque modification d'affichage ou de texte"),
 ("regles.js","Règles détaillées sans valeur manquante","node regles.js","Chaque modification de règles"),
 ("verifinfos.js / verifbulles.js / onboarding.js","Boutons « i », bulles « Première fois », tutoriel","node verifinfos.js","Chaque modification d'une fenêtre"),
 ("verifgo.js","Texte du go/no-go","node verifgo.js","Modification du go/no-go"),
 ("a11y.js","Accessibilité (axe) sur 6 écrans","node a11y.js","Avant chaque mise en ligne"),
 ("perf.js / mem.js","Fluidité et mémoire","node perf.js","Avant chaque mise en ligne"),
 ("sql/base-locale.sh + e2e.js","Score envoyé = score enregistré, sur une copie locale de la base","./sql/base-locale.sh puis node e2e.js","Chaque modification du score ou du SQL"),
 ("succesync.js","Succès, pièces et objets retrouvés avec le code joueur","node succesync.js","Modification des succès ou de la boutique"),
]: au.append(list(r))
for c,w in zip("ABCD",[34,52,58,34]): au.column_dimensions[c].width=w
for row in au.iter_rows():
    for c in row: c.alignment=Alignment(wrap_text=True,vertical="top")
for c in au[1]: c.font=Font(bold=True)

m = wb.create_sheet("Mode d'emploi",0)
lines = ["Plan de test — BPE Simulator","",
"1. Onglet « Cas de test » : un cas par ligne, à filtrer par domaine ou priorité.",
"2. P1 = indispensable avant chaque mise en ligne ; P2 = à chaque version importante ; P3 = ponctuellement.",
"3. Pour chaque cas : préparer la situation, suivre les étapes, comparer au résultat attendu.",
"4. Remplir les colonnes jaunes : appareil / navigateur, statut (liste : OK, KO, Bloqué…), commentaire.",
"5. Un KO : noter ce qui s'est passé, avec une capture si possible, et me renvoyer le fichier.",
"6. Onglet « Configurations » : appareils et tailles d'écran à couvrir.",
"7. Onglet « Tests automatiques » : ce que je lance de mon côté (parties simulées, chevauchements, sauvegardes, score).",
"",
"Astuce : pour atteindre vite une situation (95 %, Direction projet…), jouer une partie avec un héros rapide ou me demander une partie de test préparée.",
"", f"{len(C)} cas au total.",""]
for l in lines: m.append([l])
m["A1"].font=Font(bold=True,size=14); m.column_dimensions["A"].width=110
m.append(["Domaine","Cas","dont P1"])
for k,v in cnt.items(): m.append([k,v,sum(1 for c in C if c[0]==k and c[1]=="P1")])
for c in m[len(lines)+1]: c.font=Font(bold=True)
m.column_dimensions["B"].width=8; m.column_dimensions["C"].width=8
wb.save("/home/user/BPE-Simulator/plan-de-test.xlsx")
print(len(C), sum(1 for c in C if c[1]=="P1"), dict(cnt))
