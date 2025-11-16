import os
import sys
import argparse
from datetime import datetime
from PIL import Image
import shutil
from pillow_heif import register_heif_opener

register_heif_opener()

def get_creation_date(file_path):
    try:
        with Image.open(file_path) as img:
            if file_path.lower().endswith('.heic'):
                exif_data = img.getexif()
            else:
                exif_data = img._getexif()
            
            if exif_data:
                # Try to get DateTimeOriginal (tag 36867) first
                date_str = exif_data.get(36867)
                if date_str:
                    return datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S")
                
                # If DateTimeOriginal is not available, try DateTime (tag 306)
                date_str = exif_data.get(306)
                if date_str:
                    return datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S")
    except Exception:
        pass
    
    # If EXIF data is not available or invalid, return None
    return None

def organize_photos(source_dir, destination_dir, no_exif_dir, copy=False, quiet=False):
    if not os.path.exists(destination_dir):
        os.makedirs(destination_dir)
    if not os.path.exists(no_exif_dir):
        os.makedirs(no_exif_dir)

    for filename in os.listdir(source_dir):
        if filename.lower().endswith(('.jpg', '.jpeg', '.heic')):
            file_path = os.path.join(source_dir, filename)
            creation_date = get_creation_date(file_path)
            
            if creation_date is None:
                destination_path = os.path.join(no_exif_dir, filename)
                print(f"Warning: No valid EXIF data for {filename}. Moving to {no_exif_dir}")
            else:
                year_dir = os.path.join(destination_dir, str(creation_date.year))
                month_dir = os.path.join(year_dir, f"{creation_date.month:02d}")
                
                if not os.path.exists(month_dir):
                    os.makedirs(month_dir)
                
                destination_path = os.path.join(month_dir, filename)
            
            if copy:
                shutil.copy2(file_path, destination_path)
                if not quiet and creation_date is not None:
                    print(f"Copied {filename} to {destination_path}")
            else:
                shutil.move(file_path, destination_path)
                if not quiet and creation_date is not None:
                    print(f"Moved {filename} to {destination_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Organize photos into directories based on creation date.")
    parser.add_argument("source_dir", help="Source directory containing photos")
    parser.add_argument("destination_dir", help="Destination directory for organized photos")
    parser.add_argument("-c", "--copy", action="store_true", help="Copy files instead of moving them")
    parser.add_argument("-q", "--quiet", action="store_true", help="Suppress output (except error messages and warnings)")
    
    args = parser.parse_args()

    if not os.path.exists(args.source_dir):
        print(f"Error: Source directory '{args.source_dir}' does not exist.")
        sys.exit(1)

    no_exif_dir = os.path.join(args.destination_dir, "no-exif-data")
    organize_photos(args.source_dir, args.destination_dir, no_exif_dir, args.copy, args.quiet)
    if not args.quiet:
        print("Photo organization complete.")
