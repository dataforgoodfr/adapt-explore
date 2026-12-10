import { Suspense } from "react";
import DiscoverInitiatives from "./components/discover-initiatives";
import Header from "./components/header";
import Hero from "./components/hero";
import InitiativesByAleas from "./components/initiatives-by-aleas";
import InitiativesByTerritoires from "./components/initiatives-by-territoires";
import InitiativesByTypes from "./components/initiatives-by-types";
import SkipLinks from "./components/skip-links";

const fallback = (
  <output className="block text-sm text-gray-600">Chargement…</output>
);

export default function Home() {
  return (
    <>
      <SkipLinks />
      <Header className="absolute inset-x-0 top-0 z-10" />
      <main id="contenu" tabIndex={-1} className="outline-none">
        <Hero />
        <div className="mx-auto grid max-w-6xl gap-10 px-4 py-10 sm:px-6 md:grid-cols-3">
          <Suspense fallback={fallback}>
            <InitiativesByAleas />
          </Suspense>
          <Suspense fallback={fallback}>
            <InitiativesByTerritoires />
          </Suspense>
          <Suspense fallback={fallback}>
            <InitiativesByTypes />
          </Suspense>
        </div>
        <Suspense fallback={null}>
          <DiscoverInitiatives />
        </Suspense>
      </main>
    </>
  );
}
