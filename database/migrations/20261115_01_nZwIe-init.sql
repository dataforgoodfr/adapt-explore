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
  type_initiative text,
  liens text,
  images text,
  description text,
  domaines varchar,
  type_porteur_initiative varchar,
  nom_porteur varchar,
  echelle_territorial varchar
);

CREATE TABLE aleas_initiatives (
  id serial CONSTRAINT aleas_initiatives_pk PRIMARY KEY,
  alea_id integer REFERENCES aleas,
  initiative_id integer REFERENCES initiatives,
  alea_nom varchar,
  initiative_titre varchar
);

CREATE TABLE pays_initiatives (
  id serial CONSTRAINT pays_initiatives_pk PRIMARY KEY,
  pays_id integer REFERENCES pays,
  initiative_id integer REFERENCES initiatives,
  pays_nom varchar,
  initiative_titre varchar
);

CREATE TABLE regions_initiatives (
  id serial CONSTRAINT regions_initiatives_pk PRIMARY KEY,
  region_id integer REFERENCES regions,
  initiative_id integer REFERENCES initiatives,
  region_nom varchar,
  initiative_titre varchar
);

CREATE TABLE departements_initiatives (
  id serial CONSTRAINT departements_initiatives_pk PRIMARY KEY,
  departement_id integer REFERENCES departements,
  initiative_id integer REFERENCES initiatives,
  departement_nom varchar,
  initiative_titre varchar
);

CREATE TABLE villes_initiatives (
  id serial CONSTRAINT villes_initiatives_pk PRIMARY KEY,
  ville_id integer REFERENCES villes,
  initiative_id integer REFERENCES initiatives,
  ville_nom varchar,
  initiative_titre varchar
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

-- sync_pays_initiatives_names
CREATE OR REPLACE FUNCTION sync_pays_initiatives_names()
RETURNS TRIGGER AS $$
BEGIN
  SELECT nom INTO NEW.pays_nom FROM pays WHERE id = NEW.pays_id;
  SELECT titre INTO NEW.initiative_titre FROM initiatives WHERE id = NEW.initiative_id;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_pays_initiatives_sync
BEFORE INSERT OR UPDATE ON pays_initiatives
FOR EACH ROW EXECUTE FUNCTION sync_pays_initiatives_names();
-- end sync_pays_initiatives_names

-- sync_regions_initiatives_names
CREATE OR REPLACE FUNCTION sync_regions_initiatives_names()
RETURNS TRIGGER AS $$
BEGIN
  SELECT nom INTO NEW.region_nom FROM regions WHERE id = NEW.region_id;
  SELECT titre INTO NEW.initiative_titre FROM initiatives WHERE id = NEW.initiative_id;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_regions_initiatives_sync
BEFORE INSERT OR UPDATE ON regions_initiatives
FOR EACH ROW EXECUTE FUNCTION sync_regions_initiatives_names();
-- end sync_regions_initiatives_names

-- sync_aleas_initiatives_names
CREATE OR REPLACE FUNCTION sync_aleas_initiatives_names()
RETURNS TRIGGER AS $$
BEGIN
  SELECT nom INTO NEW.alea_nom FROM aleas WHERE id = NEW.alea_id;
  SELECT titre INTO NEW.initiative_titre FROM initiatives WHERE id = NEW.initiative_id;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_aleas_initiatives_sync
BEFORE INSERT OR UPDATE ON aleas_initiatives
FOR EACH ROW EXECUTE FUNCTION sync_aleas_initiatives_names();
-- end sync_aleas_initiatives_names

-- sync_departements_initiatives_names
CREATE OR REPLACE FUNCTION sync_departements_initiatives_names()
RETURNS TRIGGER AS $$
BEGIN
  SELECT nom INTO NEW.departement_nom FROM departements WHERE id = NEW.departement_id;
  SELECT titre INTO NEW.initiative_titre FROM initiatives WHERE id = NEW.initiative_id;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_departements_initiatives_sync
BEFORE INSERT OR UPDATE ON departements_initiatives
FOR EACH ROW EXECUTE FUNCTION sync_departements_initiatives_names();
-- end sync_departements_initiatives_names

-- sync_villes_initiatives_names
CREATE OR REPLACE FUNCTION sync_villes_initiatives_names()
RETURNS TRIGGER AS $$
BEGIN
  SELECT nom INTO NEW.ville_nom FROM villes WHERE id = NEW.ville_id;
  SELECT titre INTO NEW.initiative_titre FROM initiatives WHERE id = NEW.initiative_id;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_villes_initiatives_sync
BEFORE INSERT OR UPDATE ON villes_initiatives
FOR EACH ROW EXECUTE FUNCTION sync_villes_initiatives_names();
-- end sync_villes_initiatives_names
