# NetOps Console

NetOps Console is a network device monitoring and automation platform with SSH-based polling, config backup, change detection, and topology discovery — tested against Cisco IOS-XE on the DevNet Sandbox (cat8000v, `10.10.20.48`).

## Tech Highlights

- **SSH automation via Netmiko** — multi-vendor connection layer with structured error handling for auth failures, timeouts, and unreachable hosts
- **REST API (Flask)** — resource-oriented endpoints for devices, metrics, backups, alerts, and topology
- **Scheduled jobs (APScheduler)** — automatic polling, config backup, and topology discovery on configurable intervals
- **Time-series metrics (PostgreSQL / SQLAlchemy)** — CPU, memory, and interface snapshots stored for trend analysis
- **Config diffing (difflib)** — unified diff with high-significance change flagging (VLAN, ACL, interface, routing)
- **Topology discovery (CDP / LLDP)** — neighbor parsing with managed vs discovered node classification
- **React + Chart.js + React Flow frontend** — health dashboard, config backup diff viewer, alert center, topology map
- **Docker Compose deployment** — Postgres, Gunicorn backend, and Nginx-served frontend in one command

## Architecture

The backend is organized into four layers:

| Layer | Directory | Role |
|-------|-----------|------|
| **Networking** | `backend/networking/` | `NetworkService` (Netmiko SSH), Cisco output parsers, CDP/LLDP parsers |
| **Services** | `backend/services/` | Business logic: polling, backup, discovery, alerting, scheduling |
| **Models** | `backend/models/` | SQLAlchemy ORM — devices, metrics, backups, alerts, topology |
| **Routes** | `backend/routes/` | Flask blueprints exposing the REST API |

**Data flow:** Device → `NetworkService` (SSH) → `PollingService` / `BackupService` / `DiscoveryService` → PostgreSQL → REST API → React frontend

```
┌──────────┐   SSH/Netmiko   ┌─────────────────┐   SQLAlchemy   ┌────────────┐
│  Device  │ ──────────────► │    Services     │ ─────────────► │ PostgreSQL │
└──────────┘                 │ polling/backup/ │                └─────┬──────┘
                             │ discovery/alert │                      │
                             └────────┬────────┘                      │
                                      │                               │
                             ┌────────▼────────┐                      │
                             │  Flask Routes   │ ◄────────────────────┘
                             └────────┬────────┘
                                      │ REST
                             ┌────────▼────────┐
                             │  React Frontend │
                             └─────────────────┘
```

## Setup

### Option A — Local Development

**Prerequisites:** Python 3.11+, Node.js 18+, PostgreSQL 14+

```bash
# PostgreSQL
psql -U postgres -c "CREATE USER netops WITH PASSWORD 'netops';"
psql -U postgres -c "CREATE DATABASE netops OWNER netops;"

# Backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env         # fill in device credentials + DATABASE_URL
python backend/app.py          # http://localhost:5000

# Frontend (separate terminal)
cd frontend
npm install
npm run dev                    # http://localhost:5173
```

The Vite dev server proxies `/api` to the Flask backend.

### Option B — Docker Compose

**Prerequisites:** Docker Desktop

```bash
copy .env.example .env         # fill in DEVICE_* credentials
docker-compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost |
| Backend API | http://localhost:5000 |
| PostgreSQL | localhost:5432 |

> **VPN note:** The DevNet Sandbox device is reachable only through Cisco AnyConnect VPN. Docker containers use the host network stack, so VPN must be active on the **host machine** before the backend can SSH to lab devices. Containerized networking does not bypass this requirement.

## DevNet Sandbox

| Item | Value |
|------|-------|
| Sandbox | Cisco IOS-XE — cat8000v |
| Tested IP | `10.10.20.48` |
| VPN | Cisco AnyConnect (required) |
| Credentials | Reserve a sandbox at [developer.cisco.com/site/sandbox](https://developer.cisco.com/site/sandbox/) |

Add credentials to `.env`:

```
DEVICE_HOST=10.10.20.48
DEVICE_USERNAME=your_devnet_user
DEVICE_PASSWORD=your_devnet_password
DEVICE_PORT=22
```

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Flask + Postgres health check |
| POST | `/api/test-connection` | SSH test — runs `show version` |
| GET | `/api/devices` | List all devices |
| POST | `/api/devices` | Create a device |
| GET | `/api/devices/<id>` | Get one device |
| PUT | `/api/devices/<id>` | Update a device |
| DELETE | `/api/devices/<id>` | Delete a device |
| POST | `/api/devices/<id>/poll` | Manually poll metrics |
| GET | `/api/devices/<id>/metrics` | Last 20 metric snapshots |
| POST | `/api/devices/<id>/backup` | Backup running-config |
| GET | `/api/devices/<id>/backups` | List config backups |
| GET | `/api/devices/<id>/backups/<bid>` | Get full backup content |
| GET | `/api/devices/<id>/backups/<bid>/diff?compare_to=<id>` | Diff two backups |
| POST | `/api/devices/<id>/discover` | Run CDP/LLDP topology discovery |
| GET | `/api/topology` | All topology nodes and links |
| GET | `/api/alerts` | List alerts (`?severity=`, `?resolved=`) |
| PUT | `/api/alerts/<id>/resolve` | Mark alert resolved |
| GET | `/api/dashboard/summary` | Device counts + recent alerts |

## Project Structure

```
Netops/
├── backend/
│   ├── Dockerfile
│   ├── app.py
│   ├── config.py
│   ├── models/           # Device, Metric, Backup, Alert, Topology
│   ├── networking/       # NetworkService, parsers
│   ├── routes/           # API blueprints
│   └── services/         # Polling, backup, discovery, alerting
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── src/pages/        # Dashboard, Devices, Backups, Topology, Alerts
├── docker-compose.yml
├── .env.example
├── requirements.txt
└── README.md
```

## License

Portfolio project — use freely for learning and demonstration.
