import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { CircleAlert, Download, WandSparkles, X } from "lucide-react";
import { api } from "./api";
import { FONT_PAIRS_CSS, usePersistentState } from "./lib";
import { Button } from "./components/ui";
import ImportPanel from "./components/ImportPanel";
import PropertyPanel from "./components/PropertyPanel";
import PhotosPanel from "./components/PhotosPanel";
import AgentPanel from "./components/AgentPanel";
import DesignPanel from "./components/DesignPanel";
import Preview from "./components/Preview";

const EMPTY_CONTACT = {
  name: "",
  phone: "",
  whatsapp_link: "",
  email: "",
  headshot: "",
  agency_name: "",
  agency_logo: "",
  agency_website: "",
};

const DEFAULT_OPTIONS = {
  brand_color: "#1f3a5f",
  font_name: "Playfair Display",
  body_font_name: "Inter",
  cta_text: "Book your private viewing",
  feature_agent: false,
  show_map: true,
  show_floor_plan: true,
  show_payment_plan: true,
  watermark: true,
};

const BLANK_LISTING = {
  source: "manual",
  title: "",
  price: "",
  location: { name: "", coordinates: null },
  description: "",
  features: [],
  image_urls: [],
  floor_plan_url: null,
  details: {},
  distances: [],
  payment_plan: [],
  listed_contact: null,
};

export default function App() {
  const [config, setConfig] = useState(null);
  const [listing, setListing] = useState(null);
  const [photos, setPhotos] = useState([]);
  const [hero, setHero] = useState(null);
  const [tagline, setTagline] = useState(null);
  const [contact, setContact] = usePersistentState("propdeck.contact", EMPTY_CONTACT);
  const [options, setOptions] = usePersistentState("propdeck.design", DEFAULT_OPTIONS);
  const [busy, setBusy] = useState(null); // "import" | "polish" | "pdf"
  const [error, setError] = useState("");
  const [previewHtml, setPreviewHtml] = useState("");
  const [previewLoading, setPreviewLoading] = useState(false);
  const panelRef = useRef(null);

  useEffect(() => {
    api.config().then(setConfig).catch(() => setError("Can't reach the API. Is the server running on :8000?"));
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = FONT_PAIRS_CSS;
    document.head.appendChild(link);
  }, []);

  useEffect(() => {
    if (!error) return;
    const t = setTimeout(() => setError(""), 7000);
    return () => clearTimeout(t);
  }, [error]);

  const payload = useMemo(() => {
    if (!listing) return null;
    return {
      listing: { ...listing, image_urls: photos.filter((p) => p.included).map((p) => p.src) },
      contact,
      options: { ...options, hero_image_url: hero, tagline },
    };
  }, [listing, photos, contact, options, hero, tagline]);

  // Live preview: re-render shortly after the user stops typing.
  useEffect(() => {
    if (!payload) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      setPreviewLoading(true);
      try {
        setPreviewHtml(await api.preview(payload, controller.signal));
      } catch (e) {
        if (e.name !== "AbortError") setError(e.message);
      } finally {
        if (!controller.signal.aborted) setPreviewLoading(false);
      }
    }, 450);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [payload]);

  const polish = useCallback(async (base) => {
    setBusy("polish");
    try {
      const copy = await api.enhance(base);
      setListing((l) => ({ ...l, title: copy.title, description: copy.description || l.description }));
      setTagline(copy.tagline);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(null);
    }
  }, []);

  const loadListing = useCallback(
    async (next) => {
      setListing(next);
      setPhotos(next.image_urls.map((src) => ({ src, included: true })));
      setHero(null);
      setTagline(null);
      panelRef.current?.scrollTo({ top: 0, behavior: "smooth" });
      if (next.title) await polish(next);
    },
    [polish]
  );

  const run = async (kind, fn) => {
    setBusy(kind);
    setError("");
    try {
      const result = await fn();
      setBusy(null);
      if (result) await loadListing(result);
    } catch (e) {
      setError(e.message);
      setBusy(null);
    }
  };

  const downloadPdf = async () => {
    setBusy("pdf");
    try {
      const blob = await api.pdf(payload);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${(listing.title || "brochure").toLowerCase().replace(/[^a-z0-9]+/g, "-")}.pdf`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 5000);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(null);
    }
  };

  return (
    <div className="flex h-full flex-col">
      <header className="z-20 flex h-16 flex-none items-center gap-4 border-b border-stone-200/80 bg-white px-6">
        <div className="flex items-center gap-2.5">
          <img src="/favicon.svg" alt="" className="h-8 w-8" />
          <span className="font-display text-[21px] tracking-tight">PropDeck</span>
          <span className="ml-1 hidden rounded-full bg-stone-100 px-2 py-0.5 text-[10.5px] font-semibold tracking-wider text-stone-500 uppercase sm:inline">
            Brochure studio
          </span>
        </div>
        <div className="flex-1" />
        {config && (
          <span
            className="hidden items-center gap-1.5 text-[12px] text-stone-500 md:inline-flex"
            title={config.ai_copy ? "AI copywriting is on" : "Add OPENAI_API_KEY to .env for AI copywriting"}
          >
            <WandSparkles size={13} className={config.ai_copy ? "text-[#9a7a3c]" : "text-stone-300"} />
            {config.ai_copy ? `AI copy · ${config.ai_model}` : "AI copy off"}
          </span>
        )}
        <Button icon={Download} onClick={downloadPdf} loading={busy === "pdf"} disabled={!listing || !!busy}>
          {busy === "pdf" ? "Rendering PDF…" : "Download PDF"}
        </Button>
      </header>

      <div className="flex min-h-0 flex-1">
        <aside ref={panelRef} className="scroll-quiet w-[460px] flex-none overflow-y-auto border-r border-stone-200/80 bg-white">
          <ImportPanel
            config={config}
            busy={busy}
            onImport={(url) => run("import", () => api.extract(url))}
            onDemo={() => run("import", api.demo)}
            onBlank={() => run("import", async () => BLANK_LISTING)}
          />
          {listing && (
            <>
              <PropertyPanel
                listing={listing}
                setListing={setListing}
                tagline={tagline}
                setTagline={setTagline}
                config={config}
                busy={busy}
                onPolish={() => polish(listing)}
              />
              <PhotosPanel photos={photos} setPhotos={setPhotos} hero={hero} setHero={setHero} />
            </>
          )}
          <AgentPanel contact={contact} setContact={setContact} listedContact={listing?.listed_contact} />
          <DesignPanel options={options} setOptions={setOptions} listing={listing} />
        </aside>

        <main className="min-w-0 flex-1">
          <Preview html={previewHtml} loading={previewLoading || busy === "import"} onDemo={() => run("import", api.demo)} />
        </main>
      </div>

      {error && (
        <div className="rise fixed bottom-6 left-6 z-50 flex max-w-md items-start gap-3 rounded-2xl bg-ink px-4 py-3 text-[13px] text-white shadow-2xl">
          <CircleAlert size={17} className="mt-0.5 flex-none text-red-300" />
          <span className="flex-1 leading-snug">{error}</span>
          <button type="button" onClick={() => setError("")} className="text-white/60 hover:text-white" aria-label="Dismiss">
            <X size={15} />
          </button>
        </div>
      )}
    </div>
  );
}
