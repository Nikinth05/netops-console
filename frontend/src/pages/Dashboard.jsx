import { useEffect, useState } from "react";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";
import { Line } from "react-chartjs-2";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
  },
  scales: {
    x: {
      ticks: { color: "#94a3b8", maxTicksLimit: 6 },
      grid: { color: "#334155" },
    },
    y: {
      ticks: { color: "#94a3b8" },
      grid: { color: "#334155" },
      beginAtZero: true,
    },
  },
};

function formatTimestamp(iso) {
  return new Date(iso).toLocaleString();
}

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [devices, setDevices] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [metrics, setMetrics] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("/api/dashboard/summary")
      .then((res) => res.json())
      .then(setSummary)
      .catch((err) => setError(err.message));

    fetch("/api/devices")
      .then((res) => res.json())
      .then((data) => {
        setDevices(data);
        if (data.length > 0) {
          setSelectedId(String(data[0].id));
        }
      })
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    if (!selectedId) return;

    fetch(`/api/devices/${selectedId}/metrics`)
      .then((res) => res.json())
      .then(setMetrics)
      .catch((err) => setError(err.message));
  }, [selectedId]);

  const chronological = [...metrics].reverse();
  const labels = chronological.map((m) => formatTimestamp(m.collected_at));

  const cpuChart = {
    labels,
    datasets: [
      {
        label: "CPU %",
        data: chronological.map((m) => m.cpu_percent),
        borderColor: "#38bdf8",
        backgroundColor: "rgba(56, 189, 248, 0.15)",
        tension: 0.3,
      },
    ],
  };

  const memoryChart = {
    labels,
    datasets: [
      {
        label: "Memory %",
        data: chronological.map((m) => m.memory_percent),
        borderColor: "#a78bfa",
        backgroundColor: "rgba(167, 139, 250, 0.15)",
        tension: 0.3,
      },
    ],
  };

  const latestMetric = metrics[0];
  const interfaces = latestMetric?.interface_status ?? [];

  return (
    <div className="page">
      <header className="page-header">
        <h2>Dashboard</h2>
        <p>Network health overview</p>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="summary-cards">
        <div className="card">
          <span className="card-label">Total Devices</span>
          <span className="card-value">{summary?.total_devices ?? "—"}</span>
        </div>
        <div className="card online">
          <span className="card-label">Online</span>
          <span className="card-value">{summary?.online_devices ?? "—"}</span>
        </div>
        <div className="card offline">
          <span className="card-label">Offline</span>
          <span className="card-value">{summary?.offline_devices ?? "—"}</span>
        </div>
        <div className="card alerts">
          <span className="card-label">Unresolved Alerts</span>
          <span className="card-value">{summary?.unresolved_alerts ?? "—"}</span>
        </div>
      </div>

      {summary?.recent_alerts?.length > 0 && (
        <div className="panel">
          <h3>Recent Alerts</h3>
          <table className="data-table">
            <thead>
              <tr>
                <th>Type</th>
                <th>Severity</th>
                <th>Message</th>
                <th>Time</th>
              </tr>
            </thead>
            <tbody>
              {summary.recent_alerts.map((alert) => (
                <tr key={alert.id}>
                  <td><code>{alert.alert_type}</code></td>
                  <td>
                    <span className={`severity-badge severity-${alert.severity}`}>
                      {alert.severity}
                    </span>
                  </td>
                  <td>{alert.message}</td>
                  <td>{formatTimestamp(alert.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="panel">
        <label htmlFor="device-select">Select Device</label>
        <select
          id="device-select"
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

      <div className="chart-grid">
        <div className="panel chart-panel">
          <h3>CPU Utilization</h3>
          <div className="chart-container">
            {chronological.length > 0 ? (
              <Line data={cpuChart} options={chartOptions} />
            ) : (
              <p className="muted">No metric data yet.</p>
            )}
          </div>
        </div>
        <div className="panel chart-panel">
          <h3>Memory Utilization</h3>
          <div className="chart-container">
            {chronological.length > 0 ? (
              <Line data={memoryChart} options={chartOptions} />
            ) : (
              <p className="muted">No metric data yet.</p>
            )}
          </div>
        </div>
      </div>

      <div className="panel">
        <h3>Interface Status (Latest Poll)</h3>
        {interfaces.length > 0 ? (
          <table className="data-table">
            <thead>
              <tr>
                <th>Interface</th>
                <th>IP Address</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {interfaces.map((iface) => (
                <tr key={iface.interface}>
                  <td>{iface.interface}</td>
                  <td>{iface.ip_address}</td>
                  <td>
                    <span className={`status-badge ${iface.status}`}>
                      {iface.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className="muted">No interface data available.</p>
        )}
      </div>
    </div>
  );
}
