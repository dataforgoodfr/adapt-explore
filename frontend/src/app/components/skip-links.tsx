const links = [
  { href: "#contenu", label: "Aller au contenu" },
  { href: "#menu", label: "Aller au menu" },
  { href: "#recherche", label: "Aller à la recherche" },
  { href: "#pied-de-page", label: "Aller au pied de page" },
];

/** Liens d'évitement : masqués visuellement, visibles au focus clavier. */
export default function SkipLinks() {
  return (
    <nav
      aria-label="Accès rapide"
      className="sr-only focus-within:not-sr-only focus-within:fixed focus-within:inset-x-0 focus-within:top-0 focus-within:z-50 focus-within:bg-white focus-within:p-3 focus-within:shadow"
    >
      <ul className="flex flex-wrap gap-4 text-sm">
        {links.map(({ href, label }) => (
          <li key={href}>
            <a href={href} className="text-adapt-green underline">
              {label}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}
