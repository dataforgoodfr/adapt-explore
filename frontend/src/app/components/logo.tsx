import Image from "next/image";

const sizes = {
  md: { width: 78, height: 34, text: "text-[1.7rem]" },
  lg: { width: 92, height: 40, text: "text-[2rem]" },
};

export default function Logo({ size = "md" }: { size?: keyof typeof sizes }) {
  const { width, height, text } = sizes[size];
  return (
    <a
      href="/"
      aria-label="adapt explore, accueil"
      className="flex items-center gap-1.5 text-white"
    >
      <Image
        src="/img/logo-adapt-white.svg"
        alt=""
        width={width}
        height={height}
        priority
      />
      <span
        aria-hidden="true"
        className={`${text} leading-none font-bold tracking-tight`}
      >
        explore
      </span>
    </a>
  );
}
