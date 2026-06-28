import { useCallback, useEffect, useState } from "react";

function formatTimestamp(iso) {
  return new Date(iso).toLocaleString();
}

const SEVERITY_CLASS = {
  critical: "severity-critical",
  warning: "severity-warning",
  info: "severity-info",
};

export default function Alerts() {
  const [alerts, setAlerts] = useState([]);
  const [severityFilter, setSeverityFilter] = useState("");
  const [resolvedFilter, setResolvedFilter] = useState("false");
  const [error, setError] = useState(null);

  const loadAlerts = useCallback(() => {
    const params = new URLSearchParams();
    if (severityFilter) params.set("severity", severityFilter);
    if (resolvedFilter !== "") params.set("resolved", resolvedFilter);

    fetch(`/api/alerts?${params}`)
      .then((res) => res.json())
      .then(setAlerts)
      .catch((err) => setError(err.message));
  }, [severityFilter, resolvedFilter]);

  useEffect(() => {
    loadAlerts();
  }, [loadAlerts]);

  async function handleResolve(alertId) {
    await fetch(`/api/alerts/${alertId}/resolve`, { method: "PUT" });
    loadAlerts();
  }

  return (
    <div className="page">
      <header className="page-header">
        <h2>Alert Center</h2>
        <p>Network alerts and incident tracking</p>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="panel filter-bar">
        <div>
          <label htmlFor="severity-filter">Severity</label>
          <select
            id="severity-filter"
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
          >
            <option value="">All</option>
            <option value="critical">Critical</option>
            <option value="warning">Warning</option>
            <option value="info">Info</option>
          </select>
        </div>
        <div>
          <label htmlFor="resolved-filter">Status</label>
          <select
            id="resolved-filter"
            value={resolvedFilter}
            onChange={(e) => setResolvedFilter(e.target.value)}
          >
            <option value="false">Unresolved</option>
            <option value="true">Resolved</option>
            <option value="">All</option>
          </select>
        </div>
      </div>

      <div className="panel">
        {alerts.length > 0 ? (
          <table className="data-table alert-table">
            <thead>
              <tr>
                <th>Device</th>
                <th>Type</th>
                <th>Message</th>
                <th>Time</th>
                <th>Severity</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {alerts.map((alert) => (
                <tr key={alert.id}>
                  <td>{alert.device_name ?? `Device #${alert.device_id}`}</td>
                  <td><code>{alert.alert_type}</code></td>
                  <td>{alert.message}</td>
                  <td>{formatTimestamp(alert.created_at)}</td>
                  <td>
                    <span className={`severity-badge ${SEVERITY_CLASS[alert.severity]}`}>
                      {alert.severity}
                    </span>
                  </td>
                  <td>
                    {!alert.resolved && (
                      <button
                        className="btn-small"
                        onClick={() => handleResolve(alert.id)}
                      >
                        Resolve
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className="muted">No alerts match the current filters.</p>
        )}
      </div>
    </div>
  );
}
