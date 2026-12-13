import Logo from "./logo";

const ADAPT = "https://www.adapt-project.org";

const explorer = [
  "Rechercher",
  "Initiatives",
  "Carte",
  "Proposer une initiative",
];

const association = [
  { label: "Le site d’adapt", href: `${ADAPT}/` },
  { label: "Nous soutenir", href: `${ADAPT}/nous-soutenir/` },
  { label: "Newsletter", href: `${ADAPT}/publications/newsletter/` },
];

const linkClass = "hover:underline underline-offset-4";

export default function Footer() {
  return (
    <footer
      id="pied-de-page"
      tabIndex={-1}
      className="bg-adapt-green bg-size-[1000px] bg-position-[0_-300px] bg-repeat-x pt-70 pb-12 text-white"
      style={{ backgroundImage: "url(/img/footer-pattern.svg)" }}
    >
      <div className="mx-auto max-w-6xl px-4 sm:px-6">
        <div className="grid gap-10 md:grid-cols-[2fr_1fr_1fr]">
          <div>
            <Logo size="lg" />
            <p className="mt-5 max-w-xs text-sm">
              Un projet de l’association adapt, réalisé avec les bénévoles de
              Data For Good.
            </p>
          </div>
          <nav aria-label="Explorer">
            <h2 className="mb-4 text-sm font-bold">Explorer</h2>
            <ul className="space-y-3 text-sm">
              {explorer.map((label) => (
                <li key={label}>
                  <a href="/" className={linkClass}>
                    {label}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
          <nav aria-label="L’association">
            <h2 className="mb-4 text-sm font-bold">L’association</h2>
            <ul className="space-y-3 text-sm">
              {association.map(({ label, href }) => (
                <li key={label}>
                  <a
                    href={href}
                    target="_blank"
                    rel="noreferrer"
                    className={linkClass}
                  >
                    {label}
                    <span className="sr-only"> (nouvelle fenêtre)</span>
                  </a>
                </li>
              ))}
            </ul>
          </nav>
        </div>
        <a
          href={`${ADAPT}/mentions-legales/`}
          target="_blank"
          rel="noreferrer"
          className={`mt-16 inline-block text-sm ${linkClass}`}
        >
          Mentions légales
          <span className="sr-only"> (nouvelle fenêtre)</span>
        </a>
      </div>
    </footer>
  );
}
