import { useRef, useState } from "react";
import { ChevronDown, ImagePlus, LoaderCircle, X } from "lucide-react";

export function Section({ step, title, subtitle, action, children, defaultOpen = true }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <section className="rise border-b border-stone-200/70 last:border-b-0">
      <header className="flex items-center gap-3 px-6 pt-6 pb-4">
        <button
          type="button"
          onClick={() => setOpen((o) => !o)}
          className="group flex flex-1 items-center gap-3 text-left"
        >
          <span className="flex h-7 w-7 flex-none items-center justify-center rounded-full bg-ink text-[11px] font-semibold text-white">
            {step}
          </span>
          <span className="flex-1">
            <span className="block text-[15px] font-semibold tracking-tight">{title}</span>
            {subtitle && <span className="block text-[12.5px] text-stone-500">{subtitle}</span>}
          </span>
          <ChevronDown
            size={16}
            className={`text-stone-400 transition-transform group-hover:text-stone-700 ${open ? "" : "-rotate-90"}`}
          />
        </button>
        {action}
      </header>
      {open && <div className="px-6 pb-7">{children}</div>}
    </section>
  );
}

export function Field({ label, hint, children, className = "" }) {
  return (
    <label className={`block ${className}`}>
      <span className="mb-1.5 flex items-baseline justify-between text-[12.5px] font-medium text-stone-600">
        {label}
        {hint && <span className="text-[11px] font-normal text-stone-400">{hint}</span>}
      </span>
      {children}
    </label>
  );
}

const inputClass =
  "w-full rounded-xl border border-stone-200 bg-stone-50/60 px-3.5 py-2.5 text-[14px] text-ink placeholder:text-stone-400 outline-none transition focus:border-stone-400 focus:bg-white focus:ring-4 focus:ring-stone-900/5";

export function Input({ icon: Icon, className = "", ...props }) {
  if (!Icon) return <input className={`${inputClass} ${className}`} {...props} />;
  return (
    <div className="relative">
      <Icon size={16} className="pointer-events-none absolute top-1/2 left-3.5 -translate-y-1/2 text-stone-400" />
      <input className={`${inputClass} pl-10 ${className}`} {...props} />
    </div>
  );
}

export function Textarea({ className = "", ...props }) {
  return <textarea className={`${inputClass} min-h-28 resize-y leading-relaxed ${className}`} {...props} />;
}

export function Button({ variant = "primary", size = "md", loading, icon: Icon, children, className = "", ...props }) {
  const variants = {
    primary: "bg-ink text-white hover:bg-black shadow-sm shadow-black/10",
    gold: "bg-gold text-ink hover:brightness-105 shadow-sm shadow-gold/30",
    secondary: "bg-white text-ink border border-stone-200 hover:border-stone-300 hover:bg-stone-50",
    ghost: "text-stone-600 hover:text-ink hover:bg-stone-100",
  };
  const sizes = {
    sm: "h-8 px-3 text-[12.5px] gap-1.5",
    md: "h-10 px-4 text-[13.5px] gap-2",
    lg: "h-12 px-6 text-[14.5px] gap-2.5",
  };
  return (
    <button
      type="button"
      className={`inline-flex items-center justify-center rounded-full font-medium whitespace-nowrap transition active:scale-[.98] disabled:pointer-events-none disabled:opacity-40 ${variants[variant]} ${sizes[size]} ${className}`}
      disabled={loading || props.disabled}
      {...props}
    >
      {loading ? <LoaderCircle size={16} className="animate-spin" /> : Icon && <Icon size={16} />}
      {children}
    </button>
  );
}

export function Toggle({ label, description, checked, onChange }) {
  return (
    <button
      type="button"
      onClick={() => onChange(!checked)}
      className="flex w-full items-center gap-3 rounded-xl px-1 py-2 text-left"
    >
      <span className="flex-1">
        <span className="block text-[13.5px] font-medium">{label}</span>
        {description && <span className="block text-[12px] text-stone-500">{description}</span>}
      </span>
      <span
        className={`relative h-6 w-10 flex-none rounded-full transition ${checked ? "bg-ink" : "bg-stone-200"}`}
      >
        <span
          className={`absolute top-1 h-4 w-4 rounded-full bg-white shadow transition-all ${checked ? "left-5" : "left-1"}`}
        />
      </span>
    </button>
  );
}

/** Square/round drop zone for a single image (headshot, logo). */
export function ImageDrop({ value, onFile, onClear, label, round = false, contain = false }) {
  const inputRef = useRef(null);
  const [drag, setDrag] = useState(false);
  const shape = round ? "rounded-full h-20 w-20" : "rounded-2xl h-20 w-full";
  return (
    <div className="relative">
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => (e.preventDefault(), setDrag(true))}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDrag(false);
          e.dataTransfer.files[0] && onFile(e.dataTransfer.files[0]);
        }}
        className={`group flex ${shape} items-center justify-center overflow-hidden border border-dashed transition ${
          drag ? "border-ink bg-stone-100" : "border-stone-300 bg-stone-50 hover:border-stone-400 hover:bg-stone-100"
        } ${value ? "border-solid border-stone-200 bg-white" : ""}`}
      >
        {value ? (
          <img src={value} alt="" className={`h-full w-full ${contain ? "object-contain p-3" : "object-cover"}`} />
        ) : (
          <span className="flex flex-col items-center gap-1 text-[11.5px] text-stone-500">
            <ImagePlus size={18} className="text-stone-400 group-hover:text-stone-600" />
            {label}
          </span>
        )}
      </button>
      {value && onClear && (
        <button
          type="button"
          onClick={onClear}
          className="absolute -top-1.5 -right-1.5 flex h-6 w-6 items-center justify-center rounded-full border border-stone-200 bg-white text-stone-500 shadow-sm hover:text-ink"
          aria-label="Remove image"
        >
          <X size={12} />
        </button>
      )}
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        className="hidden"
        onChange={(e) => {
          e.target.files[0] && onFile(e.target.files[0]);
          e.target.value = "";
        }}
      />
    </div>
  );
}
