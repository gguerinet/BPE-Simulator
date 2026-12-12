# Analyse détaillée des parties simulées (sortie de balance.js) : python3 agg2.py travail/eq/*.log
import json, sys, statistics as st
L = [json.loads(l) for f in sys.argv[1:] for l in open(f) if l.startswith('{')]
bad = [x for x in L if 'bloque' in x or x.get('viol') or x.get('errs')]
print('parties', len(L), '· anomalies', len(bad), bad[:3])
L = [x for x in L if 'score' in x]
H = ['francois', 'gabriel', 'hugues', 'samuel']
S = list(dict.fromkeys(x['s'] for x in L))
med = lambda s: 'platine' if s >= 9000 else 'or' if s >= 8000 else 'argent' if s >= 7000 else 'bronze' if s >= 5000 else 'aucune'
q = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))]

print('\n== Score moyen par stratégie et héros (écart max entre héros) ==')
print('%-10s' % '', ' '.join('%8s' % h[:8] for h in H), '  écart   moy   méd   p10   p90  >10k')
for s in S:
    r = [x for x in L if x['s'] == s]
    m = [st.mean(w) for h in H if (w := [x['score'] for x in r if x['hero'] == h])]
    v = [x['score'] for x in r]
    print('%-10s' % s, ' '.join(('%8.0f' % st.mean(w)) if (w := [x['score'] for x in r if x['hero'] == h]) else '       -' for h in H), ' %6.0f %5.0f %5.0f %5.0f %5.0f %4d%%' % (max(m) - min(m), st.mean(v), st.median(v), q(v, .1), q(v, .9), 100 * sum(a > 10000 for a in v) / len(v)))

print('\n== Par héros, toutes stratégies ==')
for h in H:
    r = [x for x in L if x['hero'] == h]; v = [x['score'] for x in r]
    if not r: continue
    md = {k: 100 * sum(med(a) == k for a in v) / len(v) for k in ['aucune', 'bronze', 'argent', 'or', 'platine']}
    print('%-9s moy %5.0f méd %5.0f | délai %5.1f qual %4.1f coût %6.0f burn %.2f bw %.2f imprév %.1f régr %.1f | %s' % (
        h, st.mean(v), st.median(v), st.mean(x['total'] for x in r), st.mean(x['q'] for x in r), st.mean(x['cout'] for x in r),
        st.mean(x['burn'] for x in r), st.mean(x['bwN'] for x in r), st.mean(x['imprevus'] for x in r), st.mean(x['regressions'] for x in r),
        ' '.join('%s %2.0f%%' % (k, p) for k, p in md.items())))

print('\n== Détail par stratégie (toutes héros) ==')
print('%-10s %5s %5s %5s %6s %4s %4s %5s %5s %5s %5s' % ('', 'délai', 'qual', 'nulQ', 'coût', 'burn', 'bw', 'GO%', 'GOok', 'nuitT', 'café'))
for s in S:
    r = [x for x in L if x['s'] == s]
    go = [x for x in r if x['gonogo'] in ('go-ok', 'go-ko')]
    print('%-10s %5.1f %5.1f %4.0f%% %6.0f %4.2f %4.2f %4.0f%% %4.0f%% %5.1f %5.1f' % (
        s, st.mean(x['total'] for x in r), st.mean(x['q'] for x in r), 100 * sum(x['score'] == 0 for x in r) / len(r),
        st.mean(x['cout'] for x in r), st.mean(x['burn'] for x in r), st.mean(x['bwN'] for x in r),
        100 * len(go) / len(r), 100 * sum(x['gonogo'] == 'go-ok' for x in go) / max(1, len(go)),
        st.mean(x['nuitsT'] for x in r), st.mean((x['cafe'] or 0) for x in r)))

print('\n== Meilleure stratégie par héros ==')
for h in H:
    best = sorted(((st.mean([x['score'] for x in L if x['s'] == s and x['hero'] == h] or [0]), s) for s in S), reverse=True)[:3]
    print('%-9s' % h, ', '.join('%s %.0f' % (s, a) for a, s in best))
