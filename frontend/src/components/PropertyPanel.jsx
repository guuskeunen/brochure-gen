import { useState } from "react";
import { Plus, WandSparkles, X } from "lucide-react";
import { Button, Field, Input, Section, Textarea } from "./ui";

export default function PropertyPanel({ listing, setListing, tagline, setTagline, config, busy, onPolish }) {
  const [newFeature, setNewFeature] = useState("");
  const set = (key) => (e) => setListing((l) => ({ ...l, [key]: e.target.value }));
  const setDetail = (key) => (e) =>
    setListing((l) => ({ ...l, details: { ...l.details, [key]: e.target.value || null } }));
  const setLocationName = (e) =>
    setListing((l) => ({ ...l, location: { ...l.location, name: e.target.value } }));

  const addFeature = (e) => {
    e.preventDefault();
    const value = newFeature.trim();
    if (!value) return;
    setListing((l) => ({ ...l, features: [...l.features, value] }));
    setNewFeature("");
  };
  const removeFeature = (i) =>
    setListing((l) => ({ ...l, features: l.features.filter((_, idx) => idx !== i) }));

  return (
    <Section
      step={2}
      title="Property"
      subtitle="Everything is editable. The preview updates live."
      action={
        <Button
          size="sm"
          variant="gold"
          icon={WandSparkles}
          loading={busy === "polish"}
          disabled={!!busy}
          onClick={onPolish}
          title={config?.ai_copy ? `Rewrite with ${config.ai_model}` : "Tidy the copy (add OPENAI_API_KEY for AI)"}
        >
          {config?.ai_copy ? "Polish with AI" : "Tidy copy"}
        </Button>
      }
    >
      <div className="grid grid-cols-2 gap-3.5">
        <Field label="Headline" className="col-span-2">
          <Input value={listing.title} onChange={set("title")} placeholder="Contemporary beachfront villa" />
        </Field>
        <Field label="Tagline" hint="above the headline" className="col-span-2">
          <Input value={tagline ?? ""} onChange={(e) => setTagline(e.target.value)} placeholder="Palm Jumeirah, Dubai" />
        </Field>
        <Field label="Price">
          <Input value={listing.price} onChange={set("price")} placeholder="AED 18,500,000" />
        </Field>
        <Field label="Property type">
          <Input value={listing.details.property_type || ""} onChange={setDetail("property_type")} placeholder="Villa" />
        </Field>
        <Field label="Bedrooms">
          <Input value={listing.details.bedrooms || ""} onChange={setDetail("bedrooms")} placeholder="5" />
        </Field>
        <Field label="Bathrooms">
          <Input value={listing.details.bathrooms || ""} onChange={setDetail("bathrooms")} placeholder="6" />
        </Field>
        <Field label="Size">
          <Input value={listing.details.area || ""} onChange={setDetail("area")} placeholder="7,200 sqft" />
        </Field>
        <Field label="Handover">
          <Input value={listing.details.completion_date || ""} onChange={setDetail("completion_date")} placeholder="Ready / Q4 2027" />
        </Field>
        <Field label="Location" className="col-span-2">
          <Input value={listing.location.name || ""} onChange={setLocationName} placeholder="Frond G, Palm Jumeirah, Dubai" />
        </Field>
        <Field label="Description" hint={`${listing.description.length} chars`} className="col-span-2">
          <Textarea value={listing.description} onChange={set("description")} rows={4} />
        </Field>
      </div>

      <div className="mt-5">
        <div className="mb-2 text-[12.5px] font-medium text-stone-600">Amenities</div>
        <div className="flex flex-wrap gap-1.5">
          {listing.features.map((f, i) => (
            <span
              key={`${f}-${i}`}
              className="group inline-flex items-center gap-1 rounded-full bg-stone-100 py-1 pr-1.5 pl-3 text-[12.5px] text-stone-700"
            >
              {f}
              <button
                type="button"
                onClick={() => removeFeature(i)}
                className="rounded-full p-0.5 text-stone-400 hover:bg-white hover:text-ink"
                aria-label={`Remove ${f}`}
              >
                <X size={12} />
              </button>
            </span>
          ))}
          <form onSubmit={addFeature} className="inline-flex items-center rounded-full border border-dashed border-stone-300 pl-3">
            <input
              value={newFeature}
              onChange={(e) => setNewFeature(e.target.value)}
              placeholder="Add amenity"
              className="w-24 bg-transparent py-1 text-[12.5px] outline-none placeholder:text-stone-400"
            />
            <button type="submit" className="p-1.5 text-stone-500 hover:text-ink" aria-label="Add amenity">
              <Plus size={13} />
            </button>
          </form>
        </div>
        <p className="mt-2 text-[11.5px] text-stone-400">The 8 most compelling ones make it onto the brochure.</p>
      </div>
    </Section>
  );
}
