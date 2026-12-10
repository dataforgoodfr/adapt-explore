import { useId } from "react";
import type { CategoryCount } from "@/services/initiative.service";
import ArrowRightIcon from "../icons/arrow-right.icon";

export default function CategoryList({
  title,
  items,
}: {
  title: string;
  items: CategoryCount[];
}) {
  const headingId = useId();
  return (
    <section aria-labelledby={headingId}>
      <h2 id={headingId} className="mb-4 text-xl">
        {title}
      </h2>
      <ul>
        {items.map(({ label, count }) => (
          <li key={label}>
            <a
              href="/initiatives"
              className="flex items-center justify-between gap-4 border-b border-gray-300 py-2.5 text-sm text-black hover:text-adapt-green"
            >
              <span>{label}</span>
              <span className="flex shrink-0 items-center gap-3">
                <span aria-hidden="true">{count}</span>
                <span className="sr-only">
                  , {count} initiative{count > 1 ? "s" : ""}
                </span>
                <ArrowRightIcon />
              </span>
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
}
