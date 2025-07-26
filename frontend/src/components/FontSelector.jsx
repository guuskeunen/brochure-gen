// components/FontSelector.js
import React, { useEffect, useState } from "react";

export default function FontSelector({ value, onChange }) {
  const [fonts, setFonts] = useState([]);

  useEffect(() => {
    async function loadFonts() {
      try {
        const keyRes = await fetch(
          "http://localhost:8000/api/google-fonts-key"
        );
        const { key } = await keyRes.json();

        const res = await fetch(
          `https://www.googleapis.com/webfonts/v1/webfonts?key=${key}`
        );
        const data = await res.json();

        if (!data.items) {
          console.warn("Unexpected fonts response:", data);
          setFonts(["Roboto", "Open Sans", "Lato"]);
          return;
        }

        const names = data.items.map((font) => font.family);
        setFonts(names);
      } catch (err) {
        console.error("Failed to fetch fonts", err);
        setFonts(["Roboto", "Open Sans", "Lato"]);
      }
    }

    loadFonts();
  }, []);

  useEffect(() => {
    if (!value) return;
    const link = document.createElement("link");
    link.href = `https://fonts.googleapis.com/css2?family=${value.replace(
      / /g,
      "+"
    )}&display=swap`;
    link.rel = "stylesheet";
    document.head.appendChild(link);
    return () => document.head.removeChild(link);
  }, [value]);

  return (
    <div className="p-2">
      <label className="block text-sm font-medium mb-1">Select Font</label>
      <select
        className="border border-gray-300 px-3 py-2 rounded w-full"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {fonts.map((font) => (
          <option key={font} value={font}>
            {font}
          </option>
        ))}
      </select>
    </div>
  );
}
