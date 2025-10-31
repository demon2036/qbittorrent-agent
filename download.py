
import sys
import os
import argparse
import subprocess

def download_torrent(infohash, profile_dir=None):
    # Construct the magnet link from the infohash
    magnet_link = f'magnet:?xt=urn:btih:{infohash}'

    # Define the download directory
    # The script's location is used to determine the absolute path for 'downloads'
    script_dir = os.path.dirname(os.path.abspath(__file__))
    download_dir = os.path.join(script_dir, 'downloads')

    # Ensure the download directory exists
    os.makedirs(download_dir, exist_ok=True)

    # Construct the qbittorrent-nox command
    command = ['qbittorrent-nox']

    if profile_dir:
        # Use an absolute path so qBittorrent doesn't resolve it relative to cwd
        profile_dir = os.path.abspath(profile_dir)
        os.makedirs(profile_dir, exist_ok=True)
        command.append(f'--profile={profile_dir}')

    command.extend([
        f'--save-path={download_dir}',
        magnet_link
    ])

    print(f"Executing command: {' '.join(command)}")

    try:
        # Execute the command
        # Using subprocess.run to wait for the command to complete
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print("Successfully added torrent to qBittorrent.")
        print("Stdout:", result.stdout)
        print("Stderr:", result.stderr)
    except FileNotFoundError:
        print("Error: 'qbittorrent-nox' command not found.")
        print("Please ensure qBittorrent-nox is installed and in your system's PATH.")
    except subprocess.CalledProcessError as e:
        print(f"Error executing qbittorrent-nox: {e}")
        print("Stderr:", e.stderr)
        print("Stdout:", e.stdout)

def parse_args():
    parser = argparse.ArgumentParser(
        description="Add a torrent to qbittorrent-nox using an infohash."
    )
    parser.add_argument(
        "infohash",
        help="40-character torrent infohash (not a magnet link)."
    )
    parser.add_argument(
        "--profile",
        dest="profile_dir",
        help=(
            "Optional qBittorrent profile directory (separate config/state). "
            "Use this when running qbittorrent-nox alongside the desktop client."
        )
    )
    return parser.parse_args()


def main():
    args = parse_args()
    download_torrent(args.infohash, args.profile_dir)

if __name__ == '__main__':
    main()
