import { connection } from "next/server";
import { InitiativeService } from "@/services/initiative.service";
import CategoryList from "./category-list";

export default async function InitiativesByAleas() {
  await connection();
  const items = await InitiativeService.groupedByAleas();
  return <CategoryList title="Par aléa" items={items} />;
}
