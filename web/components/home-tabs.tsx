"use client";

import { useState } from "react";

import { SearchTab } from "@/components/search-tab";
import { SimilarTab } from "@/components/similar-tab";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

export function HomeTabs() {
  const [tab, setTab] = useState("search");
  const [statement, setStatement] = useState("");

  function openSimilar(text: string) {
    setStatement(text);
    setTab("similar");
  }

  // forceMount keeps both tabs alive, so switching doesn't lose results
  return (
    <Tabs value={tab} onValueChange={setTab} className="gap-6">
      <TabsList>
        <TabsTrigger value="search">Search my solutions</TabsTrigger>
        <TabsTrigger value="similar">Find similar problems</TabsTrigger>
      </TabsList>
      <TabsContent value="search" forceMount className="data-[state=inactive]:hidden">
        <SearchTab onFullProblem={openSimilar} />
      </TabsContent>
      <TabsContent value="similar" forceMount className="data-[state=inactive]:hidden">
        <SimilarTab statement={statement} onStatementChange={setStatement} />
      </TabsContent>
    </Tabs>
  );
}
