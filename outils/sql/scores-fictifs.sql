-- Scores fictifs pour garnir le classement (tous sous le bronze, faciles à dépasser).
-- À lancer une fois dans Supabase (SQL Editor). Le contrôle des envois est coupé le temps de l'ajout, puis rétabli.
-- Les pseudos ne sont pas réservés : un vrai joueur peut les prendre, son meilleur score remplacera alors la ligne fictive.
begin;
alter table public.scores disable trigger scores_avant_ajout;
insert into public.scores (pseudo, hero, score, joueur_id, created_at) values
  ('Jocelyne',       'hugues',   4620, gen_random_uuid(), now() - interval '9 days'),
  ('Michael',        'francois', 4380, gen_random_uuid(), now() - interval '8 days'),
  ('Stéphane',       'samuel',   4150, gen_random_uuid(), now() - interval '7 days'),
  ('Alexandre',      'gabriel',  3870, gen_random_uuid(), now() - interval '6 days'),
  ('Pierre-Olivier', 'francois', 3540, gen_random_uuid(), now() - interval '5 days'),
  ('Virginie',       'gabriel',  3260, gen_random_uuid(), now() - interval '4 days'),
  ('Serge',          'samuel',   2940, gen_random_uuid(), now() - interval '3 days'),
  ('Karel',          'hugues',   2610, gen_random_uuid(), now() - interval '2 days');
alter table public.scores enable trigger scores_avant_ajout;
commit;
