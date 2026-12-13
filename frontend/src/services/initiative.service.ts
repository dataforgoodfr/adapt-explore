import { asc, desc, eq, isNotNull, sql } from "drizzle-orm";
import { cacheLife } from "next/cache";
import { db } from "@/db/client";
import { aleas, initiatives, localisations } from "@/db/schema";

export type CategoryCount = { label: string; count: number };

const count = sql<number>`count(*)::int`;

async function groupedByTypes(): Promise<CategoryCount[]> {
  "use cache";
  cacheLife("seconds");
  const label = sql<string>`${initiatives.typeInitiative}`;
  return await db
    .select({ label, count })
    .from(initiatives)
    .where(isNotNull(initiatives.typeInitiative))
    .groupBy(initiatives.typeInitiative)
    .orderBy(desc(count), asc(label));
}

async function groupedByAleas(): Promise<CategoryCount[]> {
  "use cache";
  cacheLife("seconds");
  return await db
    .select({ label: aleas.nom, count })
    .from(aleas)
    .innerJoin(initiatives, eq(initiatives.aleaId, aleas.id))
    .groupBy(aleas.nom)
    .orderBy(desc(count), asc(aleas.nom));
}

async function groupedByTerritoires(): Promise<CategoryCount[]> {
  "use cache";
  cacheLife("seconds");
  const label = sql<string>`coalesce(${localisations.region}, 'France entière')`;
  return await db
    .select({ label, count })
    .from(initiatives)
    .leftJoin(localisations, eq(initiatives.localisation, localisations.id))
    .groupBy(label)
    .orderBy(desc(count), asc(label));
}

export type InitiativeSummary = {
  id: number;
  titre: string | null;
  description: string | null;
  typeInitiative: string | null;
  nomPorteur: string | null;
  alea: string | null;
  ville: string | null;
};

async function randomInitiatives(limit = 3): Promise<InitiativeSummary[]> {
  return await db
    .select({
      id: initiatives.id,
      titre: initiatives.titre,
      description: initiatives.description,
      typeInitiative: initiatives.typeInitiative,
      nomPorteur: initiatives.nomPorteur,
      alea: aleas.nom,
      ville: localisations.ville,
    })
    .from(initiatives)
    .leftJoin(aleas, eq(initiatives.aleaId, aleas.id))
    .leftJoin(localisations, eq(initiatives.localisation, localisations.id))
    .where(isNotNull(initiatives.titre))
    .orderBy(sql`random()`)
    .limit(limit);
}

export const InitiativeService = {
  groupedByTypes,
  groupedByAleas,
  groupedByTerritoires,
  randomInitiatives,
};
