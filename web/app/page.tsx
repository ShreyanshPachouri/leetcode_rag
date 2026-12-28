import { SearchTab } from "@/components/search-tab";

export default function Home() {
  return (
    <main className="mx-auto w-full max-w-3xl space-y-6 px-4 py-10">
      <h1 className="text-2xl font-semibold">My DSA Memory</h1>
      <SearchTab />
    </main>
  );
}
