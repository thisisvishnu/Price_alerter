import React, { useState } from "react";
import "./App.css"; // optional

function App() {
  const [email, setEmail] = useState("");
  const [productUrl, setProductUrl] = useState("");
  const [targetPrice, setTargetPrice] = useState("");
  const [message, setMessage] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();

    // Body to send to backend API
    const data = {
      email: email,
      product_url: productUrl,
      target_price: Number(targetPrice)
    };

    try {
      const res = await fetch("http://localhost:8000/add-product", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
      });

      const result = await res.json();
      setMessage(result.message || "Saved successfully!");
    } catch (error) {
      console.error("Error:", error);
      setMessage("Error saving data!");
    }
  };

  return (
    <div className="container" style={{ maxWidth: "400px", margin: "40px auto" }}>
      <h2>Price Tracker Form</h2>
      
      <form onSubmit={handleSubmit}>

        <label>Email:</label>
        <input
          type="email"
          placeholder="Enter your email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <label>Product URL:</label>
        <input
          type="url"
          placeholder="Paste product link"
          required
          value={productUrl}
          onChange={(e) => setProductUrl(e.target.value)}
        />

        <label>Target Price:</label>
        <input
          type="number"
          placeholder="Enter target price"
          required
          value={targetPrice}
          onChange={(e) => setTargetPrice(e.target.value)}
        />

        <button type="submit">Start Tracking</button>
      </form>

      {message && <p style={{ marginTop: "20px", color: "green" }}>{message}</p>}
    </div>
  );
}

export default App;
