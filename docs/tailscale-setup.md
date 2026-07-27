# Tailscale Setup — Always-On Backend Access

Status: **done**. Tailscale is installed and running across the user's
tailnet; the backend's designated host has a stable, verified node address.

## Goal

Backend (LUS-4) reachable at a stable Tailscale hostname/IP, no dynamic DNS,
no port-forwarding.

## Confirmed setup (verified 2026-07-27)

- **Tailnet:** `fabianmertens200@gmail.com` (tailnet domain `tail7d3a29.ts.net`)
- **MagicDNS:** enabled
- **Backend host:** `vps-53d4c12f-1` — Linux VPS, online, matches the deploy
  target in `backend/deploy/claude-backend.service`
  (`WorkingDirectory=/opt/lusortipse/backend`, `User=lusortipse`).
- **Stable Tailscale address:**
  - Hostname: `vps-53d4c12f-1.tail7d3a29.ts.net`
  - Tailscale IPv4: `100.75.22.105`
  - Tailscale IPv6: `fd7a:115c:a1e0::c833:166a`
  - Backend port: `8000` (per systemd unit `--port 8000`)
  - Reachable now: verified with `tailscale ping vps-53d4c12f-1` (pong via
    DERP fra + direct UDP)
  - Key expiry: 2027-01-21 (not expiring soon; re-check before then)
- **Dev machine** (where this repo's workspace lives): `desktop-de8c6iv` at
  `100.81.138.106` / `desktop-de8c6iv.tail7d3a29.ts.net` — online, also on
  the tailnet, useful for local dev/testing against the backend.
- Other tailnet members present: `a35-von-fabian` (Android, offline —
  candidate for LUS-7), `cachyos-x8664` (Linux, offline), `vps-53d4c12f`
  (older/replaced VPS node, key expired — superseded by `vps-53d4c12f-1`).

Once LUS-4 deploys the FastAPI app to `vps-53d4c12f-1`, it will be reachable
tailnet-wide at:

```
http://vps-53d4c12f-1.tail7d3a29.ts.net:8000
```

No dynamic DNS, no port-forwarding needed — MagicDNS handles the name, and
the Tailscale IP/hostname stay stable regardless of the VPS's public IP.

## Verification performed by this run

```
tailscale status          # confirmed 5 nodes in tailnet, all with stable 100.x.x.x IPs
tailscale ping vps-53d4c12f-1   # pong via DERP(fra) + direct, 12-13ms
```

`tailscale ssh` to the VPS hit a host-key strict-checking prompt from this
client — not a Tailscale connectivity problem, just an unaccepted SSH host
key. Deploying/verifying the actual backend service on that box is LUS-4's
scope, not this issue's.

## Remaining hardening (optional, not blocking "always-on reachable")

- **ACLs**: default tailnet ACL currently allows all tailnet members to
  reach all nodes. Once the Android app (LUS-7) is the only client that
  should reach the backend, consider tightening ACLs (admin console →
  Access Controls) to restrict port 8000 to the Android device's tag.
- **Key expiry**: `vps-53d4c12f-1`'s node key expires 2027-01-21. For a
  true "no maintenance" always-on setup, disable key expiry for this node
  specifically (admin console → Machines → vps-53d4c12f-1 → disable key
  expiry) so it never silently drops off the tailnet.
