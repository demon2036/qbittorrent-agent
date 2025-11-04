#!/usr/bin/env python3
import argparse
from qbittorrentapi import Client, LoginFailed

def main():
    """
    Connects to the qBittorrent client and adds torrents for download.
    """
    parser = argparse.ArgumentParser(description="Add torrents to qBittorrent.")
    parser.add_argument('magnets', nargs='+', help="One or more magnet links to download.")
    parser.add_argument('--save_path', default='/home/john/ftpfiles/qbit/downloads/', help="The path to save the downloaded files.")
    args = parser.parse_args()

    try:
        # --- Connection Details ---
        host = 'localhost'
        port = 8080
        username = 'john'
        password = 'john2036'

        # Connect to the client
        client = Client(host=host, port=port, username=username, password=password)

        # Log in to the client. This is required.
        client.auth_log_in()

        print("Successfully connected to qBittorrent.")

    except LoginFailed as e:
        print(f"Login failed: {e}")
        print("Please ensure the username and password are correct.")
        return
    except Exception as e:
        print(f"Failed to connect to qBittorrent: {e}")
        print("Please ensure the qBittorrent WebUI is running and that the host and port are correct.")
        return

    # --- Add Torrents ---
    try:
        print(f"Adding {len(args.magnets)} torrent(s)...")
        client.torrents_add(urls=args.magnets, save_path=args.save_path)

        print("\nTorrent(s) added successfully!")
        print("You can check the download progress in your qBittorrent client.")

    except Exception as e:
        print(f"\nAn error occurred while adding torrents: {e}")

if __name__ == "__main__":
    main()
