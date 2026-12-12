import { useEffect, useRef, useState } from "react";
import { LoaderCircle, Maximize2, Minimize2, Sparkles } from "lucide-react";
import { Button } from "./ui";

const PAGE_WIDTH = 794;
const PAGE_HEIGHT = 1123;
const PREVIEW_STYLE = `<style>
  html, body { background: transparent !important; }
  body { padding: 4px 0 8px; }
  .page { margin: 0 auto 40px; border-radius: 3px;
    box-shadow: 0 1px 2px rgba(0,0,0,.05), 0 30px 60px -20px rgba(20,22,26,.35); }
  a { pointer-events: none; }
</style>`;

export default function Preview({ html, loading, onDemo }) {
  const wrapRef = useRef(null);
  const frameRef = useRef(null);
  const [size, setSize] = useState({ width: 800, height: 900 });
  const [fit, setFit] = useState("page"); // "page": whole page visible, "width": read details
  const [contentHeight, setContentHeight] = useState(PAGE_HEIGHT);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    const ro = new ResizeObserver(([entry]) =>
      setSize({ width: entry.contentRect.width, height: entry.contentRect.height })
    );
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const widthScale = Math.min(1, (size.width - 80) / PAGE_WIDTH);
  const scale = fit === "page" ? Math.min(widthScale, (size.height - 110) / PAGE_HEIGHT) : widthScale;
  const srcDoc = html ? html.replace("</head>", `${PREVIEW_STYLE}</head>`) : "";
  const pages = (html?.match(/<section class="page/g) || []).length;

  const measure = () => {
    const doc = frameRef.current?.contentDocument;
    if (doc?.body) setContentHeight(doc.documentElement.scrollHeight);
  };

  return (
    <div ref={wrapRef} className="relative h-full overflow-y-auto bg-canvas">
      {!html && !loading && <EmptyState onDemo={onDemo} />}
      {!html && loading && (
        <div className="mx-auto mt-10 rounded-sm shimmer" style={{ width: PAGE_WIDTH * scale, height: PAGE_HEIGHT * scale }} />
      )}

      {html && (
        <>
          <div className="sticky top-0 z-10 flex justify-center gap-2 pt-5 pb-3">
            <span className="inline-flex items-center gap-2 rounded-full bg-white/85 px-3.5 py-1.5 text-[11.5px] font-medium text-stone-600 shadow-sm backdrop-blur">
              {loading ? (
                <>
                  <LoaderCircle size={12} className="animate-spin" /> Updating preview
                </>
              ) : (
                <>
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" /> A4 · {pages} pages · print ready
                </>
              )}
            </span>
            <button
              type="button"
              onClick={() => setFit((f) => (f === "page" ? "width" : "page"))}
              title={fit === "page" ? "Zoom to width" : "Fit whole page"}
              className="inline-flex h-[30px] w-[30px] items-center justify-center rounded-full bg-white/85 text-stone-600 shadow-sm backdrop-blur hover:text-ink"
            >
              {fit === "page" ? <Maximize2 size={13} /> : <Minimize2 size={13} />}
            </button>
          </div>
          <div className="mx-auto pb-10" style={{ width: PAGE_WIDTH * scale, height: contentHeight * scale }}>
            <iframe
              ref={frameRef}
              title="Brochure preview"
              srcDoc={srcDoc}
              onLoad={() => {
                measure();
                // web fonts can change the height once they arrive
                frameRef.current?.contentDocument?.fonts?.ready.then(measure);
              }}
              className={`origin-top-left border-0 transition-opacity duration-300 ${loading ? "opacity-80" : ""}`}
              style={{ width: PAGE_WIDTH, height: contentHeight, transform: `scale(${scale})` }}
            />
          </div>
        </>
      )}
    </div>
  );
}

function EmptyState({ onDemo }) {
  const steps = [
    ["Paste a link", "Bayut, Reelly or any listing page"],
    ["Make it yours", "Your photo, logo, colour and fonts"],
    ["Download", "A print-ready A4 PDF in seconds"],
  ];
  return (
    <div className="flex min-h-full items-center justify-center p-10">
      <div className="rise max-w-xl text-center">
        <div className="mx-auto mb-8 flex w-fit -space-x-10">
          {[-8, 0, 8].map((r, i) => (
            <div
              key={r}
              className="h-44 w-32 rounded-md border border-white/60 bg-white shadow-xl shadow-stone-900/10"
              style={{ transform: `rotate(${r}deg) translateY(${i === 1 ? -10 : 0}px)`, zIndex: i === 1 ? 2 : 1 }}
            >
              <div className="h-24 rounded-t-md bg-gradient-to-br from-stone-300 to-stone-200" />
              <div className="space-y-1.5 p-2.5">
                <div className="h-1.5 w-10 rounded bg-gold/70" />
                <div className="h-2.5 w-20 rounded bg-stone-800/80" />
                <div className="h-1.5 w-16 rounded bg-stone-200" />
              </div>
            </div>
          ))}
        </div>
        <h1 className="font-display text-[40px] leading-[1.1] tracking-tight text-ink">
          From listing link to <em className="text-[#9a7a3c]">luxury brochure</em> in seconds.
        </h1>
        <div className="mt-8 grid grid-cols-3 gap-3 text-left">
          {steps.map(([title, text], i) => (
            <div key={title} className="rounded-2xl bg-white/70 p-4 backdrop-blur">
              <div className="font-display text-[22px] text-[#9a7a3c]">0{i + 1}</div>
              <div className="mt-1 text-[13.5px] font-semibold">{title}</div>
              <div className="text-[12px] text-stone-500">{text}</div>
            </div>
          ))}
        </div>
        <Button size="lg" variant="primary" icon={Sparkles} className="mt-8" onClick={onDemo}>
          Try the demo listing
        </Button>
      </div>
    </div>
  );
}
