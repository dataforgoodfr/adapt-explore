import Image from "next/image";
import SearchIcon from "../icons/search.icon";

export default function Hero() {
  return (
    <>
      <section
        aria-labelledby="titre-page"
        className="relative overflow-hidden text-white"
      >
        <Image
          src="/img/hero.jpg"
          alt=""
          fill
          priority
          sizes="100vw"
          className="-z-10 object-cover"
        />
        {/* Dégradé repris d'adapt-project.org : sombre à gauche (lisibilité du texte), transparent à droite */}
        <div className="absolute inset-0 -z-10 bg-linear-to-r from-black/85 via-black/45 via-50% to-black/10" />
        <div className="mx-auto max-w-6xl px-4 pt-36 pb-9 sm:px-6">
          <h1
            id="titre-page"
            className="max-w-md text-4xl leading-tight font-semibold sm:text-5xl"
          >
            Ce qui se fait déjà pour s’adapter au changement climatique
          </h1>
          <p className="mt-6 max-w-sm text-xl">
            Des initiatives recensées par adapt et ses bénévoles.
          </p>
          <search id="recherche" tabIndex={-1} className="mt-10 block max-w-md">
            <form action="/initiatives" className="flex flex-wrap gap-1">
              <div className="flex flex-1 items-center gap-2 rounded bg-white px-3 py-2.5 text-gray-600 focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-adapt-lime">
                <SearchIcon className="shrink-0" />
                <label htmlFor="recherche-q" className="sr-only">
                  Rechercher une initiative
                </label>
                <input
                  id="recherche-q"
                  type="search"
                  name="q"
                  placeholder="Une ville, un mot, un porteur…"
                  className="w-full min-w-0 text-sm text-black outline-none placeholder:text-gray-600"
                />
              </div>
              <button
                type="submit"
                className="cursor-pointer rounded bg-adapt-lime px-8 py-2.5 text-sm text-adapt-green hover:brightness-95"
              >
                Rechercher
              </button>
            </form>
          </search>
        </div>
      </section>
      <p className="mx-auto max-w-6xl px-4 pt-1 text-right text-xs text-gray-600 sm:px-6">
        Photo : Mercedes Matzm, Pexels ©
      </p>
    </>
  );
}
