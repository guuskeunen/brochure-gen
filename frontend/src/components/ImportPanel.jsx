import { useState } from "react";
import { ArrowRight, FilePlus2, Link2, Sparkles } from "lucide-react";
import { Button, Input, Section } from "./ui";

export default function ImportPanel({ config, busy, onImport, onDemo, onBlank }) {
  const [url, setUrl] = useState("");
  const sources = config?.sources || {};

  const submit = (e) => {
    e.preventDefault();
    if (url.trim()) onImport(url.trim());
  };

  return (
    <Section step={1} title="Import a listing" subtitle="Paste a link. We'll pull photos, specs and location.">
      <form onSubmit={submit} className="flex gap-2">
        <div className="flex-1">
          <Input
            icon={Link2}
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://www.bayut.com/property/details-…"
            aria-label="Listing link"
          />
        </div>
        <Button type="submit" icon={ArrowRight} loading={busy === "import"} disabled={!url.trim() || !!busy}>
          Import
        </Button>
      </form>

      <div className="mt-3 flex flex-wrap items-center gap-1.5">
        {Object.entries(sources).map(([name, ready]) => (
          <span
            key={name}
            title={ready ? "Ready" : "Add an API key in .env to enable"}
            className="inline-flex items-center gap-1.5 rounded-full border border-stone-200 px-2.5 py-1 text-[11.5px] text-stone-600"
          >
            <span className={`h-1.5 w-1.5 rounded-full ${ready ? "bg-emerald-500" : "bg-stone-300"}`} />
            {name === "Web page" ? "Any website" : name}
          </span>
        ))}
      </div>

      <div className="mt-5 grid grid-cols-2 gap-2">
        <button
          type="button"
          disabled={!!busy}
          onClick={onDemo}
          className="group flex items-center gap-3 rounded-2xl border border-gold/40 bg-gold-soft/60 p-3 text-left transition hover:border-gold hover:bg-gold-soft disabled:opacity-50"
        >
          <span className="flex h-9 w-9 flex-none items-center justify-center rounded-xl bg-white text-[#9a7a3c] shadow-sm">
            <Sparkles size={17} />
          </span>
          <span>
            <span className="block text-[13px] font-semibold">Demo listing</span>
            <span className="block text-[11.5px] text-stone-500">Palm Jumeirah villa</span>
          </span>
        </button>
        <button
          type="button"
          disabled={!!busy}
          onClick={onBlank}
          className="flex items-center gap-3 rounded-2xl border border-stone-200 p-3 text-left transition hover:border-stone-300 hover:bg-stone-50 disabled:opacity-50"
        >
          <span className="flex h-9 w-9 flex-none items-center justify-center rounded-xl bg-stone-100 text-stone-600">
            <FilePlus2 size={17} />
          </span>
          <span>
            <span className="block text-[13px] font-semibold">Start blank</span>
            <span className="block text-[11.5px] text-stone-500">Enter details by hand</span>
          </span>
        </button>
      </div>
    </Section>
  );
}
