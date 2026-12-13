-- Empreintes des fonctions et contraintes de la base du classement.
-- À lancer dans Supabase (SQL Editor > New query > Run) et à comparer aux valeurs attendues ci-dessous,
-- calculées sur la copie locale construite par base-locale.sh à partir des scripts de ce dossier.
--   contrainte | scores.scores_valeurs | f95835c911e7635fabca1a3b40b06798
--   fonction | commencer_partie | 704dde8af0c8f3b0c4028f17094efd84
--   fonction | enregistrer_records | badba7ae3009433ec7b82daddc2cdaa4
--   fonction | enregistrer_succes | f910d1a60fceb8506764289d4580830d
--   fonction | pseudo_du_joueur | 2b5ef29cef1f4325127413a5711aeb5d
--   fonction | records_du_joueur | 63bf806e99c14876a35aaec32646d0a3
--   fonction | reserver_pseudo | f9bcd197ef2876b4e3a57ce1993f9142
--   fonction | scores_avant_ajout | c3859a5ff61e69596a2abff23dd7b815
--   fonction | succes_du_joueur | fcf5c659180add2a90ea65a7af9be42f

select 'fonction' as type, p.proname as nom,
       md5(p.prosrc || '|' || coalesce(array_to_string(p.proconfig, ','), '') || '|' || p.prosecdef::text) as empreinte
from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public'
union all
select 'contrainte', conrelid::regclass::text || '.' || conname, md5(pg_get_constraintdef(oid))
from pg_constraint where connamespace = 'public'::regnamespace and contype in ('c', 'u', 'f')
order by 1, 2;
