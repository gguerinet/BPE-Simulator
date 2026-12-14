-- Scores fictifs : initiale du nom ajoutée aux 8 premiers, et 7 nouveaux (tous sous le bronze, 6 000).
-- À lancer une fois dans Supabase (SQL Editor), après remise-a-zero.sql.
begin;
update public.scores s set pseudo = n.nouveau
  from (values ('Jocelyne', 'Jocelyne B.'), ('Michael', 'Michael R.'), ('Stéphane', 'Stéphane G.'), ('Virginie', 'Virginie F.'),
               ('Serge', 'Serge M.'), ('Karel', 'Karel D.'), ('Pierre-Olivier', 'Pierre-Olivier D.'), ('Alexandre', 'Alexandre B.')) as n(ancien, nouveau)
 where s.pseudo = n.ancien and s.score < 5000;
alter table public.scores disable trigger scores_avant_ajout;
insert into public.scores (pseudo, hero, score, joueur_id, created_at) values
  ('Luc D.',      'gabriel',  5480, gen_random_uuid(), now() - interval '11 days'),
  ('Siham R.',    'samuel',   5150, gen_random_uuid(), now() - interval '10 days'),
  ('Aurélie D.',  'francois', 4890, gen_random_uuid(), now() - interval '8 days 5 hours'),
  ('Pierre A.',   'hugues',   4260, gen_random_uuid(), now() - interval '6 days 3 hours'),
  ('Romain L.',   'gabriel',  3710, gen_random_uuid(), now() - interval '4 days 7 hours'),
  ('Nomeny R.',   'francois', 3080, gen_random_uuid(), now() - interval '2 days 2 hours'),
  ('Stéphane R.', 'samuel',   2450, gen_random_uuid(), now() - interval '1 day');
alter table public.scores enable trigger scores_avant_ajout;
commit;
