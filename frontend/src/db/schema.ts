import {
  bigint,
  bigserial,
  boolean,
  customType,
  integer,
  pgTable,
  point,
  primaryKey,
  serial,
  text,
  timestamp,
  unique,
  varchar,
} from "drizzle-orm/pg-core";

export const aleas = pgTable(
  "aleas",
  {
    id: serial().notNull(),
    nom: varchar().notNull(),
    commentaire: text(),
  },
  (table) => [primaryKey({ columns: [table.id], name: "aleas_pk" })],
);

export const aleasInitiatives = pgTable(
  "aleas_initiatives",
  {
    aleaId: integer("alea_id")
      .notNull()
      .references(() => aleas.id),
    initiativeId: integer("initiative_id")
      .notNull()
      .references(() => initiatives.id),
  },
  (table) => [
    primaryKey({
      columns: [table.aleaId, table.initiativeId],
      name: "aleas_initiatives_pk",
    }),
  ],
);

export const departements = pgTable(
  "departements",
  {
    id: serial().notNull(),
    nom: varchar(),
    codeDepartement: varchar("code_departement", { length: 3 }),
    geometrie: customType({ dataType: () => "polygon" })(),
    idRegion: integer("id_region").references(() => regions.id),
  },
  (table) => [primaryKey({ columns: [table.id], name: "departements_pk" })],
);

export const departementsInitiatives = pgTable(
  "departements_initiatives",
  {
    departementId: integer("departement_id")
      .notNull()
      .references(() => departements.id),
    initiativeId: integer("initiative_id")
      .notNull()
      .references(() => initiatives.id),
  },
  (table) => [
    primaryKey({
      columns: [table.departementId, table.initiativeId],
      name: "departements_initiatives_pk",
    }),
  ],
);

export const initiatives = pgTable(
  "initiatives",
  {
    id: serial().notNull(),
    titre: varchar(),
    typeInitiative: varchar("type_initiative"),
    liens: text(),
    images: text(),
    description: text(),
    domaines: varchar(),
    typePorteurInitiative: varchar("type_porteur_initiative"),
    nomPorteur: varchar("nom_porteur"),
    echelleTerritorial: varchar("echelle_territorial"),
  },
  (table) => [primaryKey({ columns: [table.id], name: "initiatives_pk" })],
);

export const pays = pgTable(
  "pays",
  {
    id: serial().notNull(),
    nom: varchar(),
    geometrie: customType({ dataType: () => "polygon" })(),
  },
  (table) => [primaryKey({ columns: [table.id], name: "pays_pk" })],
);

export const paysInitiatives = pgTable(
  "pays_initiatives",
  {
    paysId: integer("pays_id")
      .notNull()
      .references(() => pays.id),
    initiativeId: integer("initiative_id")
      .notNull()
      .references(() => initiatives.id),
  },
  (table) => [
    primaryKey({
      columns: [table.paysId, table.initiativeId],
      name: "pays_initiatives_pk",
    }),
  ],
);

export const regions = pgTable(
  "regions",
  {
    id: serial().notNull(),
    nom: varchar(),
    codeRegion: varchar("code_region", { length: 2 }),
    geometrie: customType({ dataType: () => "polygon" })(),
  },
  (table) => [primaryKey({ columns: [table.id], name: "regions_pk" })],
);

export const regionsInitiatives = pgTable(
  "regions_initiatives",
  {
    regionId: integer("region_id")
      .notNull()
      .references(() => regions.id),
    initiativeId: integer("initiative_id")
      .notNull()
      .references(() => initiatives.id),
  },
  (table) => [
    primaryKey({
      columns: [table.regionId, table.initiativeId],
      name: "regions_initiatives_pk",
    }),
  ],
);

export const sources = pgTable(
  "sources",
  {
    id: serial().notNull(),
    nom: varchar().notNull(),
    type: varchar(),
  },
  (table) => [primaryKey({ columns: [table.id], name: "sources_pk" })],
);

export const tasks = pgTable(
  "tasks",
  {
    id: serial().notNull(),
    sourceId: integer("source_id")
      .notNull()
      .references(() => sources.id),
    nom: varchar().notNull(),
    nextRun: timestamp("next_run"),
    lastRun: timestamp("last_run"),
    locked: boolean(),
  },
  (table) => [primaryKey({ columns: [table.id], name: "tasks_pk" })],
);

export const tasksJobs = pgTable(
  "tasks_jobs",
  {
    id: bigserial({ mode: "number" }).notNull(),
    taskId: integer("task_id")
      .notNull()
      .references(() => tasks.id),
    status: varchar(),
    jobTimeout: integer("job_timeout"),
    ttl: integer(),
  },
  (table) => [primaryKey({ columns: [table.id], name: "tasks_jobs_pk" })],
);

export const tasksJobsSummaries = pgTable(
  "tasks_jobs_summaries",
  {
    id: bigserial({ mode: "number" }).notNull(),
    jobId: bigint("job_id", { mode: "number" })
      .notNull()
      .references(() => tasksJobs.id),
    message: text(),
  },
  (table) => [
    primaryKey({ columns: [table.id], name: "tasks_jobs_summaries_pk" }),
    unique("tasks_jobs_summaries_job_id_key").on(table.jobId),
  ],
);

export const villes = pgTable(
  "villes",
  {
    id: serial().notNull(),
    nom: varchar(),
    codeInsee: varchar("code_insee", { length: 5 }),
    codePostal: varchar("code_postal", { length: 5 }),
    geometrie: point(),
    idDepartement: integer("id_departement").references(() => departements.id),
  },
  (table) => [primaryKey({ columns: [table.id], name: "villes_pk" })],
);

export const villesInitiatives = pgTable(
  "villes_initiatives",
  {
    villeId: integer("ville_id")
      .notNull()
      .references(() => villes.id),
    initiativeId: integer("initiative_id")
      .notNull()
      .references(() => initiatives.id),
  },
  (table) => [
    primaryKey({
      columns: [table.villeId, table.initiativeId],
      name: "villes_initiatives_pk",
    }),
  ],
);
