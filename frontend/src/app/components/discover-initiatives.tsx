import { connection } from "next/server";
import { InitiativeService } from "@/services/initiative.service";
import InitiativeCard from "./initiative-card";

export default async function DiscoverInitiatives() {
  await connection();
  const items = await InitiativeService.randomInitiatives(3);
  if (items.length === 0) return null;
  return (
    <section aria-labelledby="a-decouvrir" className="bg-adapt-lime">
      <div className="mx-auto max-w-6xl px-4 pt-12 pb-4 sm:px-6">
        <h2 id="a-decouvrir" className="mb-8 text-xl text-adapt-green">
          À découvrir
        </h2>
        <ul className="grid gap-8 md:grid-cols-3">
          {items.map((initiative) => (
            <li key={initiative.id}>
              <InitiativeCard initiative={initiative} />
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
