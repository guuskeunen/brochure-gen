import React, { useState } from "react";

function App() {
  const [link, setLink] = useState(""); // Input: user-pasted Reelly link
  //const [brochureText, setBrochureText] = useState(""); // Output: generated text
  const [loading, setLoading] = useState(false); // Show "Generating..." while waiting
  const [error, setError] = useState(""); // Optional: show error message
  const [extractedData, setExtractedData] = useState(null);
  const [pdfUrl, setPdfUrl] = useState(null);

  const handleGenerate = async () => {
    if (!link) {
      setError("Please paste a property link.");
      return;
    }

    setLoading(true);
    setError("");
    //setBrochureText("");
    setPdfUrl(null); // reset old preview

    try {
      // Call /extract to get data
      const res = await fetch("http://localhost:8000/extract", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ url: link }),
      });

      if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);

      const data = await res.json();
      setExtractedData(data);

      // Call /generate to get brochure text
      const genRes = await fetch("http://localhost:8000/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      const genData = await genRes.json();
      //setBrochureText(genData.brochure_text);

      // Immediately call /download-pdf to get PDF preview blob
      const pdfRes = await fetch("http://localhost:8000/download-pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      if (!pdfRes.ok) throw new Error("Failed to generate PDF preview");
      const pdfBlob = await pdfRes.blob();
      const url = window.URL.createObjectURL(pdfBlob);
      setPdfUrl(url);
    } catch (err) {
      console.error(err);
      setError("Something went wrong. Check your server.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPDF = async () => {
    if (!extractedData) {
      setError("Please generate the brochure first.");
      return;
    }

    try {
      const res = await fetch("http://localhost:8000/download-pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(extractedData),
      });

      if (!res.ok) throw new Error("Failed to generate PDF");

      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);

      setPdfUrl(url); // Set preview link
      // Optional: auto-download too
      const a = document.createElement("a");
      a.href = url;
      a.download = "brochure.pdf";
      a.click();
      a.remove();
    } catch (err) {
      console.error("PDF Download error:", err);
      setError("Could not download PDF.");
    }
  };

  return (
    <div
      style={{
        padding: "2rem",
        maxWidth: "600px",
        margin: "auto",
        fontFamily: "sans-serif",
      }}
    >
      <h1>AI Brochure Generator</h1>

      <input
        type="text"
        placeholder="Paste Reelly link here"
        value={link}
        onChange={(e) => setLink(e.target.value)}
        style={{
          width: "100%",
          padding: "0.75rem",
          marginBottom: "1rem",
          fontSize: "1rem",
        }}
      />

      <button
        onClick={handleGenerate}
        disabled={loading}
        style={{
          padding: "0.75rem 1.5rem",
          fontSize: "1rem",
          cursor: "pointer",
        }}
      >
        {loading ? "Generating..." : "Generate"}
      </button>

      {error && <p style={{ color: "red" }}>Error: {error}</p>}

      <button
        onClick={handleDownloadPDF}
        disabled={loading}
        style={{
          padding: "0.75rem 1.5rem",
          fontSize: "1rem",
          cursor: "pointer",
          marginLeft: "1rem",
        }}
      >
        Download PDF
      </button>

      {pdfUrl && (
        <div style={{ marginTop: "2rem" }}>
          <h3>📄 Brochure Preview</h3>
          <iframe
            src={pdfUrl}
            style={{ width: "100%", height: "600px", border: "1px solid #ccc" }}
            title="PDF Preview"
          />
        </div>
      )}

      {/* {brochureText && (
        <div
          style={{
            marginTop: "2rem",
            padding: "1rem",
            backgroundColor: "#f9f9f9",
            borderRadius: "8px",
            whiteSpace: "pre-wrap",
          }}
        >
          <h2>Brochure Property Description Output</h2>
          <pre
            style={{
              whiteSpace: "pre-wrap",
              fontFamily: "inherit",
              margin: 0,
            }}
          >
            {brochureText}
          </pre>
        </div>
      )} */}
    </div>
  );
}

export default App;
