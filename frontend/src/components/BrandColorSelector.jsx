// src/components/BrandColorPicker.jsx
import React from "react";

const BrandColorPicker = ({ value, onChange }) => {
  return (
    <div className="brand-color-picker" style={{ margin: "1.5rem 0" }}>
      <label className="block text-sm font-medium mb-1" htmlFor="brand-color-input">
        Brand Color
      </label>
      <input
        id="brand-color-input"
        type="color"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        style={{ width: "50px", height: "30px", border: "none", cursor: "pointer" }}
      />
      <code style={{ fontSize: "0.9rem", marginLeft: "1rem" }}>{value}</code>
    </div>
  );
};

export default BrandColorPicker;
