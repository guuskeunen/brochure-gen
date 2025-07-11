import React, { useState } from "react";

function App() {
  const [link, setLink] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [pdfBlob, setPdfBlob] = useState(null);
  const [pdfUrl, setPdfUrl] = useState("");

  const handleGenerate = async () => {
    if (!link) {
      setError("Please paste a property link.");
      return;
    }

    setLoading(true);
    setError("");
    setPdfBlob(null);
    setPdfUrl("");

    try {
      const extractRes = await fetch("http://localhost:8000/extract", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: link }),
      });
      if (!extractRes.ok) throw new Error("Extract failed");
      const extractedData = await extractRes.json();

      const textRes = await fetch("http://localhost:8000/generate-text", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(extractedData),
      });
      if (!textRes.ok) throw new Error("Text generation failed");
      const { brochure_text } = await textRes.json();

      const combinedData = { ...extractedData, brochure_text };

      const pdfRes = await fetch("http://localhost:8000/download-pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(combinedData),
      });
      if (!pdfRes.ok) throw new Error("PDF generation failed");

      const blob = await pdfRes.blob();
      const url = URL.createObjectURL(blob);
      setPdfBlob(blob);
      setPdfUrl(url);
    } catch (err) {
      console.error(err);
      setError("Something went wrong. Check your server.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (!pdfBlob) return;
    const link = document.createElement("a");
    link.href = pdfUrl;
    link.download = "brochure.pdf";
    link.click();
  };

  return (
    <div style={{ padding: "2rem", maxWidth: "600px", margin: "auto" }}>
      <h1>AI Brochure Generator</h1>
      <input
        type="text"
        value={link}
        onChange={(e) => setLink(e.target.value)}
        placeholder="Paste Reelly link here"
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
          <iframe
            src={pdfUrl}
            width="100%"
            height="500px"
            title="Brochure Preview"
          />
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
