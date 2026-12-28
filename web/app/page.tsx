import { HomeTabs } from "@/components/home-tabs";
import { ThemeToggle } from "@/components/theme-toggle";

export default function Home() {
  return (
    <main className="mx-auto w-full max-w-3xl space-y-6 px-4 py-10">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">My DSA Memory</h1>
        <ThemeToggle />
      </header>
      <HomeTabs />
    </main>
  );
}
