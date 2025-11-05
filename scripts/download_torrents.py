#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
from qbittorrentapi import Client, LoginFailed

def load_env():
    """
    Load environment variables from .env file if it exists.
    """
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

def main():
    """
    Connects to the qBittorrent client and adds torrents for download.
    """
    # Load environment variables from .env file
    load_env()

    parser = argparse.ArgumentParser(description="Add torrents to qBittorrent.")
    parser.add_argument('magnets', nargs='+', help="One or more magnet links to download.")
    parser.add_argument('--save_path',
                       default=os.getenv('DOWNLOAD_PATH', '/home/john/ftpfiles/qbit/downloads/'),
                       help="The path to save the downloaded files.")
    args = parser.parse_args()

    try:
        # --- Connection Details from Environment Variables ---
        host = os.getenv('QBIT_HOST', 'localhost')
        port = int(os.getenv('QBIT_PORT', '8080'))
        username = os.getenv('QBIT_USERNAME', 'john')
        password = os.getenv('QBIT_PASSWORD', 'john2036')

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
