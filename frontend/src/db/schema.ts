import { pgTable, serial, bigserial, text, integer, bigint, varchar, customType, timestamp, point, boolean, foreignKey, primaryKey, unique } from "drizzle-orm/pg-core"
import { sql } from "drizzle-orm"



export const aleas = pgTable("aleas", {
	id: serial().notNull(),
	nom: text().notNull(),
	commentaire: text(),
}, (table) => [
	primaryKey({ columns: [table.id], name: "aleas_pk"}),
]);

export const aleasInitiatives = pgTable("aleas_initiatives", {
	id: serial().notNull(),
	aleaId: integer("alea_id").references(() => aleas.id),
	initiativeId: integer("initiative_id").references(() => initiatives.id),
}, (table) => [
	primaryKey({ columns: [table.id], name: "aleas_initiatives_pk"}),
]);

export const departements = pgTable("departements", {
	id: serial().notNull(),
	nom: text(),
	codeDepartement: varchar("code_departement", { length: 3 }),
	geometrie: customType({ dataType: () => 'polygon' })(),
	idRegion: integer("id_region").references(() => regions.id),
}, (table) => [
	primaryKey({ columns: [table.id], name: "departements_pk"}),
]);

export const departementsInitiatives = pgTable("departements_initiatives", {
	id: serial().notNull(),
	departementId: integer("departement_id").references(() => departements.id),
	initiativeId: integer("initiative_id").references(() => initiatives.id),
}, (table) => [
	primaryKey({ columns: [table.id], name: "departements_initiatives_pk"}),
]);

export const initiatives = pgTable("initiatives", {
	id: serial().notNull(),
	titre: text(),
	typeInitiative: text("type_initiative"),
	liens: text(),
	images: text(),
	description: text(),
	domaines: text(),
	typePorteurInitiative: text("type_porteur_initiative"),
	nomPorteur: text("nom_porteur"),
	echelleTerritorial: text("echelle_territorial"),
}, (table) => [
	primaryKey({ columns: [table.id], name: "initiatives_pk"}),
]);

export const pays = pgTable("pays", {
	id: serial().notNull(),
	nom: text(),
	geometrie: customType({ dataType: () => 'polygon' })(),
}, (table) => [
	primaryKey({ columns: [table.id], name: "pays_pk"}),
]);

export const paysInitiatives = pgTable("pays_initiatives", {
	id: serial().notNull(),
	paysId: integer("pays_id").references(() => pays.id),
	initiativeId: integer("initiative_id").references(() => initiatives.id),
}, (table) => [
	primaryKey({ columns: [table.id], name: "pays_initiatives_pk"}),
]);

export const regions = pgTable("regions", {
	id: serial().notNull(),
	nom: text(),
	codeRegion: varchar("code_region", { length: 2 }),
	geometrie: customType({ dataType: () => 'polygon' })(),
}, (table) => [
	primaryKey({ columns: [table.id], name: "regions_pk"}),
]);

export const regionsInitiatives = pgTable("regions_initiatives", {
	id: serial().notNull(),
	regionId: integer("region_id").references(() => regions.id),
	initiativeId: integer("initiative_id").references(() => initiatives.id),
}, (table) => [
	primaryKey({ columns: [table.id], name: "regions_initiatives_pk"}),
]);

export const sources = pgTable("sources", {
	id: serial().notNull(),
	nom: text().notNull(),
	type: text(),
}, (table) => [
	primaryKey({ columns: [table.id], name: "sources_pk"}),
]);

export const tasks = pgTable("tasks", {
	id: serial().notNull(),
	sourceId: integer("source_id").notNull().references(() => sources.id),
	nom: text().notNull(),
	nextRun: timestamp("next_run"),
	lastRun: timestamp("last_run"),
	locked: boolean(),
}, (table) => [
	primaryKey({ columns: [table.id], name: "tasks_pk"}),
]);

export const tasksJobs = pgTable("tasks_jobs", {
	id: bigserial({ mode: 'number' }).notNull(),
	taskId: integer("task_id").notNull().references(() => tasks.id),
	status: text(),
	jobTimeout: integer("job_timeout"),
	ttl: integer(),
}, (table) => [
	primaryKey({ columns: [table.id], name: "tasks_jobs_pk"}),
]);

export const tasksJobsSummaries = pgTable("tasks_jobs_summaries", {
	id: bigserial({ mode: 'number' }).notNull(),
	jobId: bigint("job_id", { mode: 'number' }).notNull().references(() => tasksJobs.id),
	message: text(),
}, (table) => [
	primaryKey({ columns: [table.id], name: "tasks_jobs_summaries_pk"}),
	unique("tasks_jobs_summaries_job_id_key").on(table.jobId),]);

export const villes = pgTable("villes", {
	id: serial().notNull(),
	nom: text(),
	codeInsee: varchar("code_insee", { length: 5 }),
	codePostal: varchar("code_postal", { length: 5 }),
	geometrie: point(),
	idDepartement: integer("id_departement").references(() => departements.id),
}, (table) => [
	primaryKey({ columns: [table.id], name: "villes_pk"}),
]);

export const villesInitiatives = pgTable("villes_initiatives", {
	id: serial().notNull(),
	villeId: integer("ville_id").references(() => villes.id),
	initiativeId: integer("initiative_id").references(() => initiatives.id),
}, (table) => [
	primaryKey({ columns: [table.id], name: "villes_initiatives_pk"}),
]);
