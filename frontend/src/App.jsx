import { BrowserRouter, Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import ConfigBackups from "./pages/ConfigBackups";
import Dashboard from "./pages/Dashboard";
import Devices from "./pages/Devices";
import Topology from "./pages/Topology";
import Alerts from "./pages/Alerts";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/devices" element={<Devices />} />
          <Route path="/backups" element={<ConfigBackups />} />
          <Route path="/topology" element={<Topology />} />
          <Route path="/alerts" element={<Alerts />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
