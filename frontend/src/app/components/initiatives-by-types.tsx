import { connection } from "next/server";
import { InitiativeService } from "@/services/initiative.service";
import CategoryList from "./category-list";

export default async function InitiativesByTypes() {
  await connection();
  const items = await InitiativeService.groupedByTypes();
  return <CategoryList title="Par type d'initiative" items={items} />;
}
