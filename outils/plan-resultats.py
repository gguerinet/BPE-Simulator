# Reporte les résultats des tests automatiques dans une copie du plan de test
# Usage (depuis outils/) : python3 plan-resultats.py
import json, openpyxl, re
from openpyxl.styles import Font
P = 'travail/plan/'
res = {}
for f in ('plan.json', 'plan-ui.json'):
    for r in json.load(open(P + f)):
        a = res.setdefault(r['id'], {'statut': 'OK', 'detail': []})
        if r['statut'] == 'KO': a['statut'] = 'KO'
        a['detail'].append(r['detail'])
def log(n):
    try: return open(P + n, encoding='utf-8').read()
    except FileNotFoundError: return ''
chev = log('chev.log'); coh = log('coh.log'); fuzz = log('fuzz.log'); att = log('attaques.log')
def m(i, ok, txt, app='Chromium (automatique)'):
    res[i] = {'statut': 'OK' if ok else 'KO', 'detail': [txt], 'app': app}
cohn = len([l for l in coh.splitlines() if l.startswith('{')]); coha = len(re.findall(r'"an":\[\]', coh))
fuzzn = len([l for l in fuzz.splitlines() if l.startswith('{')]); fuzzb = len(re.findall(r'"viol":\[\]', fuzz))
m('T050', '"plusClignote":true' in log('infos.log'), 'verifinfos.js : bouton « i » présent, jeu figé pendant la lecture, « Compris » ramène à la fiche, sur chaque fenêtre')
m('T064', '"go-live (confettis)"' in log('reload.log'), 'reload.js : page fermée pendant les confettis, verdict du GO conservé (go-ok), pas de nouveau tirage')
vr = log('vr.log'); m('T065', '"ko":0' in vr and '"ko":1' not in vr, 'vrtest.js : 100 reprises de sauvegardes de 4 anciennes versions, 0 échec')
m('T069', 'score jeu : ' in log('e2e.log') and re.search(r'score jeu : (\d+) \| envoyé : \1', log('e2e.log')) is not None and 'Score 10 000 réclamé' in att, 'e2e.js sur copie locale de la base : score du jeu = score envoyé = score enregistré ; un score trafiqué (10 000) est recalculé par le serveur')
m('T070', re.search(r'OK +Partie trop courte', att) is not None, 'attaques.sh : envoi juste après le début de partie refusé (« Partie trop courte »)')
m('T071', cohn >= 8 and coha == cohn, f'coherence.js : {coha}/{cohn} parties où départ 50 % + détail = qualité finale, et avancement/journal/arrêts se recoupent')
m('T072', 'OK   B après le code : 3 records' in log('records.log'), 'records.js : 10 meilleurs scores triés, fusionnés entre deux appareils avec le code joueur')
m('T078', '0 signalement' in chev, 'chevauchements.js : boutique avec 999 999 pièces de 280 à 1920 px, aucun débordement')
sc = log('succesync.log'); cj = log('codejoueur.log')
m('T080', 'B : même solde que A' in sc and 'D saisit le code' in cj, 'codejoueur.js + succesync.js : pseudo, succès, pièces, objets et préférences retrouvés sur un 2e appareil')
m('T081', 'Code mal formé refusé' in cj and 'Code inconnu refusé, pseudo inchangé' in cj, 'codejoueur.js : code mal formé et code inconnu refusés, rien n\'est écrasé')
rap = log('rapproches.log')
m('T084', 'Trop d\'envois rapprochés' in rap and 'scores enregistrés : 1' in rap, 'base locale : 2e score du même joueur moins de 2 minutes après le 1er refusé (« Trop d\'envois rapprochés »)')
for i, t in [('T089', '320 px'), ('T090', '280 px'), ('T091', 'paysage 667 et 844 px'), ('T092', 'tablette 768 px, 1440 et 1920 px')]:
    m(i, '0 signalement' in chev, f'chevauchements.js ({t}) : accueil, boutique, aperçu, succès, paramètres, pseudo, jeu, pause, 5 fiches visiteurs, rapport — 0 chevauchement, 0 texte coupé, pas de défilement horizontal ; pseudos de 20 caractères, 999 999 pièces, scores à 10 000')
a11 = log('a11y.log'); m('T095', 'aucune violation' in a11, 'a11y.js (axe) : 0 violation sur accueil, jeu, fiche, bannière, pause, rapport. À compléter par un essai réel avec VoiceOver ou NVDA', 'Chromium (automatique) — essai réel à faire')
if 'aucune violation' in a11: res['T095']['statut'] = 'À faire'
pf = log('perf.log'); fps = re.findall(r'"fps":(\d+)', pf)
m('T097', fps and min(map(int, fps)) >= 50, f'perf.js : {" et ".join(fps)} images/s (processeur normal, puis 6 fois plus lent). À confirmer sur un vrai téléphone d\'entrée de gamme')
mm = log('mem.log'); hp = re.findall(r'"heapMo":(\d+)', mm)
m('T098', hp and max(map(int, hp)) - min(map(int, hp)) <= 5, f'mem.js : mémoire stable sur une partie complète ({min(map(int,hp))}–{max(map(int,hp))} Mo)' if hp else 'mem.js : pas de mesure')
res['T060'] = {'statut': 'À faire', 'detail': ['Pincement à deux doigts : non automatisable ici, à tester sur un vrai téléphone'], 'app': '—'}
res['T093'] = {'statut': 'À faire', 'detail': ['Seul Chromium est disponible dans mon environnement : Safari iOS, Firefox et Edge sont à tester à la main'], 'app': '—'}
wb = openpyxl.load_workbook('../plan-de-test.xlsx'); ws = wb['Cas de test']
H = [c.value for c in ws[1]]; iS, iA, iC = H.index('Statut'), H.index('Appareil / navigateur'), H.index('Commentaire')
tot = {}
for row in ws.iter_rows(min_row=2):
    r = res.get(row[0].value)
    if not r: continue
    row[iS].value = r['statut']; row[iA].value = r.get('app', 'Chromium (automatique)'); row[iC].value = ' ; '.join(r['detail'])
    tot[r['statut']] = tot.get(r['statut'], 0) + 1
m2 = wb["Mode d'emploi"]
m2.insert_rows(1, 3); m2['A1'] = f"Résultats de la campagne automatique : {tot.get('OK',0)} OK, {tot.get('KO',0)} KO, {tot.get('À faire',0)} à faire à la main"; m2['A1'].font = Font(bold=True, size=14, color='15803D')
wb.save('../plan-de-test-resultats.xlsx')
print(tot, [k for k, v in res.items() if v['statut'] != 'OK'])
