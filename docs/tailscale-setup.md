# Tailscale Setup — Always-On Backend Access

Status: **blocked on inputs** (see "Open decisions" below). This doc is the
runbook to execute once those inputs are available.

## Goal

Backend (LUS-4) reachable at a stable Tailscale hostname/IP, no dynamic DNS,
no port-forwarding.

## Prerequisites (not yet available)

1. **Target host** — the machine that will run the backend persistently.
   Candidates: a VPS (Hetzner/DigitalOcean/etc.), a home PC/NAS, a Raspberry
   Pi, or this dev machine repurposed as a host. Not yet decided.
2. **Tailscale account** — sign up at https://tailscale.com (SSO via Google/
   GitHub/Microsoft, or email). Free tier (Personal plan) covers this use
   case. Account creation requires a human — an agent should not create
   third-party accounts under the user's identity.
3. **Admin/root access** on the target host to install the client.

## Setup steps (run once prerequisites exist)

### 1. Install client on the backend host

- **Linux:** `curl -fsSL https://tailscale.com/install.sh | sh`
- **Windows:** download installer from https://tailscale.com/download/windows
- **macOS:** `brew install tailscale` or App Store app
- **Docker:** official `tailscale/tailscale` image, or run as a sidecar

### 2. Authenticate and bring the node up

```
sudo tailscale up
```

Follow the printed login URL, sign in with the Tailscale account. For
unattended/headless setup, generate a reusable auth key in the Tailscale
admin console (Settings → Keys) and use:

```
sudo tailscale up --authkey=tskey-xxxxx --ssh
```

### 3. Fix the hostname (avoid it drifting)

```
sudo tailscale set --hostname=lusortipse-backend
```

Rename in the admin console (https://login.tailscale.com/admin/machines) if
preferred. This is the stable name — e.g. `lusortipse-backend.tailXXXX.ts.net`
— that never changes even if the host's public IP does.

### 4. Enable MagicDNS (recommended)

Admin console → DNS → enable MagicDNS. Then the backend is reachable at
`http://lusortipse-backend:<port>` from any device on the same tailnet,
no IP tracking needed.

### 5. Lock down access (recommended before going further)

- Enable **Tailscale ACLs** (admin console → Access Controls) to restrict
  which devices/users can reach the backend node and on which ports.
  Default-deny, then allow only the Android app's tag/device and any admin
  devices.
- Consider **key expiry disabled only for this specific node** (Settings →
  Machines → disable key expiry) so the always-on server doesn't drop off
  the tailnet after 180 days requiring re-auth.

### 6. Verify

```
tailscale status
tailscale ip -4
```

From another device on the tailnet: `curl http://<hostname>:<port>/health`
(health endpoint from LUS-4).

### 7. Document the address

Once live, record here:

- Tailscale hostname: `_______________.ts.net`
- Tailscale IPv4: `100.x.x.x`
- Backend port: `_______`

## Open decisions (need a human to answer)

1. Which machine hosts the backend long-term?
2. Do you have (or want to create) a Tailscale account? Personal/free tier
   is sufficient for one node + one Android client.
3. Should this wait until LUS-4 (backend server) has a running server to
   expose, or set up the empty host in parallel?

## Why this can't be finished by an agent alone

- No backend server is deployed yet (LUS-4 still in progress) — there is
  nothing running to make "reachable" yet.
- No target machine has been designated as the persistent host — this
  agent's own execution environment is ephemeral, not a long-lived server.
- Tailscale is a third-party account-gated service; creating the account or
  running interactive `tailscale up` login requires a human in the loop.
