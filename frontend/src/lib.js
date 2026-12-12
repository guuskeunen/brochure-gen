import { useEffect, useState } from "react";

/** useState that survives reloads (agent details and design choices). */
export function usePersistentState(key, initial) {
  const [value, setValue] = useState(() => {
    try {
      const stored = localStorage.getItem(key);
      return stored ? { ...initial, ...JSON.parse(stored) } : initial;
    } catch {
      return initial;
    }
  });
  useEffect(() => {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      /* quota exceeded: large images, keep working in memory */
    }
  }, [key, value]);
  return [value, setValue];
}

/** Read an image file, downscale it in the browser and return a data URL. */
export function fileToDataUrl(file, maxSize = 2000) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = reject;
    reader.onload = () => {
      if (file.type === "image/svg+xml") return resolve(reader.result);
      const img = new Image();
      img.onerror = reject;
      img.onload = () => {
        const scale = Math.min(1, maxSize / Math.max(img.width, img.height));
        const canvas = document.createElement("canvas");
        canvas.width = Math.round(img.width * scale);
        canvas.height = Math.round(img.height * scale);
        canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
        const keepAlpha = file.type === "image/png" || file.type === "image/webp";
        resolve(canvas.toDataURL(keepAlpha ? "image/png" : "image/jpeg", 0.9));
      };
      img.src = reader.result;
    };
    reader.readAsDataURL(file);
  });
}

export function whatsappFromPhone(phone) {
  const digits = (phone || "").replace(/\D/g, "");
  return digits ? `https://wa.me/${digits}` : "";
}

export const BRAND_SWATCHES = [
  { name: "Midnight", hex: "#1f3a5f" },
  { name: "Emerald", hex: "#0f766e" },
  { name: "Onyx", hex: "#1c1c1e" },
  { name: "Champagne", hex: "#b08d57" },
  { name: "Bordeaux", hex: "#7a1f2b" },
  { name: "Ocean", hex: "#155e75" },
  { name: "Terracotta", hex: "#b4532a" },
  { name: "Sage", hex: "#5f7a61" },
];

export const FONT_PAIRS = [
  { name: "Classic", display: "Playfair Display", body: "Inter" },
  { name: "Editorial", display: "Cormorant Garamond", body: "Montserrat" },
  { name: "Modern", display: "DM Serif Display", body: "DM Sans" },
  { name: "Heritage", display: "Libre Baskerville", body: "Lato" },
  { name: "Gallery", display: "Marcellus", body: "Jost" },
  { name: "Minimal", display: "Montserrat", body: "Montserrat" },
];

export const FONT_PAIRS_CSS =
  "https://fonts.googleapis.com/css2?" +
  [...new Set(FONT_PAIRS.flatMap((p) => [p.display, p.body]))]
    .map((f) => `family=${f.replace(/ /g, "+")}:wght@400;500`)
    .join("&") +
  "&display=swap";
