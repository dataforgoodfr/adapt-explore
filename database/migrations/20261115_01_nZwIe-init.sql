-- init
-- depends 

CREATE TABLE pays (
  id serial CONSTRAINT pays_pk PRIMARY KEY,
  nom text,
  geometrie polygon
);

CREATE TABLE regions (
  id serial CONSTRAINT regions_pk PRIMARY KEY,
  nom text,
  code_region varchar(2),
  geometrie polygon
);

CREATE TABLE departements (
  id serial CONSTRAINT departements_pk PRIMARY KEY,
  nom text,
  code_departement VARCHAR(3),
  geometrie polygon,
  id_region INTEGER REFERENCES regions
);

CREATE TABLE villes (
  id serial CONSTRAINT villes_pk PRIMARY KEY,
  nom text,
  code_insee varchar(5),
  code_postal VARCHAR(5),
  geometrie point,
  id_departement INTEGER REFERENCES departements
  );

CREATE TABLE aleas (
  id serial CONSTRAINT aleas_pk PRIMARY KEY,
  nom text NOT NULL,
  commentaire text
);

CREATE TABLE initiatives (
  id serial CONSTRAINT initiatives_pk PRIMARY KEY,
  titre text,
  type_initiative text,
  liens text,
  images text,
  description text,
  domaines text,
  type_porteur_initiative text,
  nom_porteur text,
  pays integer REFERENCES pays,
  region integer REFERENCES regions,
  departement integer REFERENCES departements,
  ville integer REFERENCES villes,
  echelle_territorial text
);

CREATE TABLE aleas_initiatives (
  id serial CONSTRAINT aleas_initiatives_pk PRIMARY KEY,
  alea_id integer REFERENCES aleas,
  initiative_id integer REFERENCES initiatives
);

CREATE TABLE pays_initiatives (
  id serial CONSTRAINT pays_initiatives_pk PRIMARY KEY,
  pays_id integer REFERENCES pays,
  initiative_id integer REFERENCES initiatives
);

CREATE TABLE regions_initiatives (
  id serial CONSTRAINT regions_initiatives_pk PRIMARY KEY,
  region_id integer REFERENCES regions,
  initiative_id integer REFERENCES initiatives
);

CREATE TABLE departements_initiatives (
  id serial CONSTRAINT departements_initiatives_pk PRIMARY KEY,
  departement_id integer REFERENCES departements,
  initiative_id integer REFERENCES initiatives
);

CREATE TABLE villes_initiatives (
  id serial CONSTRAINT villes_initiatives_pk PRIMARY KEY,
  ville_id integer REFERENCES villes,
  initiative_id integer REFERENCES initiatives
);

CREATE TABLE sources (
  id serial CONSTRAINT sources_pk PRIMARY KEY,
  nom text NOT NULL,
  type text
);

CREATE TABLE tasks (
  id serial CONSTRAINT tasks_pk PRIMARY KEY,
  source_id integer NOT NULL UNIQUE,
  nom text NOT NULL,
  next_run timestamp,
  last_run timestamp,
  locked boolean
);

CREATE TABLE tasks_jobs (
  id bigserial CONSTRAINT tasks_jobs_pk PRIMARY KEY,
  task_id integer NOT NULL REFERENCES tasks,
  status text,
  job_timeout integer,
  ttl integer
);

CREATE TABLE tasks_jobs_summaries (
  id bigserial CONSTRAINT tasks_jobs_summaries_pk PRIMARY KEY,
  job_id bigint NOT NULL REFERENCES tasks_jobs UNIQUE,
  message text
);
