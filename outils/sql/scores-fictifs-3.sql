-- 8 joueurs fictifs de plus (tous sous le bronze, 6 000). À lancer une fois dans Supabase (SQL Editor).
begin;
alter table public.scores disable trigger scores_avant_ajout;
insert into public.scores (pseudo, hero, score, joueur_id, created_at) values
  ('Sophie G.',          'hugues',   5620, gen_random_uuid(), now() - interval '12 days'),
  ('Pierre-Etienne D.',  'francois', 5310, gen_random_uuid(), now() - interval '10 days 6 hours'),
  ('Eric G.',            'samuel',   4970, gen_random_uuid(), now() - interval '9 days 4 hours'),
  ('Hyacinthe D.',       'gabriel',  4510, gen_random_uuid(), now() - interval '7 days 2 hours'),
  ('Rabie K.',           'hugues',   4030, gen_random_uuid(), now() - interval '5 days 8 hours'),
  ('Marie-Christine T.', 'gabriel',  3390, gen_random_uuid(), now() - interval '3 days 5 hours'),
  ('Dolovine C.',        'samuel',   2780, gen_random_uuid(), now() - interval '1 day 9 hours'),
  ('Anne-Catherine T.',  'francois', 2290, gen_random_uuid(), now() - interval '6 hours');
alter table public.scores enable trigger scores_avant_ajout;
commit;
