-- =====================================================================
-- BPE Simulator · note de délai comptée en jours entiers (à exécuter une fois)
-- Supabase > SQL Editor > New query > Run
-- Le jeu compte le délai en jours entiers, comme il l'affiche (J+99,8 s'affiche J+99) ;
-- la base recalculait le score avec le délai exact, d'où un score enregistré plus bas
-- que celui affiché en fin de partie (ex. 9 710 affiché, 9 674 enregistré).
-- 1. Le contrôle à l'ajout compte désormais floor(total), comme le jeu (index.html, C2).
-- 2. Les scores enregistrés depuis le 27 novembre sont recalculés avec la même formule (ils ne peuvent que monter).
-- Sans danger si relancé.
-- =====================================================================
begin;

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
    -- Qualité : note nulle à 40 %, parfaite dès 90 %
    nq := greatest(0, least(100, (new.qualite - 40) / 50 * 100));
    -- Coût : 100, 95, 85, 65, 25 selon le nombre de missions payées, puis 0 dès la 5e
    nb := case new.cout / 5000 when 0 then 100 when 1 then 95 when 2 then 85 when 3 then 65 when 4 then 25 else 0 end;
    -- Délai : en jours entiers, comme affiché dans le jeu (J+90,5 → note parfaite)
    nd := greatest(0, least(100, (170 - greatest(90, floor(new.total))) / 80 * 100));
    base := floor(10000 * cbrt((nq / 100) * (nb / 100) * (nd / 100)) + 0.5);
    new.score := case when base > 0 then
                   greatest(0, least(10000, base + case new.gonogo when 'go-ok' then 200 when 'go-ko' then -200
                                                                   when 'nogo' then 100 else 0 end))
                 else 0 end;
  end if;

  -- Score accepté : le pseudo est réservé à ce joueur s'il était encore libre
  insert into public.pseudos (cle, pseudo, joueur_id) values (lower(new.pseudo), new.pseudo, new.joueur_id)
  on conflict (cle) do nothing;
  return new;
end $$;


-- Scores déjà enregistrés : même calcul, en jours entiers
update public.scores s
   set score = x.nouveau
  from (
    select id,
           case when base > 0 then
             greatest(0, least(10000, base + case gonogo when 'go-ok' then 200 when 'go-ko' then -200
                                                         when 'nogo' then 100 else 0 end))
           else 0 end as nouveau
      from (
        select id, gonogo,
               floor(10000 * cbrt(
                 (greatest(0, least(100, (qualite - 40) / 50 * 100)) / 100)
               * ((case cout / 5000 when 0 then 100 when 1 then 95 when 2 then 85 when 3 then 65 when 4 then 25 else 0 end) / 100.0)
               * (greatest(0, least(100, (170 - greatest(90, floor(total))) / 80 * 100)) / 100)
               ) + 0.5)::integer as base
          from public.scores
         where partie_id is not null and total is not null and qualite is not null and cout is not null
           -- depuis le passage du jeu aux jours entiers (27 novembre)
           and created_at >= timestamptz '2026-11-27 00:00:00+01'
      ) b
  ) x
 where s.id = x.id and x.nouveau > s.score;

commit;
