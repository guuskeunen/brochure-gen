import { Check, Pipette } from "lucide-react";
import { BRAND_SWATCHES, FONT_PAIRS } from "../lib";
import { Field, Input, Section, Toggle } from "./ui";

export default function DesignPanel({ options, setOptions, listing }) {
  const set = (patch) => setOptions((o) => ({ ...o, ...patch }));
  const isCustom = !BRAND_SWATCHES.some((s) => s.hex === options.brand_color.toLowerCase());

  return (
    <Section step={5} title="Design" subtitle="Brand colour, typography and sections.">
      <div className="mb-2 text-[12.5px] font-medium text-stone-600">Brand colour</div>
      <div className="flex flex-wrap items-center gap-2.5">
        {BRAND_SWATCHES.map((s) => {
          const active = s.hex === options.brand_color.toLowerCase();
          return (
            <button
              key={s.hex}
              type="button"
              title={s.name}
              onClick={() => set({ brand_color: s.hex })}
              className={`flex h-9 w-9 items-center justify-center rounded-full ring-offset-2 transition hover:scale-110 ${
                active ? "ring-2 ring-ink" : ""
              }`}
              style={{ background: s.hex }}
            >
              {active && <Check size={15} className="text-white" strokeWidth={3} />}
            </button>
          );
        })}
        <label
          title="Custom colour"
          className={`relative flex h-9 w-9 cursor-pointer items-center justify-center rounded-full border border-stone-200 ring-offset-2 transition hover:scale-110 ${
            isCustom ? "ring-2 ring-ink" : ""
          }`}
          style={isCustom ? { background: options.brand_color } : {}}
        >
          <Pipette size={15} className={isCustom ? "text-white mix-blend-difference" : "text-stone-500"} />
          <input
            type="color"
            value={options.brand_color}
            onChange={(e) => set({ brand_color: e.target.value })}
            className="absolute inset-0 cursor-pointer opacity-0"
          />
        </label>
        <input
          value={options.brand_color}
          onChange={(e) => set({ brand_color: e.target.value })}
          className="w-24 rounded-lg border border-stone-200 px-2.5 py-1.5 font-mono text-[12px] uppercase outline-none focus:border-stone-400"
          aria-label="Hex colour"
        />
      </div>

      <div className="mt-6 mb-2 text-[12.5px] font-medium text-stone-600">Typography</div>
      <div className="grid grid-cols-3 gap-2">
        {FONT_PAIRS.map((p) => {
          const active = p.display === options.font_name && p.body === options.body_font_name;
          return (
            <button
              key={p.name}
              type="button"
              onClick={() => set({ font_name: p.display, body_font_name: p.body })}
              className={`rounded-2xl border p-3 text-left transition ${
                active ? "border-ink bg-stone-50 shadow-sm" : "border-stone-200 hover:border-stone-300"
              }`}
            >
              <span className="block text-[26px] leading-none" style={{ fontFamily: p.display }}>
                Aa
              </span>
              <span className="mt-2 block text-[12px] font-semibold">{p.name}</span>
              <span className="block truncate text-[10.5px] text-stone-500" style={{ fontFamily: p.body }}>
                {p.display}
              </span>
            </button>
          );
        })}
      </div>

      <Field label="Call to action" className="mt-6">
        <Input value={options.cta_text} onChange={(e) => set({ cta_text: e.target.value })} placeholder="Book your private viewing" />
      </Field>

      <div className="mt-4 divide-y divide-stone-100">
        <Toggle label="Feature the agent" description="Larger photo and name on the cover" checked={options.feature_agent} onChange={(v) => set({ feature_agent: v })} />
        <Toggle label="Location map" description="Styled in your brand colour" checked={options.show_map} onChange={(v) => set({ show_map: v })} />
        {listing?.payment_plan?.length > 0 && (
          <Toggle label="Payment plan" checked={options.show_payment_plan} onChange={(v) => set({ show_payment_plan: v })} />
        )}
        {listing?.floor_plan_url && (
          <Toggle label="Floor plan" checked={options.show_floor_plan} onChange={(v) => set({ show_floor_plan: v })} />
        )}
        <Toggle label="PropDeck credit" description="Small line at the bottom of the last page" checked={options.watermark} onChange={(v) => set({ watermark: v })} />
      </div>
    </Section>
  );
}
