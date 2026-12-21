import { connection } from "next/server";
import { InitiativeService } from "@/services/initiative.service";
import CategoryList from "./category-list";

export default async function InitiativesByTerritoires() {
  await connection();
  const items = await InitiativeService.groupedByTerritoires();
  return <CategoryList title="Par territoire" items={items} />;
}
