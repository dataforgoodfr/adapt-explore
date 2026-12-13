import { InitiativeService } from "@/services/initiative.service";
import CategoryList from "./category-list";

export default async function InitiativesByTerritoires() {
  const items = await InitiativeService.groupedByTerritoires();
  return <CategoryList title="Par territoire" items={items} />;
}
