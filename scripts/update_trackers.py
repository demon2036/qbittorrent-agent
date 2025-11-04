#!/usr/bin/env python3
"""
Update qBittorrent trackers from GitHub lists using qbittorrent-api.

Mirrors the simple style of scripts/download_torrents.py: clear CLI, prints,
and defaults to the local WebUI (john/john2036 on localhost:8080).

Features
- Fetch tracker list from GitHub (ngosang/XIU2 or custom URL)
- Apply to global "Automatically add/append trackers" preference
- Append to existing torrents' trackers (skips private torrents)
- De-duplicate and keep order; optional dry-run
"""

import argparse
import sys
from typing import Iterable, List, Set

try:
    import requests
except Exception:
    print("This script requires the 'requests' package. Install with: pip install requests", file=sys.stderr)
    sys.exit(1)

from qbittorrentapi import Client, LoginFailed


SOURCES = {
    # Popular GitHub tracker lists
    "ngosang_best": "https://raw.githubusercontent.com/ngosang/trackerslist/master/trackers_best.txt",
    "ngosang_all": "https://raw.githubusercontent.com/ngosang/trackerslist/master/trackers_all.txt",
    "xiu2_best": "https://raw.githubusercontent.com/XIU2/TrackersListCollection/master/best.txt",
    "xiu2_all": "https://raw.githubusercontent.com/XIU2/TrackersListCollection/master/all.txt",
}


def _unique_keep_order(items: Iterable[str]) -> List[str]:
    seen: Set[str] = set()
    out: List[str] = []
    for it in items:
        if it not in seen:
            seen.add(it)
            out.append(it)
    return out


def fetch_trackers(source: str, custom_url: str | None = None, timeout: int = 20) -> List[str]:
    """Fetch tracker URLs from GitHub or a custom URL and return a clean list."""
    if custom_url:
        url = custom_url
    else:
        if source not in SOURCES:
            raise ValueError(f"Unknown source '{source}'. Valid: {', '.join(SOURCES)}")
        url = SOURCES[source]

    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    lines = [ln.strip() for ln in resp.text.splitlines()]

    trackers: List[str] = []
    for ln in lines:
        if not ln or ln.startswith("#"):
            continue
        if ln.startswith(("udp://", "http://", "https://")):
            trackers.append(ln)

    # De-duplicate while preserving order
    trackers = _unique_keep_order(trackers)
    return trackers


def merge_text_lines(existing: str, additions: List[str]) -> str:
    existing_lines = [ln.strip() for ln in (existing or "").splitlines() if ln.strip()]
    merged = _unique_keep_order([*existing_lines, *additions])
    return "\n".join(merged)


def apply_global_preferences(client: Client, trackers: List[str], replace: bool, dry_run: bool) -> None:
    prefs = client.app_preferences()
    current_enabled = bool(prefs.get("add_trackers_enabled", False))
    current_text = prefs.get("add_trackers", "") or ""

    if replace:
        new_text = "\n".join(trackers)
    else:
        new_text = merge_text_lines(current_text, trackers)

    print("\n[Global] Preparing to update 'Automatically add/append trackers to new downloads':")
    print(f" - Currently enabled: {current_enabled}")
    print(f" - Existing lines: {len([ln for ln in current_text.splitlines() if ln.strip()])}")
    print(f" - Incoming lines: {len(trackers)}")
    print(f" - New total lines: {len([ln for ln in new_text.splitlines() if ln.strip()])}")

    if dry_run:
        print("[Global] Dry-run: not applying changes.")
        return

    client.app_setPreferences({
        "add_trackers_enabled": True,
        "add_trackers": new_text,
    })
    print("[Global] Preferences updated and enabled.")


