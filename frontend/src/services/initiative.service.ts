import { asc, desc, eq, isNotNull, sql } from "drizzle-orm";
import { cacheLife } from "next/cache";
import { db } from "@/db/client";
import {
  aleas,
  aleasInitiatives,
  initiatives,
  regions,
  regionsInitiatives,
  villes,
  villesInitiatives,
} from "@/db/schema";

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
    .innerJoin(aleasInitiatives, eq(aleasInitiatives.aleaId, aleas.id))
    .groupBy(aleas.nom)
    .orderBy(desc(count), asc(aleas.nom));
}

async function groupedByTerritoires(): Promise<CategoryCount[]> {
  "use cache";
  cacheLife("seconds");
  const label = sql<string>`coalesce(${regions.nom}, 'France entière')`;
  return await db
    .select({ label, count })
    .from(initiatives)
    .leftJoin(
      regionsInitiatives,
      eq(regionsInitiatives.initiativeId, initiatives.id),
    )
    .leftJoin(regions, eq(regions.id, regionsInitiatives.regionId))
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
      ville: villes.nom,
    })
    .from(initiatives)
    .leftJoin(aleasInitiatives, eq(aleasInitiatives.aleaId, initiatives.id))
    .leftJoin(
      villesInitiatives,
      eq(villesInitiatives.initiativeId, initiatives.id),
    )
    .leftJoin(aleas, eq(aleas.id, aleasInitiatives.aleaId))
    .leftJoin(villes, eq(villes.id, villesInitiatives.villeId))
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
