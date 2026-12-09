import type { InitiativeSummary } from "@/services/initiative.service";

export default function InitiativeCard({
  initiative,
}: {
  initiative: InitiativeSummary;
}) {
  const { titre, description, alea, typeInitiative, nomPorteur, ville } =
    initiative;
  const meta = [typeInitiative, nomPorteur, ville].filter(Boolean);
  return (
    <a href="/initiatives" className="group block">
      <h3 className="text-lg leading-snug font-semibold text-adapt-green group-hover:underline">
        {titre}
      </h3>
      {description && (
        <p className="mt-1 line-clamp-2 text-sm text-black">{description}</p>
      )}
      {alea && <p className="mt-1 text-xs text-adapt-green">{alea}</p>}
      {meta.length > 0 && (
        <p className="mt-1 flex flex-wrap gap-x-3 text-xs text-gray-600">
          {meta.map((item) => (
            <span key={item}>{item}</span>
          ))}
        </p>
      )}
    </a>
  );
}
