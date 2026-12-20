import { defineRelations } from "drizzle-orm";
import * as schema from "./schema";

export const relations = defineRelations(schema, (r) => ({
  aleas: {
    initiatives: r.many.initiatives({
      from: r.aleas.id.through(r.aleasInitiatives.aleaId),
      to: r.initiatives.id.through(r.aleasInitiatives.initiativeId),
    }),
  },
  initiatives: {
    aleas: r.many.aleas(),
    departements: r.many.departements(),
    pays: r.many.pays({
      from: r.initiatives.id.through(r.paysInitiatives.initiativeId),
      to: r.pays.id.through(r.paysInitiatives.paysId),
    }),
    regions: r.many.regions({
      from: r.initiatives.id.through(r.regionsInitiatives.initiativeId),
      to: r.regions.id.through(r.regionsInitiatives.regionId),
    }),
    villes: r.many.villes({
      from: r.initiatives.id.through(r.villesInitiatives.initiativeId),
      to: r.villes.id.through(r.villesInitiatives.villeId),
    }),
  },
  departements: {
    region: r.one.regions({
      from: r.departements.idRegion,
      to: r.regions.id,
    }),
    initiatives: r.many.initiatives({
      from: r.departements.id.through(r.departementsInitiatives.departementId),
      to: r.initiatives.id.through(r.departementsInitiatives.initiativeId),
    }),
    villes: r.many.villes(),
  },
  regions: {
    departements: r.many.departements(),
    initiatives: r.many.initiatives(),
  },
  pays: {
    initiatives: r.many.initiatives(),
  },
  tasks: {
    source: r.one.sources({
      from: r.tasks.sourceId,
      to: r.sources.id,
    }),
    tasksJobs: r.many.tasksJobs(),
  },
  sources: {
    tasks: r.many.tasks(),
  },
  tasksJobs: {
    task: r.one.tasks({
      from: r.tasksJobs.taskId,
      to: r.tasks.id,
    }),
    tasksJobsSummaries: r.one.tasksJobsSummaries(),
  },
  tasksJobsSummaries: {
    tasksJob: r.one.tasksJobs({
      from: r.tasksJobsSummaries.jobId,
      to: r.tasksJobs.id,
    }),
  },
  villes: {
    departement: r.one.departements({
      from: r.villes.idDepartement,
      to: r.departements.id,
    }),
    initiatives: r.many.initiatives(),
  },
}));