def apply_to_torrents(client: Client, trackers: List[str], hashes: List[str] | None, skip_private: bool, dry_run: bool) -> None:
    infos = client.torrents_info()

    if hashes:
        wanted = {h.lower() for h in hashes}
        infos = [t for t in infos if t.hash.lower() in wanted]

    if not infos:
        print("[Torrents] No matching torrents found.")
        return

    print(f"\n[Torrents] Processing {len(infos)} torrent(s)...")
    for t in infos:
        thash = t.hash
        name = getattr(t, 'name', thash)

        # Check private flag (best-effort)
        is_private = False
        try:
            props = client.torrents_properties(hash=thash)
            is_private = bool(props.get("private", False))
        except Exception:
            pass

        if skip_private and is_private:
            print(f" - {name} ({thash[:8]}...): private = True, skipped.")
            continue

        # Current trackers for this torrent
        existing = set()
        try:
            tr_list = client.torrents_trackers(hash=thash)
            for tr in tr_list:
                url = (tr.get("url") or "").strip()
                if url:
                    existing.add(url)
        except Exception:
            # If listing fails, attempt blind add
            pass

        to_add = [u for u in trackers if u not in existing]
        if not to_add:
            print(f" - {name} ({thash[:8]}...): no new trackers to add.")
            continue

        if dry_run:
            print(f" - {name} ({thash[:8]}...): would add {len(to_add)} trackers.")
            continue

        try:
            client.torrents_add_trackers(hash=thash, urls=to_add)
            print(f" - {name} ({thash[:8]}...): added {len(to_add)} trackers.")
        except Exception as e:
            print(f" - {name} ({thash[:8]}...): failed to add trackers: {e}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch trackers from GitHub and apply to qBittorrent.")
    parser.add_argument("--source", default="ngosang_best", choices=list(SOURCES.keys()), help="Predefined GitHub source to use.")
    parser.add_argument("--url", default=None, help="Custom URL to a plain-text tracker list (overrides --source).")
    parser.add_argument("--apply", default="both", choices=["global", "torrents", "both"], help="Where to apply the trackers.")
    parser.add_argument("--replace-global", action="store_true", help="Replace global list instead of merging.")
    parser.add_argument("--hashes", nargs="*", help="Limit to specific torrent hashes when applying to torrents.")
    parser.add_argument("--skip-private", action="store_true", default=True, help="Skip private torrents (default: True).")
    parser.add_argument("--no-skip-private", dest="skip_private", action="store_false", help="Do not skip private torrents.")
    parser.add_argument("--dry-run", action="store_true", help="Only show what would change without applying.")

    # qBittorrent connection
    parser.add_argument("--host", default="localhost", help="qBittorrent WebUI host.")
    parser.add_argument("--port", type=int, default=8080, help="qBittorrent WebUI port.")
    parser.add_argument("--username", default="john", help="qBittorrent WebUI username.")
    parser.add_argument("--password", default="john2036", help="qBittorrent WebUI password.")

    args = parser.parse_args()

    # 1) Fetch tracker list
    try:
        print("Fetching tracker list...")
        trackers = fetch_trackers(args.source, args.url)
        if not trackers:
            print("No trackers found from the source.")
            sys.exit(1)
        print(f"Fetched {len(trackers)} trackers from {'custom URL' if args.url else args.source}.")
    except Exception as e:
        print(f"Failed to fetch trackers: {e}")
        sys.exit(1)

    # 2) Connect to qBittorrent
    try:
        client = Client(host=args.host, port=args.port, username=args.username, password=args.password)
        client.auth_log_in()
        print("Connected to qBittorrent WebUI.")
    except LoginFailed as e:
        print(f"Login failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Failed to connect to qBittorrent: {e}")
        sys.exit(1)

    # 3) Apply changes as requested
    if args.apply in ("global", "both"):
        apply_global_preferences(client, trackers, replace=args.replace_global, dry_run=args.dry_run)

    if args.apply in ("torrents", "both"):
        apply_to_torrents(client, trackers, hashes=args.hashes, skip_private=args.skip_private, dry_run=args.dry_run)

    print("\nDone.")


if __name__ == "__main__":
    main()

