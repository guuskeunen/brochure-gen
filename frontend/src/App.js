import React, { useState } from "react";
import PDFViewer from "./components/PDFViewer";
import ContactInfoSection from "./components/ContactInfoSection";
import FontSelector from "./components/FontSelector";
import BrandColorSelector from "./components/BrandColorSelector";

function App() {
  const [link, setLink] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [pdfUrl, setPdfUrl] = useState("");
  const [fontName, setFontName] = useState("Roboto");
  const [brandColor, setBrandColor] = useState("#444444");

  const [contact, setContact] = useState({
    headshot: "",
    name: "",
    phone: "",
    whatsapp_link: "",
    email: "",
    agency_logo: "",
    agency_website: "",
  });

  const handleGenerate = async () => {
    if (!link.trim()) {
      setError("Please paste a property link.");
      return;
    }

    setLoading(true);
    setError("");
    setPdfUrl("");

    try {
      const extractRes = await fetch("http://localhost:8000/extract", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: link }),
      });
      if (!extractRes.ok) throw new Error("Extract failed");
      const extractedData = await extractRes.json();

      const textRes = await fetch(
        "http://localhost:8000/generate-description",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(extractedData),
        }
      );
      if (!textRes.ok)
        throw new Error("Property description generation failed");
      const { description, clean_title, clean_location } = await textRes.json();

      const combinedData = {
        ...extractedData,
        description,
        clean_title,
        clean_location,
        contact,
        font_name: fontName,
        brand_color: brandColor,
      };

      const pdfRes = await fetch("http://localhost:8000/generate-pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(combinedData),
      });
      if (!pdfRes.ok) throw new Error("PDF generation failed");

      const blob = await pdfRes.blob();
      const url = URL.createObjectURL(blob);
      setPdfUrl(url);
    } catch (err) {
      console.error(err);
      setError("Something went wrong. Check your server.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    const linkEl = document.createElement("a");
    linkEl.href = pdfUrl;
    linkEl.download = "brochure.pdf";
    linkEl.click();
  };

  return (
    <div style={{ padding: "2rem", maxWidth: "800px", margin: "auto" }}>
      <h1>AI Brochure Generator</h1>

      <ContactInfoSection contact={contact} setContact={setContact} />
      <FontSelector value={fontName} onChange={setFontName} />
      <BrandColorSelector value={brandColor} onChange={setBrandColor} />

      <h2 className="text-lg font-semibold mb-4">Listing link</h2>
      <input
        type="text"
        value={link}
        onChange={(e) => setLink(e.target.value)}
        placeholder="Paste Reelly or Bayut link here"
        style={{ width: "100%", padding: "0.75rem", marginBottom: "1rem" }}
      />
      <button
        onClick={handleGenerate}
        disabled={loading}
        style={{ padding: "0.75rem 1.5rem" }}
      >
        {loading ? "Generating..." : "Generate"}
      </button>
      {error && <p style={{ color: "red" }}>Error: {error}</p>}
      {pdfUrl && (
        <div style={{ marginTop: "2rem" }}>
          <h2>Preview</h2>
          <PDFViewer fileUrl={pdfUrl} />
          <button
            onClick={handleDownload}
            style={{ marginTop: "1rem", padding: "0.5rem 1rem" }}
          >
            Download PDF
          </button>
        </div>
      )}
    </div>
  );
}

export default App;
