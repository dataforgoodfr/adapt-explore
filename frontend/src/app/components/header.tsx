import Logo from "./logo";

const navItems = [
  { label: "Initiatives", href: "/initiatives" },
  { label: "Carte", href: "/carte" },
  { label: "Proposer une initiative", href: "/proposer" },
];

export default function Header({ className = "" }: { className?: string }) {
  return (
    <header className={className}>
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 pt-4 sm:px-6">
        <Logo />
        <nav id="menu" aria-label="Menu principal" tabIndex={-1}>
          <ul className="flex flex-wrap gap-3">
            {navItems.map(({ label, href }) => (
              <li key={href}>
                <a
                  href={href}
                  className="block rounded-full bg-white px-4 py-1.5 text-xs text-black hover:bg-gray-100"
                >
                  {label}
                </a>
              </li>
            ))}
          </ul>
        </nav>
      </div>
    </header>
  );
}
