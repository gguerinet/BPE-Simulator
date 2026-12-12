-- =====================================================================
-- BPE Simulator · plus de plafond à 10 000 : un GO réussi (+200) peut porter le score jusqu'à 10 200
-- Supabase > SQL Editor > New query > Run. À exécuter une fois, sans danger si relancé.
-- 1. Règle de la table scores : score accepté jusqu'à 10 200 (au lieu de 10 000)
-- 2. Calcul du score à l'ajout : bonus du GO sans plafond (note qualité nulle à 30 %, NO-GO sans bonus)
-- 3. Records personnels : acceptés jusqu'à 10 200
-- Les scores déjà enregistrés ne changent pas.
-- =====================================================================
begin;

alter table public.scores drop constraint if exists scores_valeurs;
alter table public.scores add constraint scores_valeurs check (coalesce(score between 0 and 10200 and hero in ('francois','gabriel','hugues','samuel') and char_length(pseudo) between 1 and 20 and pseudo !~ '[[:cntrl:]]' and joueur_id is not null, false)) not valid;

create or replace function public.scores_avant_ajout()
returns trigger language plpgsql security definer set search_path = public as $$
declare
  proprio uuid;
  p       public.parties%rowtype;
  nq      double precision;
  nb      double precision;
  nd      double precision;
  base    integer;
begin
  new.pseudo := btrim(new.pseudo);
  new.created_at := now();
  if new.joueur_id is null then
    raise exception 'Joueur inconnu';
  end if;

  -- Le pseudo appartient au joueur qui l'a réservé en premier
  select joueur_id into proprio from public.pseudos where cle = lower(new.pseudo);
  if proprio is not null and proprio <> new.joueur_id then
    raise exception 'Ce pseudo est déjà pris par un autre joueur';
  end if;

  if exists (select 1 from public.scores
             where joueur_id = new.joueur_id and created_at > now() - interval '2 minutes') then
    raise exception 'Trop d''envois rapprochés, réessayez plus tard';
  end if;
  if (select count(*) from public.scores where created_at > now() - interval '1 minute') >= 30 then
    raise exception 'Trop d''envois en ce moment, réessayez plus tard';
  end if;

  if new.partie_id is null then
    if now() >= timestamptz '2026-11-25 00:00:00+01' then
      raise exception 'Partie inconnue : recharge le jeu';
    end if;
  else
    select * into p from public.parties where id = new.partie_id;
    if not found or p.joueur_id <> new.joueur_id then
      raise exception 'Partie inconnue';
    end if;
    if exists (select 1 from public.scores where partie_id = new.partie_id) then
      raise exception 'Score déjà envoyé pour cette partie';
    end if;
    if now() - p.debut < interval '2 minutes' then
      raise exception 'Partie trop courte';
    end if;
    if new.total is null or new.qualite is null or new.cout is null
       or new.total < 20 or new.total > 1000
       or new.qualite < 0 or new.qualite > 100 or new.qualite * 2 <> floor(new.qualite * 2)
       or new.cout < 0 or new.cout > 1000000 or new.cout % 5000 <> 0
       or (new.gonogo is not null and new.gonogo not in ('go-ok', 'go-ko', 'nogo')) then
      raise exception 'Détail de partie invalide';
    end if;
    -- Qualité : note nulle à 30 %, parfaite dès 90 %
    nq := greatest(0, least(100, (new.qualite - 30) / 60 * 100));
    -- Coût : 100, 95, 85, 65, 25 selon le nombre de missions payées, puis 0 dès la 5e
    nb := case new.cout / 5000 when 0 then 100 when 1 then 95 when 2 then 85 when 3 then 65 when 4 then 25 else 0 end;
    -- Délai : en jours entiers, comme affiché dans le jeu (J+90,5 → note parfaite)
    nd := greatest(0, least(100, (170 - greatest(90, floor(new.total))) / 80 * 100));
    base := floor(10000 * cbrt((nq / 100) * (nb / 100) * (nd / 100)) + 0.5);
    new.score := case when base > 0 then
                   greatest(0, base + case new.gonogo when 'go-ok' then 200 when 'go-ko' then -200 else 0 end)
                 else 0 end;
  end if;

  -- Score accepté : le pseudo est réservé à ce joueur s'il était encore libre
  insert into public.pseudos (cle, pseudo, joueur_id) values (lower(new.pseudo), new.pseudo, new.joueur_id)
  on conflict (cle) do nothing;
  return new;
end $$;

create or replace function public.enregistrer_records(j uuid, r jsonb)
returns text language plpgsql volatile security definer set search_path = public as $$
begin
  if j is null or r is null or jsonb_typeof(r) <> 'array' or jsonb_array_length(r) > 10 or pg_column_size(r) > 8000 then
    return 'refuse';
  end if;
  if exists (select 1 from jsonb_array_elements(r) e
             where jsonb_typeof(e) <> 'object'
                or jsonb_typeof(e->'score') <> 'number'
                or (e->>'score')::numeric < 0 or (e->>'score')::numeric > 10200
                or coalesce(e->>'nom', '') not in ('François', 'Gabriel', 'Hugues', 'Samuel')) then
    return 'refuse';
  end if;
  if not exists (select 1 from public.joueurs where joueur_id = j) then
    return 'inconnu';
  end if;
  insert into public.records_joueurs (joueur_id, records, maj) values (j, r, now())
  on conflict (joueur_id) do update set records = excluded.records, maj = excluded.maj;
  return 'ok';
end $$;

commit;
