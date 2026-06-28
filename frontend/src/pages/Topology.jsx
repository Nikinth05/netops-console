import { useCallback, useEffect, useMemo, useState } from "react";
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  Panel,
  useEdgesState,
  useNodesState,
} from "reactflow";
import "reactflow/dist/style.css";

function ManagedNode({ data }) {
  return (
    <div className="topology-node managed">
      <strong>{data.label}</strong>
      <span>{data.ip_address || "—"}</span>
    </div>
  );
}

function DiscoveredNode({ data }) {
  return (
    <div className="topology-node discovered">
      <strong>{data.label}</strong>
      <span>{data.ip_address || "—"}</span>
    </div>
  );
}

const nodeTypes = { managed: ManagedNode, discovered: DiscoveredNode };

function layoutNodes(apiNodes) {
  const count = apiNodes.length;
  const radius = Math.max(180, count * 40);

  return apiNodes.map((node, index) => {
    const angle = (2 * Math.PI * index) / Math.max(count, 1);
    return {
      id: String(node.id),
      type: node.node_type === "managed" ? "managed" : "discovered",
      position: {
        x: 300 + radius * Math.cos(angle),
        y: 250 + radius * Math.sin(angle),
      },
      data: node,
    };
  });
}

function buildEdges(links) {
  return links.map((link) => ({
    id: String(link.id),
    source: String(link.source),
    target: String(link.target),
    label: link.local_interface || "",
    animated: true,
    style: { stroke: "#64748b" },
  }));
}

export default function Topology() {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [selectedNode, setSelectedNode] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);
  const [rawLinks, setRawLinks] = useState([]);

  const loadTopology = useCallback(() => {
    fetch("/api/topology")
      .then((res) => res.json())
      .then((data) => {
        setNodes(layoutNodes(data.nodes));
        setEdges(buildEdges(data.links));
        setRawLinks(data.links);
      })
      .catch((err) => setError(err.message));
  }, [setNodes, setEdges]);

  useEffect(() => {
    loadTopology();
  }, [loadTopology]);

  const connectedInterfaces = useMemo(() => {
    if (!selectedNode) return [];
    const nodeId = Number(selectedNode.id);
    return rawLinks
      .filter((l) => l.source === nodeId || l.target === nodeId)
      .map((l) => ({
        local: l.local_interface,
        remote: l.remote_interface,
        peerId: l.source === nodeId ? l.target : l.source,
      }));
  }, [selectedNode, rawLinks]);

  async function handleDiscoverNow() {
    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      const devicesRes = await fetch("/api/devices");
      const devices = await devicesRes.json();
      const active = devices.filter((d) => d.status === "active");

      for (const device of active) {
        await fetch(`/api/devices/${device.id}/discover`, { method: "POST" });
      }

      setMessage(`Discovery completed for ${active.length} device(s).`);
      loadTopology();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page topology-page">
      <header className="page-header">
        <h2>Network Topology</h2>
        <p>CDP/LLDP neighbor discovery map</p>
      </header>

      {error && <div className="error-banner">{error}</div>}
      {message && <div className="success-banner">{message}</div>}

      <div className="topology-layout">
        <div className="topology-canvas panel">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            nodeTypes={nodeTypes}
            onNodeClick={(_, node) => setSelectedNode(node.data)}
            fitView
          >
            <Background color="#334155" gap={20} />
            <Controls />
            <MiniMap
              nodeColor={(n) =>
                n.type === "managed" ? "#38bdf8" : "#94a3b8"
              }
            />
            <Panel position="top-right">
              <button onClick={handleDiscoverNow} disabled={loading}>
                {loading ? "Discovering…" : "Discover Now"}
              </button>
            </Panel>
          </ReactFlow>
        </div>

        <aside className="topology-sidebar panel">
          <h3>Node Details</h3>
          {selectedNode ? (
            <>
              <dl className="detail-list">
                <dt>Hostname</dt>
                <dd>{selectedNode.label}</dd>
                <dt>IP Address</dt>
                <dd>{selectedNode.ip_address || "—"}</dd>
                <dt>Platform</dt>
                <dd>{selectedNode.platform || "—"}</dd>
                <dt>Type</dt>
                <dd>
                  <span
                    className={`node-type-badge ${selectedNode.node_type}`}
                  >
                    {selectedNode.node_type}
                  </span>
                </dd>
              </dl>
              <h4>Connected Interfaces</h4>
              {connectedInterfaces.length > 0 ? (
                <ul className="interface-list">
                  {connectedInterfaces.map((iface, i) => (
                    <li key={i}>
                      {iface.local} → {iface.remote || "?"}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="muted">No neighbor links discovered.</p>
              )}
            </>
          ) : (
            <p className="muted">Click a node to inspect details.</p>
          )}
        </aside>
      </div>
    </div>
  );
}
