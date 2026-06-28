import { useState } from "react";

export default function Devices() {
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleTestConnection() {
    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      const res = await fetch("/api/test-connection", { method: "POST" });
      const data = await res.json();
      setResponse(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <header className="page-header">
        <h2>Devices</h2>
        <p>Connection testing and device management</p>
      </header>

      <div className="panel">
        <h3>Connection Test</h3>
        <p className="muted">
          Uses credentials from <code>.env</code> when no body is sent.
        </p>
        <button onClick={handleTestConnection} disabled={loading}>
          {loading ? "Testing…" : "Test Connection"}
        </button>
      </div>

      <div className="panel">
        <h3>Response</h3>
        {error && <pre className="error-block">{error}</pre>}
        {response && (
          <pre className="code-block">{JSON.stringify(response, null, 2)}</pre>
        )}
        {!error && !response && (
          <p className="muted">Click the button to run a connection test.</p>
        )}
      </div>
    </div>
  );
}
