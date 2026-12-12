import { useRef } from "react";
import { Check, ImagePlus, Star } from "lucide-react";
import { fileToDataUrl } from "../lib";
import { Section } from "./ui";

export default function PhotosPanel({ photos, setPhotos, hero, setHero }) {
  const inputRef = useRef(null);
  const included = photos.filter((p) => p.included).length;

  const toggle = (src) =>
    setPhotos((list) => list.map((p) => (p.src === src ? { ...p, included: !p.included } : p)));

  const addFiles = async (files) => {
    const urls = await Promise.all([...files].filter((f) => f.type.startsWith("image/")).map((f) => fileToDataUrl(f)));
    setPhotos((list) => [...list, ...urls.map((src) => ({ src, included: true }))]);
  };

  return (
    <Section
      step={3}
      title="Photos"
      subtitle={`${included} selected · ${hero ? "cover chosen by you" : "cover auto-picked for impact"}`}
      action={
        hero && (
          <button type="button" onClick={() => setHero(null)} className="text-[12px] text-stone-500 underline-offset-2 hover:text-ink hover:underline">
            Auto cover
          </button>
        )
      }
    >
      <div
        className="grid grid-cols-3 gap-2"
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          addFiles(e.dataTransfer.files);
        }}
      >
        {photos.map((p) => {
          const isHero = hero === p.src;
          return (
            <div
              key={p.src}
              className={`group relative aspect-[4/3] overflow-hidden rounded-xl bg-stone-100 ring-offset-2 transition ${
                isHero ? "ring-2 ring-gold" : ""
              }`}
            >
              <img
                src={p.src}
                alt=""
                loading="lazy"
                onClick={() => toggle(p.src)}
                className={`h-full w-full cursor-pointer object-cover transition duration-300 group-hover:scale-[1.04] ${
                  p.included ? "" : "opacity-35 grayscale"
                }`}
              />
              <button
                type="button"
                title={isHero ? "Cover photo" : "Use as cover"}
                onClick={() => {
                  setHero(isHero ? null : p.src);
                  if (!p.included) toggle(p.src);
                }}
                className={`absolute top-1.5 left-1.5 flex h-7 w-7 items-center justify-center rounded-full backdrop-blur transition ${
                  isHero ? "bg-gold text-ink" : "bg-black/35 text-white opacity-0 group-hover:opacity-100"
                }`}
              >
                <Star size={13} fill={isHero ? "currentColor" : "none"} />
              </button>
              <button
                type="button"
                title={p.included ? "Exclude" : "Include"}
                onClick={() => toggle(p.src)}
                className={`absolute top-1.5 right-1.5 flex h-6 w-6 items-center justify-center rounded-full border transition ${
                  p.included ? "border-white bg-ink text-white" : "border-white/80 bg-black/20 text-transparent"
                }`}
              >
                <Check size={12} strokeWidth={3} />
              </button>
              {isHero && (
                <span className="absolute bottom-1.5 left-1.5 rounded-full bg-white/90 px-2 py-0.5 text-[10px] font-semibold tracking-wider uppercase">
                  Cover
                </span>
              )}
            </div>
          );
        })}
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          className="flex aspect-[4/3] flex-col items-center justify-center gap-1 rounded-xl border border-dashed border-stone-300 text-[11.5px] text-stone-500 transition hover:border-stone-400 hover:bg-stone-50 hover:text-ink"
        >
          <ImagePlus size={18} />
          Add photos
        </button>
      </div>
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        multiple
        className="hidden"
        onChange={(e) => {
          addFiles(e.target.files);
          e.target.value = "";
        }}
      />
    </Section>
  );
}
