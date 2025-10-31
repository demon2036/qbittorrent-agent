from qbittorrentapi import Client, LoginFailed

def main():
    """
    Connects to the qBittorrent client and adds two torrents for download.
    """
    try:
        # --- Connection Details ---
        # If your WebUI is on a different host or port, change it here.
        host = 'localhost'
        port = 8080
        username = 'john'
        password = 'john2036'

        # Connect to the client
        client = Client(host=host, port=port, username=username, password=password)

        # Log in to the client. This is required.
        client.auth_log_in() # Use auth_log_in() for qbittorrentapi

        print("Successfully connected to qBittorrent.")

    except LoginFailed as e:
        print(f"Login failed: {e}")
        print("Please ensure the username and password are correct.")
        return
    except Exception as e:
        print(f"Failed to connect to qBittorrent: {e}")
        print("Please ensure the qBittorrent WebUI is running and that the host and port are correct.")
        return

    # --- Torrent Details ---
    magnets = [
        'magnet:?xt=urn:btih:cdc3ecb86e4bf6ec55878a30062c6f80e09e2bba', # Episode 4
        'magnet:?xt=urn:btih:1c0785def9474afd56524943cab623361dcffa7a'  # Episode 5
    ]
    save_path = '/home/john/ftpfiles/qbit/downloads/'

    # --- Add Torrents ---
    try:
        print(f"Adding {len(magnets)} torrents...")
        # The add method can take a list of links and a save path
        client.torrents_add(urls=magnets, save_path=save_path) # Use torrents_add for qbittorrentapi

        print("\nTorrents added successfully!")
        print("You can check the download progress in your qBittorrent client.")

    except Exception as e:
        print(f"\nAn error occurred while adding torrents: {e}")

if __name__ == "__main__":
    main()