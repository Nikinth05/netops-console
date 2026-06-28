import { useCallback, useEffect, useState } from "react";

function formatTimestamp(iso) {
  return new Date(iso).toLocaleString();
}

function formatSize(chars) {
  if (chars >= 1024) return `${(chars / 1024).toFixed(1)} KB`;
  return `${chars} chars`;
}

function DiffLine({ line, highSignificance }) {
  let className = "diff-line context";
  if (line.startsWith("+") && !line.startsWith("+++")) className = "diff-line added";
  else if (line.startsWith("-") && !line.startsWith("---")) className = "diff-line removed";
  else if (line.startsWith("@@")) className = "diff-line hunk";

  if (highSignificance) className += " high-significance";

  return <div className={className}>{line}</div>;
}

export default function ConfigBackups() {
  const [devices, setDevices] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [backups, setBackups] = useState([]);
  const [backupA, setBackupA] = useState("");
  const [backupB, setBackupB] = useState("");
  const [diffResult, setDiffResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);

  const loadBackups = useCallback((deviceId) => {
    if (!deviceId) return;
    fetch(`/api/devices/${deviceId}/backups`)
      .then((res) => res.json())
      .then((data) => {
        setBackups(data);
        if (data.length >= 2) {
          setBackupA(String(data[1].id));
          setBackupB(String(data[0].id));
        } else if (data.length === 1) {
          setBackupA(String(data[0].id));
          setBackupB(String(data[0].id));
        }
      })
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    fetch("/api/devices")
      .then((res) => res.json())
      .then((data) => {
        setDevices(data);
        if (data.length > 0) setSelectedId(String(data[0].id));
      })
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    if (selectedId) loadBackups(selectedId);
  }, [selectedId, loadBackups]);

  async function handleBackupNow() {
    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      const res = await fetch(`/api/devices/${selectedId}/backup`, { method: "POST" });
      const data = await res.json();
      if (!data.success) throw new Error(data.message || "Backup failed");
      setMessage(`Backup #${data.backup.id} created (${formatSize(data.backup.size)})`);
      loadBackups(selectedId);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleCompare() {
    setError(null);
    setDiffResult(null);
    try {
      const res = await fetch(
        `/api/devices/${selectedId}/backups/${backupA}/diff?compare_to=${backupB}`
      );
      const data = await res.json();
      if (data.error) throw new Error(data.message);
      setDiffResult(data);
    } catch (err) {
      setError(err.message);
    }
  }

  const highSigSet = new Set(diffResult?.high_significance_changes ?? []);

  return (
    <div className="page">
      <header className="page-header">
        <h2>Config Backup</h2>
        <p>Running-config snapshots and diff comparison</p>
      </header>

      {error && <div className="error-banner">{error}</div>}
      {message && <div className="success-banner">{message}</div>}

      <div className="panel toolbar">
        <div>
          <label htmlFor="backup-device-select">Device</label>
          <select
            id="backup-device-select"
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
          >
            {devices.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name} ({d.ip_address})
              </option>
            ))}
          </select>
        </div>
        <button onClick={handleBackupNow} disabled={loading || !selectedId}>
          {loading ? "Backing up…" : "Backup Now"}
        </button>
      </div>

      <div className="panel">
        <h3>Backup History</h3>
        {backups.length > 0 ? (
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Timestamp</th>
                <th>Size</th>
              </tr>
            </thead>
            <tbody>
              {backups.map((b) => (
                <tr key={b.id}>
                  <td>{b.id}</td>
                  <td>{formatTimestamp(b.created_at)}</td>
                  <td>{formatSize(b.size)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className="muted">No backups yet. Click Backup Now to create one.</p>
        )}
      </div>

      {backups.length >= 2 && (
        <div className="panel">
          <h3>Compare Backups</h3>
          <div className="diff-controls">
            <div>
              <label>Backup A (older)</label>
              <select value={backupA} onChange={(e) => setBackupA(e.target.value)}>
                {backups.map((b) => (
                  <option key={b.id} value={b.id}>
                    #{b.id} — {formatTimestamp(b.created_at)}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label>Backup B (newer)</label>
              <select value={backupB} onChange={(e) => setBackupB(e.target.value)}>
                {backups.map((b) => (
                  <option key={b.id} value={b.id}>
                    #{b.id} — {formatTimestamp(b.created_at)}
                  </option>
                ))}
              </select>
            </div>
            <button onClick={handleCompare}>Compare</button>
          </div>

          {diffResult && (
            <div className="diff-output">
              <p className="diff-summary">
                {diffResult.has_changes
                  ? `${diffResult.diff_lines.length} diff lines, ${diffResult.high_significance_changes.length} high-significance`
                  : "No changes detected between backups."}
              </p>
              {diffResult.diff_lines.length > 0 && (
                <div className="diff-viewer">
                  {diffResult.diff_lines.map((line, i) => (
                    <DiffLine
                      key={i}
                      line={line}
                      highSignificance={highSigSet.has(line)}
                    />
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
