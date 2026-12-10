import { InitiativeService } from "@/services/initiative.service";
import CategoryList from "./category-list";

export default async function InitiativesByTypes() {
  const items = await InitiativeService.groupedByTypes();
  return <CategoryList title="Par type d'initiative" items={items} />;
}
