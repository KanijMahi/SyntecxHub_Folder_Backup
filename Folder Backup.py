#Folder Backup / Sync Tool
import os
import shutil
import argparse
import logging
from datetime import datetime
import zipfile

# Setup logging
logging.basicConfig(
    filename="backup.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def copy_files(source, destination, dry_run=False):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_folder = os.path.join(destination, f"backup_{timestamp}")

    if not dry_run:
        os.makedirs(backup_folder, exist_ok=True)

    for root, dirs, files in os.walk(source):
        for file in files:
            src_file = os.path.join(root, file)
            rel_path = os.path.relpath(root, source)
            dest_dir = os.path.join(backup_folder, rel_path)
            dest_file = os.path.join(dest_dir, file)

            if not dry_run:
                os.makedirs(dest_dir, exist_ok=True)

                # Copy only if new or modified
                if not os.path.exists(dest_file) or \
                   os.path.getmtime(src_file) > os.path.getmtime(dest_file):
                    shutil.copy2(src_file, dest_file)
                    logging.info(f"Copied: {src_file}")

            print(f"Would copy: {src_file}" if dry_run else f"Copied: {src_file}")

def compress_backup(destination):
    zip_name = destination + ".zip"
    with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(destination):
            for file in files:
                file_path = os.path.join(root, file)
                zipf.write(file_path,
                           os.path.relpath(file_path, destination))
    logging.info(f"Compressed backup to {zip_name}")

def rotate_backups(destination, keep=3):
    backups = sorted(
        [d for d in os.listdir(destination) if d.startswith("backup_")]
    )
    while len(backups) > keep:
        oldest = backups.pop(0)
        shutil.rmtree(os.path.join(destination, oldest))
        logging.info(f"Deleted old backup: {oldest}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Folder Backup Tool")
    parser.add_argument("--source", required=True, help="Source folder")
    parser.add_argument("--destination", required=True, help="Backup location")
    parser.add_argument("--dry-run", action="store_true", help="Simulate backup")
    parser.add_argument("--compress", action="store_true", help="Compress backup")
    parser.add_argument("--rotate", type=int, help="Number of backups to keep")

    args = parser.parse_args()

    copy_files(args.source, args.destination, args.dry_run)

    if args.compress and not args.dry_run:
        compress_backup(args.destination)

    if args.rotate:
        rotate_backups(args.destination, args.rotate)