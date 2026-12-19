# P3C setup

What is verified is marked **[done 2026-12-16]**. The rest is the procedure to follow, with what to write down.

## Connecting to the printer (start here)

The printer runs in **LAN-only mode** (since 2026-12-18): it talks only to its own network, and everyone
connects the same way, with the access code. Bambu's cloud and the Handy phone app no longer reach it.
**Developer mode is on** (switched on with LAN-only, 2026-12-18): the printer accepts unsigned local commands.
The local video stream is on as well.

**After switching to LAN-only, restart Bambu Studio and add the printer from the LAN list.** A Studio that was
running before the switch said the job was sent and the printer failed it at once; after a restart the same job
printed (2026-12-19). No storage card is needed: the printer has none and keeps the job in its own storage.

| You want to | On the printer's network | Anywhere else |
|---|---|---|
| Send, start, watch the camera | Bambu Studio, Device tab: the printer appears by itself; enter the access code. No Bambu account needed | over a VPN (private network link) that reaches the printer's network: add the printer by IP address and access code (untested) |
| Read status and loaded materials from a terminal or an agent | `uv run workshop-print status` | the same command, over the VPN |

Before 2026-12-18 the printer was bound to a Bambu account: someone with the access code but without that
account could not connect from Studio, because local commands are locked while cloud-bound, and Bambu cannot
share one printer with a second account (BambuStudio issue #11001, June 2026). That is why it went LAN-only.

**To watch the camera** use Bambu Studio's Device tab, or without Studio `workshop-print camera` (a desktop window) or
`workshop-print web` (a page for a phone, over Tailscale): [`camera.md`](camera.md).

### What you need

1. **Bambu Studio 02.09.02 or newer** (older versions do not know the P3C).
2. **The printer's IP address, serial number and access code.** They are deliberately not in this repo. They are shown on the printer's screen in the network settings, and Bambu Studio keeps
   them in `~/Library/Application Support/BambuStudio/BambuStudio.conf` (under `access_code`). Put them in
   `printers.toml` as shown under "Credentials" below.

```sh
uv sync --extra printer
uv run workshop-print status       # IDLE or RUNNING, temperatures, whether local commands are locked
uv run workshop-print materials    # tools and spools
```

From another network, the same commands work through a VPN that routes to the printer's address (tested
2026-12-16 with a Tailscale subnet route: a machine on the printer's network passes traffic on). The printer
answers on TCP 8883, 990, 6000, 3000 and 3002. How that network is set up is not kept in this repo.

### If it does not connect

| Symptom | Likely cause |
|---|---|
| `cannot reach <address>:8883 (timed out)` | wrong address in `printers.toml` (the printer may have got a new one from the router), the printer is off, or you are on another network without the VPN |
| `printer refused the connection` | wrong access code (it can be regenerated on the printer's screen) |
| `no status report ... (serial number wrong?)` | wrong serial number in `printers.toml` |
| Studio does not list the printer from another network | expected: its automatic discovery does not cross networks. Add it by IP address |

## Software on the Mac

- **Bambu Studio 02.09.02.65** in `/Applications/BambuStudio.app`. **[done 2026-12-16]** The P3C needs
  02.09.02 or newer. Selected presets: `Bambu Lab P3C 0.4 nozzle`, `0.20mm Standard @BBL P3C`,
  `Bambu PLA Basic @BBL P3C`.
- The command line is the same binary: `/Applications/BambuStudio.app/Contents/MacOS/BambuStudio --help`.
  Run it from a scratch directory: every run, even `--help`, drops a `result.json` in the current directory.
- `uv sync --extra printer` installs `paho-mqtt`, which `workshop-print status` and `materials` use.
- OrcaSlicer stays installed for the Neptune only.

## Network and pairing

1. Put the printer on the Wi-Fi from its screen. Give it a fixed address in the router (a DHCP
   reservation: the router always hands the printer the same IP), so the address in the config stays right.
2. In Bambu Studio's Device tab, bind the printer. Record here whether it was bound through a Bambu account
   (cloud) or in LAN-only mode (the printer talks only to the local network).
3. On the printer's screen, find the network settings and write down:
   - the IP address;
   - the serial number (also on the back label; P3C serials start `331`);
   - the **access code** (an 8-character password for local connections);
   - whether **LAN-only mode** and **Developer mode** exist in the menu, and their state.

Recorded 2026-12-16: the printer is bound to a Bambu account (jobs arrive as `cloud`), it is **not** in
LAN-only mode, and local reading works anyway with the access code. Bambu Studio keeps the serial and access
code in `~/Library/Application Support/BambuStudio/BambuStudio.conf` (`access_code`), and the address shows in
its Device tab; `printers.toml` was filled from there. The address and serial are deliberately not in this
repo. Developer mode was off then (read from the status report); since 2026-12-18 the printer is LAN-only with
Developer mode and the local video on. Not recorded: a DHCP reservation.
Developer mode matters because on Bambu's other printers, since the 2025 "authorization control" firmware,
third-party programs can read status without it but cannot start prints or change settings without it.

## Credentials (never in git)

```sh
mkdir -p ~/.config/workshop && chmod 700 ~/.config/workshop
cat > ~/.config/workshop/printers.toml <<'TOML'
[bambulab-p3c]
host = "192.168.x.x"
serial = "331..."
access_code = "........"
TOML
chmod 600 ~/.config/workshop/printers.toml
uv run workshop-print status
```

`workshop-print` refuses a file other users can read. Set `WORKSHOP_PRINTERS` to use another path. Do not paste
the access code into a chat, a commit or a log; if it leaks, change it on the printer's screen.

## Firmware

Record the version here with the date whenever it changes, and re-run the checks in
[`automation.md`](automation.md) after an update: Bambu has changed local access in firmware updates before.
Update when a person decides to, not automatically during a job week.

| Date | Firmware | Note |
|---|---|---|
| 2026-12-16 | 01.01.00.00 | read from the status report |
| 2026-12-16 | updated by the owner; number not recorded | The report says `UPGRADE_SUCCESS` but only carries the version while an update is on offer. Read it off the screen. Reading still works; Developer mode and local video still off; the `fun` field gained one bit (`10021F…` to `14021F…`) |

## Recovery

Not written yet; nothing has gone wrong yet. Add each real incident here with its date: what the screen
showed, the error code (HMS code, Bambu's "health management system" number) and what fixed it. Bambu's
wiki lists the codes ([`reference/`](reference/README.md)).
