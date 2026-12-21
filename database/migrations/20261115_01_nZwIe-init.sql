-- init
-- depends 

CREATE TABLE pays (
  id serial CONSTRAINT pays_pk PRIMARY KEY,
  nom varchar,
  geometrie polygon
);

CREATE TABLE regions (
  id serial CONSTRAINT regions_pk PRIMARY KEY,
  nom varchar,
  code_region varchar(2),
  geometrie polygon
);

CREATE TABLE departements (
  id serial CONSTRAINT departements_pk PRIMARY KEY,
  nom varchar,
  code_departement VARCHAR(3),
  geometrie polygon,
  id_region INTEGER REFERENCES regions
);

CREATE TABLE villes (
  id serial CONSTRAINT villes_pk PRIMARY KEY,
  nom varchar,
  code_insee varchar(5),
  code_postal VARCHAR(5),
  geometrie point,
  id_departement INTEGER REFERENCES departements
);

CREATE TABLE aleas (
  id serial CONSTRAINT aleas_pk PRIMARY KEY,
  nom varchar NOT NULL,
  commentaire text
);

CREATE TABLE initiatives (
  id serial CONSTRAINT initiatives_pk PRIMARY KEY,
  titre varchar,
  type_initiative varchar,
  liens text,
  images text,
  description text,
  domaines varchar,
  type_porteur_initiative varchar,
  nom_porteur varchar,
  echelle_territorial varchar
);

CREATE TABLE aleas_initiatives (
  alea_id integer NOT NULL REFERENCES aleas,
  initiative_id integer NOT NULL REFERENCES initiatives,
  CONSTRAINT aleas_initiatives_pk PRIMARY KEY (alea_id, initiative_id)
);

CREATE TABLE pays_initiatives (
  pays_id integer NOT NULL REFERENCES pays,
  initiative_id integer NOT NULL REFERENCES initiatives,
  CONSTRAINT pays_initiatives_pk PRIMARY KEY (pays_id, initiative_id)
);

CREATE TABLE regions_initiatives (
  region_id integer NOT NULL REFERENCES regions,
  initiative_id integer NOT NULL REFERENCES initiatives,
  CONSTRAINT regions_initiatives_pk PRIMARY KEY (region_id, initiative_id)
);

CREATE TABLE departements_initiatives (
  departement_id integer NOT NULL REFERENCES departements,
  initiative_id integer NOT NULL REFERENCES initiatives,
  CONSTRAINT departements_initiatives_pk PRIMARY KEY (departement_id, initiative_id)
);

CREATE TABLE villes_initiatives (
  ville_id integer NOT NULL REFERENCES villes,
  initiative_id integer NOT NULL REFERENCES initiatives,
  CONSTRAINT villes_initiatives_pk PRIMARY KEY (ville_id, initiative_id)
);

CREATE TABLE sources (
  id serial CONSTRAINT sources_pk PRIMARY KEY,
  nom varchar NOT NULL,
  type varchar
);

CREATE TABLE tasks (
  id serial CONSTRAINT tasks_pk PRIMARY KEY,
  source_id integer NOT NULL REFERENCES sources,
  nom varchar NOT NULL,
  next_run timestamp,
  last_run timestamp,
  locked boolean
);

CREATE TABLE tasks_jobs (
  id bigserial CONSTRAINT tasks_jobs_pk PRIMARY KEY,
  task_id integer NOT NULL REFERENCES tasks,
  status varchar,
  job_timeout integer,
  ttl integer
);

CREATE TABLE tasks_jobs_summaries (
  id bigserial CONSTRAINT tasks_jobs_summaries_pk PRIMARY KEY,
  job_id bigint NOT NULL REFERENCES tasks_jobs UNIQUE,
  message text
);
