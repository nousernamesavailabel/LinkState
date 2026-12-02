# LinkState Changelog

All notable changes to LinkState (formerly NetTest) are documented here.
Entries for releases before the rename keep the NetTest name.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [Unreleased]

---

## [2.3.8] - 2026-12-02

### Fixed
- **Outages were close to invisible on the dashboard charts.** A run that lost every ping, or that failed outright (for example when the controller couldn't resolve the destination), was left off the latency chart, and the line was drawn straight across the gap. A five-hour outage looked like a quiet stretch at normal latency. Now the line breaks at each outage, and every per-path chart shades outage periods red.
- **A run with 100% packet loss showed as passed.** It now counts as failed in the results table, path badges, Status column and summary counts.
- **The 3d and 7d charts showed the wrong data.** Points were placed by time of day only, so runs from different days at the same time overwrote each other. The charts now use a real time axis that spans the whole selected window.

### Added
- A packet loss chart in the per-path view, also included in the executive summary export. Runs that failed outright are plotted at 100%, and hovering over a point shows why the run measured nothing.
- The overview's Loss column turns red, with a ⚠, when any run in the selected window lost every probe. Its tooltip gives the number of those runs. The latency sparklines break and shade at outages too.

---

## [2.3.7] - 2026-11-29

### Security
- **A config.yaml that failed to load left the dashboard open to everyone as admin.** A YAML mistake, a missing section or an unreadable file made the dashboard behave as if login were turned off. It now locks instead: every page shows a maintenance notice and every API call returns 503 until the file is fixed. The notice gives the error type and line number. The full error is in `journalctl -u linkstate-web`, and the notice never shows the file's contents. Once the file is fixed, the next page load picks it up without a restart.

### Fixed
- Turning plain HTTP on or off under Config → HTTPS logged a false "Couldn't restart linkstate-web" error even though the restart worked.

---

## [2.3.6] - 2026-11-29

### Fixed
- **The Plain HTTP (port 8080) option under Config → HTTPS stayed disabled after upgrading to 2.3.5.** It said the service file still forced :8080 open even when it didn't. The check matched a comment in the new service file. It now reads only the service's start command.

---

## [2.3.5] - 2026-11-29

### Security
- **The service user could become root.** Its sudoers entry allowed `dpkg`, `tee`, `ln` and `rm` with any arguments. It now allows only the exact `systemctl` commands the dashboard uses. The dashboard no longer writes the nginx site file itself; if the file is missing it says to run `sudo ./install.sh --upgrade`. Agents onboarded from now on get a narrower sudoers entry too (`dpkg` plus their iPerf3 service restarts).
- **The installer and rollback script trusted files the service user controls.** They ran the venv's Python and pip as root, and wrote through paths in the app directory. Those steps now run as the service user, and the systemd units are installed from the release bundle.
- **`config.yaml` could be readable by every user on the host.** It holds the RADIUS shared secret, the session signing secret and SSH passwords. Every save now writes it with mode 0640. The services fix a readable file at startup, and the installer sets the mode on every upgrade. New files the services create are no longer readable by other users. A fresh install gets a random `session_secret`, and the example placeholder is never used to sign sessions.
- **Plain HTTP on port 8080 can be turned off.** The new **Plain HTTP (port 8080)** option under Config → HTTPS makes gunicorn listen on localhost only, leaving nginx's HTTPS as the only way in (`controller.web_listen: localhost`). It can only be turned off from a page loaded over HTTPS. While it's off, stopping nginx is refused.
- **Logins over HTTPS get a Secure session cookie.** It's named `ls_session`, so HTTPS sessions start fresh once after the upgrade.
- **Forwarded client addresses can no longer be faked on port 8080.** `X-Real-IP` and `X-Forwarded-Proto` are trusted only from nginx. The login rate limit now counts each browser separately, so one person's failed logins no longer lock everyone out of HTTPS.

### Upgrading
Upgrade with `sudo ./install.sh --upgrade` from the release bundle. A web update can't install the new sudoers entry or service files. The Plain HTTP option stays disabled until the installer has run.

---

## [2.3.4] - 2026-11-27

### Fixed
- **The dashboard's Next Run countdown was wrong.** It guessed from the newest result plus the interval and stagger, but the scheduler runs on fixed clock times (:00, :15, :30…) in the configured timezone. The server now works out the actual next run, including business hours and both schedule tiers, and the card shows which tier is next.
- **Full-suite runs lost most of their paths when both tiers were due at once.** The full suite and latency-only runs raced for each path, and the full suite skipped every path latency-only reached first, so most throughput tests never ran. Latency-only now skips those times, since the full suite runs the latency tests too.

---

## [2.3.3] - 2026-11-26

### Fixed
- **Bidirectional throughput reported the wrong RX.** With `--bidir`, the RX figure came from the upload flow's receive rate instead of the download flow, so every bidir run's RX was wrong. A run whose upload stalled showed RX 0 Mbps when the download flow had carried 14 Mbps. RX now comes from the download flow.
- **A direction that moved no data was graphed as 0 Mbps.** When iPerf3 connects but a flow stalls and transfers nothing, that direction is now stored as empty (`null`) and the run's error says it stalled, so it is no longer plotted or averaged as a measurement. If only one side of a bidir run stalls, the other side is kept.
- **Upload throughput overstated stalled or lossy links.** Upload (and bidir TX) used the sender's figure, which counts data written out but never delivered. It now uses what the receiving end got, as download already did. On healthy links this lowers figures by about 2%; on lossy links by much more.
- **Jitter runs where every UDP packet was lost stored 0 ms jitter**, which read as a perfect link. They now fail with an error saying UDP to the host is dropped.
- **MTR hops with no replies were stored as 0 ms**, which drew them at 0 ms on the compare page's hop chart. They are now stored as empty and shown as "—" in the hop tables.
- The TUI's throughput summary no longer mixes bidir figures into the upload/download columns, matching the web dashboard.
- The CLI results summary no longer crashes on runs that tested more than one direction.

Results recorded before this release are corrected when read, using the raw iPerf3 output saved with each run. Nothing on disk is rewritten.

---

## [2.3.2] - 2026-11-26

### Fixed
- **Jitter tests where UDP was blocked failed with a misleading error.** When the iPerf3 server accepted the test over TCP but no UDP reply came back (for example, a firewall or port-forward that only allows TCP 5201), the jitter test reported "iPerf3 UDP produced no JSON … Is iperf3 installed?". iperf3 waits 30 seconds for that UDP reply, and the controller stopped the client at the same moment, before it could report why. The jitter client now gets at least 40 seconds, and the error says that UDP to the host and port is blocked even though TCP worked, and to allow UDP on the port. Throughput time limits are unchanged.

---

## [2.3.1] - 2026-11-26

### Fixed
- **Latency runs where every ping (or TCP probe) was lost pulled average RTT down.** These runs were stored with an RTT of 0 ms, which was then counted in average latency (dashboard summary, per-segment averages, TUI) and plotted as 0 ms on the latency chart. They now store no RTT (`null`) and are left out of RTT averages and charts. They still count as 100% loss in packet-loss averages. Results recorded before this release with a 0 ms RTT and 100% loss are handled the same way.
  - The run tables show "—" instead of 0.0ms for these runs. The per-hop "Δ from prev" is shown only when both hops returned an RTT; before, a hop with no replies counted as 0 ms, which inflated the next hop's delta.
  - The CLI prints "no replies" for these runs, and the path log reports a hop with no replies instead of a delta.

---

## [2.3.0] - 2026-11-25

### Added
- **Web Server device type** (`type: web_server`). Like Switch/Router, it has no SSH and can only be a path destination; it supports Latency and Traceroute. Web servers often drop ping, so latency can be measured by timing TCP handshakes (SYN → SYN-ACK or RST) to the server's port with `mtr --tcp`. This uses the `mtr-tiny` package onboarding already installs and needs no root on the agent.
  - Per-agent `tcp_port` (default 443) and `latency_method`: `auto` (ping if the server replies, otherwise TCP; the default), `tcp` or `icmp`.
  - Traceroute to a web server uses TCP SYNs to the same port unless `latency_method` is `icmp`.
  - New `test_params.latency.tcp_probe_count` (default 20). TCP probes go out at one per second, so 20 probes take about 20 seconds.
  - Latency results now record `method` (`icmp`/`tcp`) and `tcp_port`. The dashboard marks TCP-measured latency with a "TCP" tag.
- RADIUS logins now log how the account type was chosen: `auth` logs at INFO whether the admin value, the read-only value or the default role was applied, and which values arrived. With debug mode on, `debug-dashboard.log` also lists every attribute in the Access-Accept, and the raw hex and decoded string of each instance of the role attribute (`Class`/`Filter-Id`). Vendor-specific and unknown attributes are logged by type and length only, because they can carry key material such as MS-MPPE keys.

### Changed
- Paths whose destination can't run Throughput (Switch/Router, Web Server) now show Throughput direction disabled, with the reason. Parallel streams is disabled too when neither Throughput nor Latency Under Load can run. The saved values are kept, in case the destination changes back.
- The onboarding wizard adds Switch/Router, Web Server and Agent Not Installed devices directly to the config editor, without asking for admin credentials, since there's no SSH setup to do. `/api/onboard` and the CLI `--onboard` now refuse these types instead of trying to SSH in.
- The ⚡ Test button on Switch/Router, Web Server and Agent Not Installed devices now checks from the controller that the test host is reachable. It pings Switch/Routers, pings Web Servers and connects to their TCP port, and connects to the iPerf3 port on Agent Not Installed devices. Before, it tried an SSH login, which can't work for these types.
- RADIUS role values have trailing NUL padding stripped before they are compared.

### Fixed
- **Controllers upgraded to 2.2.0 from the web UI gave every RADIUS user admin rights, whatever `Class` or `Filter-Id` the server returned.** The web updater skipped the whole `config/` directory, so the controller kept the old RADIUS dictionary, which doesn't define `Class` or `Filter-Id`. The role attribute was never found and every user got the default account type. Upgrades with `install.sh` weren't affected.
  - The RADIUS dictionary now lives in `core/radius_dictionary`, which every updater replaces, so this release fixes affected controllers however it's installed.
  - The web updater now skips only `config/config.yaml`, as `install.sh` does, so other files the release ships in `config/` (such as `config.example.yaml`) are updated too.
- Web updates and rollbacks now check that the services actually restarted. Previously the result of `systemctl restart` was ignored, so a refused `sudo` or a missing unit still showed "✓ done" while the old code kept running.
  - If the scheduler can't be restarted, the job stops before restarting the web service. It shows the error and the command to run on the controller.
  - If the web service can't be restarted, the job fails with the error and the command to run.
  - The Config page no longer shows "✓ done" and reloads after a failed update or rollback. After a successful one, it waits for the web service to come back before reloading, instead of reloading after a fixed 5 seconds.
  - Restarts use `sudo -n`, so a missing sudo rule fails at once instead of waiting for a password.
  - A failed scheduler restart after a config save is now logged with the command to run.
- "Push key to all agents" now skips every device type the controller doesn't SSH to. It was meant to skip Switch/Routers but checked the old `svi_adjacent` type name, which is renamed when the config loads, so it skipped nothing. Pushing a key to a single device without SSH is now refused with an error.
- Config export now includes each Agent Not Installed device's `iperf3_port`. Before, imported devices fell back to the default port.

---

## [2.2.0] - 2026-11-24

### Added
- **Read-only accounts.** Every account is now either an admin (full access, as before) or read-only. Read-only accounts can view the dashboard, results, traceroutes and job output, compare runs, export CSV and summaries, and run the browser speed test. They can't run or abort path tests, clear results, edit notes/tags, or open Config, and the controls for those are hidden. The server enforces this centrally: any request that changes state, and any Config, SSH, package, HTTPS, update or import/export endpoint, is refused with 403 for read-only sessions.
  - Local users get an account type (`role: admin | readonly` in `config.yaml`; existing users default to admin). Set it when adding a user in Config → Auth, or change it from the user list. You can't remove the last local admin, or make them read-only, while local login is in use.
  - RADIUS users get their account type from the Access-Accept: return `Class` or `Filter-Id` (configurable) set to `linkstate-admin` or `linkstate-readonly` (also configurable). Users with neither value get `radius_default_role`, which is `admin` so existing RADIUS users keep full access. Set it to `readonly` so only users the server marks as admins get full access.
  - The local fallback login used while RADIUS is unreachable uses the local user's account type.
- `GET /api/schedule`, which the dashboard's next-run countdown now uses instead of reading the whole config.

### Changed
- Local users' account types take effect immediately. Changing a user's type, or removing the user, applies to their open sessions on the next request.
- Sessions from before this change have to log in again once.

---

## [2.1.0] - 2026-11-19

### Added
- **Branding** (Config → Branding, or a new `branding:` section of `config.yaml`):
  - The controller name (`controller.name`) now appears in the header of every page and in browser tab titles. It was documented as the header name but wasn't used.
  - Organization name, shown on the login page and executive summaries.
  - Logo and favicon uploads. The logo replaces the header wordmark on every page and the login page, and heads executive summaries. Images are stored in `config/branding/`, which upgrades, web updates and rollbacks leave alone. The image type is checked from the file's content, and SVGs are served so they can't run script.
  - Accent colour for links, buttons and highlights, with a live preview and a warning when it would be hard to read. Status colours don't change.
  - Login notice shown above the login form, e.g. an authorized-use or consent banner, with an option to require users to tick "I accept" before logging in. The server enforces the tick.
  - Executive summaries get a branded header (logo or organization name, controller name), an accent rule, an optional custom footer line and a "generated by" line.

### Changed
- Page colours are defined once in `web/static/theme.css` instead of in each page, and every page uses the same CSS variable names.
- The login page no longer says "RADIUS authentication" whatever the login method is.

### Fixed
- The dashboard, Config, Compare, Speed Test and login headers still said "NETTEST".
- A few colours on the Config and dashboard pages referred to CSS variables that didn't exist on that page (`--ye`, `--border`, `--tx`), so some amber text and borders fell back to the default colour.
- The login page put the `next` URL and error message into the page without HTML-escaping them, so a crafted login link could inject markup into the page.

---

## [2.0.0] - 2026-11-19

### Added
- Agents, the onboarding wizard, the RADIUS server and self-signed certificates now accept a hostname or FQDN anywhere an IP address was used, as well as IPv6 addresses. The config fields keep their names (`host_mgmt_ip`, `host_test_ip`), so existing configs work unchanged.
- Hostnames are resolved on the controller at the start of each path run, and every test in that run targets the resulting IP, so agents don't need working DNS. The resolved IP is saved with each result (`destination_addr`, alongside the configured `destination_test_host`) and shown as `name (ip)` on the dashboard and Compare page, so history still makes sense if the name later points somewhere else. A name that won't resolve fails the run straight away with a clear error, before any SSH session or iPerf3 lock is taken.
- Two optional per-agent settings (Config → Agents): **Address family** (`address_family: ipv4 | ipv6 | auto`, default `ipv4`) chooses which address a name resolves to, and **Resolve names on** (`resolve_on: controller | agent`, default `controller`) lets the source agent resolve the test host itself, for split-horizon DNS. In agent mode ping, iPerf3, mtr and traceroute are pinned to the chosen family with `-4`/`-6`.
- **Resolve** button on each agent (Config → Agents) shows what its hosts resolve to from the controller.
- `install.sh` adds the controller's hostname and FQDN to the self-signed certificate alongside its IP.
- Green/amber/red health thresholds (latency, packet loss, jitter, throughput, bufferbloat) are now configurable in a new `thresholds:` section of `config.yaml` or under **Config → Thresholds**. They used to be hard-coded. Configs without the section keep the previous dashboard values. The thresholds are exported and imported with test parameters.

### Changed
- **NetTest is now LinkState.** The product name, dashboard, TUI, scripts and docs use the new name, and so does everything on the host. The app directory is now `/opt/linkstate`. The service user and group are `linkstate`. The systemd units are `linkstate`, `linkstate-web` and `linkstate-iperf3@`. The sudoers entry is `linkstate-restart` and the nginx site is `linkstate`. The SSH key is `.ssh/linkstate_key` and the certificate is `ssl/linkstate.*`. Release bundles are `linkstate-vX.Y.Z.tar.gz`, and installer environment variables use `LINKSTATE_*` instead of `NETTEST_*`.
- `sudo ./install.sh --upgrade` migrates an existing NetTest install in place:
  - The directory moves, and the user and group are renamed with the same UID and GID.
  - The old units, sudoers entry and nginx site are replaced.
  - The key and certificate file names change. Their contents don't.
  - Paths in `config.yaml` are updated. The previous file is kept as `config.yaml.pre-linkstate`.

  The web-UI updater can't migrate because it doesn't run as root. A controller updated that way keeps working under its NetTest names, and Config → Updates shows how to finish the migration.
- New agents are onboarded with the `linkstate` user. Agents onboarded under NetTest keep logging in as `nettest` (pinned per agent during migration) and keep their `nettest-iperf3@` service, which tests still detect and use. Re-onboarding an agent replaces both and moves it to the `linkstate` user. The old `nettest` user is left on the agent.
- Config export bundles name the key `linkstate_key`. Bundles exported by NetTest still import.
- Host fields are validated (IPv4, IPv6 or RFC 1123 hostname) when the config is saved, on onboarding and on bundle import. Invalid values in an existing `config.yaml` are logged as warnings rather than stopping the controller, so they can still be fixed from the dashboard.
- iPerf3 test locks (`run/locks/`) are now keyed by agent ID instead of host string, so one agent always gets one lock however its host is written. Lock files are named `iperf-agent-<id>.lock`; the old per-host files are no longer used and can be deleted.
- Hosts are shell-quoted in every test command sent to agents.
- The TUI now uses the same thresholds as the dashboard. Its old built-in latency cut-offs (20/80 ms) are replaced by the configured values (default 15/50 ms).

### Fixed
- Traceroute reported "did not reach destination" for a destination given as a hostname, because it only matched the hop list against the configured string. It now matches the resolved IP (or the address traceroute itself reports). Traceroute output with IPv6 hops is now parsed too.
- Generating a certificate with a hostname in **Additional IPs** failed, because every entry was written as an `IP:` SAN. Entries are now `IP:` or `DNS:` as appropriate, and the Common Name is always included in the SAN list (browsers only check the SAN list).
- MTU discovery to an IPv6 destination now subtracts the 40-byte IPv6 header instead of the 20-byte IPv4 one.
- Pushing packages to an agent from Config → Packages used the default SSH user even when the agent had its own `username` set.

## [1.3.1] - 2026-11-03

### Changed
- Speed Test download and upload results now leave out the first 25% of each test, while TCP connections are still speeding up, so they report the steady-state speed. Each direction runs 12 s instead of 8 s. The live readout and **peak** are now the speed over the last second; before, they were the average since the test started.
- Speed Test ping is now the median of 20 samples, after one warm-up request that isn't counted. Before, it was the minimum of 10. Where the browser supports it, each sample is timed from when the request is sent to when the response starts, so time spent queued in the browser isn't counted.
- Bufferbloat now compares median ping under load (taken after the ramp-up) with median idle ping, and is never negative. Before, it compared average loaded ping with the idle minimum, which could give impossible negative results.
- Speed Test uploads now send 16 MB bodies instead of 800 KB and count bytes as they are sent, so the link doesn't sit idle between requests. The server's per-request upload cap went from 2 MB to 32 MB.

### Fixed
- Speed Test download and upload timing now stops at the test deadline. Before, it also waited for the background ping loop to finish, which made results read about 5% low.

## [1.3.0] - 2026-09-29

### Changed
- iPerf3 now runs as a persistent service (`nettest-iperf3@<port>`) on every agent and on the controller, instead of being killed and restarted on the destination before every test. Onboarding installs and enables it; `install.sh` does the same on the controller, and `uninstall.sh` removes it. Tests check that the server is listening, and if it is stuck "busy" or refusing connections they restart it once and retry. This saves the few seconds each test spent killing and restarting the server. The service runs as its own throwaway user, so the tests' cleanup can't kill it.
- Agents onboarded before this change keep working: each test still starts a temporary server there. Re-onboard them to install the service. On the Config page, installed agents without the service show a **NEEDS RE-ONBOARD** badge (or **IPERF3 DOWN** if the service isn't listening), and the agent test reports the service state.
- The agent sudoers entry now allows restarting the iPerf3 service for each configured iPerf3 port.

### Added
- **RX Mbps** column in the Path Overview table (All paths). It shows the average download throughput over the selected window, next to TX Mbps.
- **↻ Re-onboard** button on each installed agent (Config → Agents). It re-runs onboarding with only the admin credentials to enter. The agent's IP, label, ID and type are taken from the saved config and can't be changed, and its config entry is left as it is. Use it to install the iPerf3 service on existing agents, or to repair an agent's packages, SSH key or sudoers.

### Security
- 17 dashboard routes that didn't check the login now require it: results, summaries and exports, clearing results, starting test runs, job status/logs/live streams (which include onboarding output), the agent SSH test and the `/live` page. Previously anyone who could reach the dashboard could use them without logging in, even with RADIUS or local login turned on. Only `/login`, `/logout` and static files stay public.
- The dashboard session cookie is now `SameSite=Lax`, so another website can't use a logged-in browser to start test runs, clear results or change config. Chrome already did this by default; Firefox and Safari did not.

### Fixed
- Latency under load now fails (and is retried later) when its load stream hits a busy iPerf3 server. It previously went on to measure "loaded" latency on an idle link.

## [1.2.6] - 2026-09-28

### Fixed
- Failure of one iPerf test no longer causes all to fail and not be recorded. 

## [1.2.5] - 2026-09-24

### Security
- `install.sh --upgrade` no longer leaves a copy of the controller's private SSH key in `/tmp` if the upgrade fails partway. The key is backed up before the file sync and restored afterwards if missing; a failure in between left the backup in `/tmp/nettest-key-backup-<pid>`. The backup folder is now created with `mktemp` (private, unpredictable name) and removed whenever the script exits, successfully or not.

### Fixed
- Throughput, jitter and latency-under-load tests failed when two paths sharing an agent ran at the same time (e.g. Run All, or scheduled paths still running when the next one starts). Each iPerf3 test begins with `pkill -9 -f iperf3` on its destination, which killed the other path's iPerf3 server — or its client, when that agent was the other path's source — showing up as "control socket has closed unexpectedly", "Connection refused", or "iPerf3 UDP produced no JSON". iPerf3 tests now hold a per-agent lock on both endpoints (`core/host_locks.py`, `flock` files in `run/locks/`, shared by the scheduler, the dashboard and CLI runs by any user), so a test waits for any other path's iPerf3 test on either agent to finish first. The wait is logged and can be aborted. Tests that don't use iPerf3 are unaffected.
- Run All started every path in the same instant. It now staggers them by `schedule.stagger_seconds`, like scheduled runs; a staggered job shows as queued and can be aborted before it starts.
- A job's live log in the dashboard also collected every other concurrently running job's log lines. Each path job's log now only keeps its own.
- An SSH session to an agent could start out one command behind: every command returned the previous command's output, so the first test failed with "Could not read ping results" and later tests parsed the wrong output (e.g. ping output inside a jitter test). Netmiko's login matched a `$`/`#` in the login banner as the prompt, leaving a real prompt unread for the first command to pick up; more likely when the agent is slow to log in. Each connection now echoes a unique marker and reads through its output and the following prompt before running any test.
- A path run was reported as PASSED (✓ / OK in the dashboard, TUI and CSV export) even when some or all of its tests had failed. The run's `success` flag only means both agents were reached; failed tests are listed in its error. Such runs now show as "COMPLETED WITH ERRORS" in the log (with the failed tests listed), ⚠ / PARTIAL in the dashboard, `!` in the TUI and `PARTIAL` in the CSV export, and are no longer counted as successful in the summary stats. The summary API has a new `partial` count.
- Latency under load stored idle 0.0ms / loaded 0.0ms when the source got no ping replies, and a loaded 0.0ms (read as a large improvement) when all pings were lost under load. With no baseline replies the test now fails before saturating the link; with no replies under load it stops the load, skips the MTR trace and fails with the baseline in the message.
- A path's latency summary showed "avg 0ms max 0ms" when every ping was lost; it now says there were no replies.
- A throughput, jitter or latency-under-load test that was retried after "server busy" and then succeeded still left its busy error on SSH-reachable destinations, so the run counted as having failed tests. For agent-not-installed destinations, a retry that failed again with "busy" had its error silently dropped. A test's old error is now cleared just before it is retried, so the retry's own outcome is what gets recorded.
- The standalone live output page (`/live?job_id=…`) never showed any output. Its page is a Python string, which turned the script's `'\n'` into a real line break inside a JavaScript string — a syntax error that stopped the whole script. The string is now raw, which also clears the "invalid escape sequence" SyntaxWarning `web_dashboard.py` printed on start (and that future Python versions will make an error).

## [1.2.4] - 2026-09-24

### Added
- Agents on the same OS release as the controller now onboard offline with nothing uploaded. A release bundle already contains the agent tools and their dependencies, so `install.sh` (fresh installs and `--upgrade`) and Config → Updates now stage them in `packages/bundled/<os>-<version>/` (e.g. `ubuntu-26.04`), replacing the previous bundle's set. On Ubuntu 26.04 that's 46 packages (12MB).
- Air-gapped onboarding reads the agent's OS release and offers bundled packages only to agents whose release matches, so an agent on another release never gets packages built for the wrong one. Packages uploaded via Config → Packages are still offered to every agent, and uploads are never touched by staging.
  - Note: when upgrading from 1.2.3 or earlier through Config → Updates, the old version's updater runs and doesn't stage the agent packages, so they only appear after the next update. To stage them now, upgrade with `sudo ./install.sh --upgrade` from the extracted bundle instead, or run `cd /opt/nettest && sudo -u nettest python3 -m core.agent_packages <bundle>/vendor/debs /opt/nettest/packages` after a web update.

### Fixed
- Onboarding reported every agent tool as "NOT installed" even when it was installed, so air-gapped onboarding always failed, and online onboarding reinstalled tools the agent already had and then warned they were missing. The installed-check (`dpkg-query -f='${Status}'`) printed no trailing newline, so the status landed on the same line as the next shell prompt. Netmiko strips the prompt line from command output, which removed the status with it. The check now ends the status with a newline, and online and air-gapped onboarding share it.

## [1.2.3] - 2026-09-24

### Fixed
- Air-gapped agent onboarding installed packages unreliably. It ran `dpkg -i` on every staged `.deb` in a hardcoded order. That installed or downgraded packages the agent didn't need, left packages half-configured when dependencies didn't line up, and could send the next command before `dpkg` had finished. Onboarding now installs the way the offline controller install does:
  - The staged packages are copied to the agent as a temporary local apt repository, and apt installs only the required tools the agent is missing, by name. apt resolves dependencies from the staged packages and never downgrades anything.
  - apt runs with `--no-remove`. If installing would remove any package on the agent, it stops before changing anything.
  - Onboarding waits for apt to finish (up to 15 minutes, and up to 5 minutes for another apt process such as unattended-upgrades to release its lock).
  - If the install fails, the agent's OS release and apt's actual error output are shown, with the likely cause: a package not staged, packages built for a different OS release, or an install that would remove packages.
  - If copying the packages to the agent fails, onboarding now stops instead of carrying on without them.
- The admin password used during onboarding is now quoted safely. Passwords containing `'` broke the sudo commands. The password also no longer lands in the agent's shell history.

## [1.2.2] - 2026-09-24

### Fixed
- An offline install could remove unrelated packages from the controller. When the target was at an older patch level than the build machine, apt had to upgrade some installed packages (e.g. `python3.14`) to the bundled versions. Packages tied to those at an exact version (e.g. `libpython3.14`) weren't bundled, so apt removed them and everything depending on them (`vim`, `linux-perf`, `ubuntu-server`). Two changes:
  - `make_release.sh` now also bundles every installed package that pins a bundled package to an exact version, plus its dependencies. "Installed" means installed on the build machine, or listed in `NETTEST_TARGET_MANIFEST` (a `dpkg-query -W -f='${Package}\n'` list from a real target). `-dev`, `-doc` and `-dbg` packages are left out. On Ubuntu 26.04 this grows `vendor/debs` from about 28MB to 63MB.
  - `install.sh` runs the offline apt install with `--no-remove`. If installing would remove any package, it stops before changing anything and explains how to fix the bundle.
- On controllers with no internet access, the dashboard graphs never loaded and the status at the top stuck on "connecting..." or "error". The Dashboard and Compare pages loaded Chart.js from a CDN; the missing library made every dashboard refresh fail. Chart.js 4.4.1 now ships in `web/static/chart.umd.js` and is served by the dashboard itself.

## [1.2.1] - 2026-09-23

### Added
- RADIUS server settings (server, port, shared secret, timeout) are now editable under Config → Auth, so RADIUS no longer needs `config.yaml` or a re-run of `install.sh`. The shared secret is never shown; the field starts blank and leaving it blank keeps the saved secret. Port must be 1–65535 and timeout 1–60 seconds, and the login method can't be switched to RADIUS until a server and secret are set.

### Fixed
- Config → Auth showed "Disabled" when RADIUS login was actually active. With `method: ""` in `config.yaml`, the method is inferred from `radius_server` / `local_users`, but the page showed the raw blank value. It now shows the method the dashboard is really using.
- Choosing "Disabled" in Config → Auth didn't turn login off when RADIUS or local users were configured, because it saved a blank method that was then inferred back to RADIUS/local. It now saves `method: none`, which disables login regardless of other auth settings. A blank method keeps its existing inferred behavior, and config exports write `none` instead of a blank so importing them keeps login off.
- Removing the last local user is now blocked whenever local login is the method actually in use, including when it was inferred rather than set explicitly.

### Security
- The Config page's config API no longer sends secrets to the browser: the RADIUS shared secret, `auth.session_secret`, local users' password hashes and the SSH default password are removed from the response (the RADIUS secret and SSH password are reported only as set/not set). Saving from the Config page keeps all of them on disk, and `session_secret` can no longer be changed through the config API.

### Changed
- `install.sh`'s add-local-user step now treats `method: none` like a blank method and enables login.

## [1.2.0] - 2026-09-23

### Changed
- Release bundles are now fully self-contained, so a controller installs with no internet connection. `make_release.sh` downloads every system package and dependency into `vendor/debs` and a wheel for every pinned Python package into `vendor/wheels`, then checks that the wheels install with no index before building. `install.sh` detects the bundled dependencies and uses them without prompting for paths. Set `NETTEST_ONLINE=true` to use apt and PyPI instead.
- Offline system-package installs now run through a temporary local apt repository, so apt installs only the packages the server is missing and never downgrades anything already installed.
- Python dependencies are pinned in `requirements.lock`, generated from `requirements.txt` with `./make_release.sh --lock`. Fresh installs, `install.sh --upgrade`, `rollback.sh` and Config → Updates / rollback in the web UI all install from the lock file, and from the bundled wheels when present, so they no longer need PyPI. `install.sh --upgrade` now syncs Python dependencies from a bundle instead of skipping pip, so a release that adds a dependency can't leave an upgraded controller broken.
- Release bundles now contain only the files the app needs, no longer notes, logs, `__pycache__` or the build script. The bundle is about 44MB instead of 68MB.

## [1.1.4] - 2026-09-22

### Fixed
- The Config → Updates bundle uploader failed with `Unexpected token '<'... is not valid JSON` for any release bundle over 1MB (i.e. every real release). nginx's default `client_max_body_size` (1MB) was rejecting the upload with a 413 HTML error page before it reached the app, and the webui tried to parse that HTML as JSON. Both `install.sh` and the webui's own nginx-config writer now set `client_max_body_size 100M`, and the uploader reports a proper error message instead of a JS parse failure if a non-JSON response comes back.
  - Note: servers already running with the old nginx config won't pick this up through the webui updater itself, since the same 1MB cap blocks the upload of this very fix. Apply it out of band first — either run `sudo ./install.sh --upgrade` from a locally-copied bundle (which always regenerates the nginx config), or manually add `client_max_body_size 100M;` to `/etc/nginx/sites-available/nettest` and reload nginx — after which future webui updates work normally.

## [1.1.3] - 2026-09-22

### Added
- Config → Logging page with timed debug mode (15 min, 30 min, 1 hour, 3 hours). Debug output goes to size-capped `logs/debug-scheduler.log` and `logs/debug-dashboard.log` (viewable and downloadable from the page) and never to the console or `controller.log`. The scheduler and dashboard both honour it, and it survives a service restart until it expires.
- With debug on, SSH commands log elapsed time and their full raw output (escape sequences visible), and Netmiko's channel read/write trace is captured.

### Fixed
- Throughput and UDP jitter iPerf3 clients now run under a remote `timeout` (test duration + 20s). A hung iPerf3 is stopped by the controller and reported as "did not finish within Ns" instead of surfacing as Netmiko's `Pattern not detected: '\$'`.
- A command that never returns to the shell prompt now fails with a message stating how long it waited (`no shell prompt within Ns (waited Xs) running: …`), and says so when the read loop overran its limit and Netmiko discarded the final read.

### Changed
- iPerf3 parallel stream count (`-P`) moved from a single global Test Params setting to a per-path field on Test Paths, since the right count depends on each path's own bandwidth — too many streams on a constrained or policed link causes congestion collapse rather than a useful measurement. It also now drives Latency Under Load's saturation stream count for that path. Duration stays global. Existing paths keep the old global value as their per-path default until edited.

## [1.1.0] - 2026-09-16

### Added
- Terminal UI (`tui.py`) — live-updating dashboard with per-path health at a glance, `--once` snapshot mode, and `--path` focus mode
- Compare Runs page — side-by-side comparison of past test runs
- Speed Test page — on-demand ping/download/upload/MTU probe from the browser
- Result annotations — notes and tags on individual runs, stored as a sidecar JSON store
- `rollback.sh` — restore a previous version from an install-time snapshot
- `make_release.sh` — build a versioned, dependency-vendored release tarball with Python compile validation

### Changed
- Scheduler and path tester internals reworked to support the new comparison and annotation features

## [1.0.0] - 2026-05-18

### Added
- Initial release
- Multi-site network test controller with SSH-based agent execution
- Test types: latency, throughput, jitter, MTU discovery, traceroute, latency-under-load
- Multi-hop path support with per-segment RTT and MTU breakdown
- Web dashboard with live streaming test output
- RADIUS authentication with session management and rate limiting
- Agent onboarding wizard (internet-connected and air-gapped)
- Air-gapped package staging and push via Config → Packages
- Traceroute visualization with forward and reverse hop flow
- MTR hop detail panel for latency-under-load paths
- Sparkline overview grid with per-path trend charts
- HTTPS support via nginx reverse proxy with self-signed cert generation
- SSH key management — import, export, push to agents
- Config export/import as .tar.gz bundle with selective section support
- Config editor UI — agents, paths, schedule, SSH, tests, packages, HTTPS, export/import
- Scheduler with full-suite and latency-only tiers, business hours support
- Results stored as JSONL with 7-day history in web UI
- iPerf3 zombie daemon fix using two-pass kill (pkill + fuser)
- install.sh for fresh install and upgrade with nginx and SSL setup
- systemd service files for scheduler and web dashboard (gunicorn + gevent)

## [1.0.5] - 2026-08-29

## Fixed
- Restored update ui


## [1.0.6] - 2026-08-29

## Added
- Pop out log
- Abort 


## [1.0.12] - 2026-09-10

## Added
- Enhanced scheduler

## [1.0.13] - 2026-09-10

## Added
- Offline installer enhancements

## [1.1.1] - 2026-09-16

## Added 
- Comparison tool
- Local login
- Uninstaller

## [1.1.2] - 1016-09-21

## Added
- Debug mode
