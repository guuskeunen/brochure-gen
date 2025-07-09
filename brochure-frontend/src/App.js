import React, { useState } from "react";

function App() {
  const [link, setLink] = useState(""); // Input: user-pasted Reelly link
  const [brochureText, setBrochureText] = useState(""); // Output: generated text
  const [loading, setLoading] = useState(false); // Show "Generating..." while waiting
  const [error, setError] = useState(""); // Optional: show error message

  const handleGenerate = async () => {
    if (!link) {
      setError("Please paste a property link.");
      return;
    }

    setLoading(true);
    setError("");
    setBrochureText("");

    try {
      // 🔧 Replace this with your actual backend endpoint later
      const res = await fetch("http://localhost:8000/extract", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ url: link }),
        // body: JSON.stringify({
        //   // For now: hardcoded values while you implement /extract
        //   title: "Luxury Villa in Palm Jumeirah",
        //   price: "AED 25,000,000",
        //   features: [
        //     "Private beach access",
        //     "Infinity pool",
        //     "Smart home system",
        //     "5 bedrooms",
        //     "Panoramic sea view",
        //   ],
        //   location: "Palm Jumeirah, Dubai",
        // }),
      });

      if (!res.ok) {
        throw new Error(`HTTP error! status: ${res.status}`);
      }

      const data = await res.json();

      // Sanity check the extract fields (optional)
      if (!data.title || !data.price || !data.features || !data.location) {
        throw new Error("Missing fields from /extract");
      }
      console.log("Extracted data:", data);

      // Now call /generate using the extracted data
      const genRes = await fetch("http://localhost:8000/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });

      if (!genRes.ok) {
        throw new Error(`Error from /generate: ${genRes.status}`);
      }

      const genData = await genRes.json();
      console.log("Generated brochure:", genData);
      setBrochureText(genData.brochure_text);
      //setBrochureText(data.brochure_text);
    } catch (err) {
      console.error(err);
      setError("Something went wrong. Check your server.");
    } finally {
      setLoading(false);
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

      {brochureText && (
        <div
          style={{
            marginTop: "2rem",
            padding: "1rem",
            backgroundColor: "#f9f9f9",
            borderRadius: "8px",
            whiteSpace: "pre-wrap",
          }}
        >
          <h2>Brochure Output</h2>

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
      )}
    </div>
  );
}

export default App;
