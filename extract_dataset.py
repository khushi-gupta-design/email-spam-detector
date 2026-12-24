
import tarfile
from pathlib import Path

base_path = Path("dataset")
raw_path = base_path / "raw"

archives = {
    "20030228_easy_ham.tar.bz2": "easy_ham",
    "20030228_hard_ham.tar.bz2": "hard_ham",
    "20050311_spam_2.tar.bz2": "spam"
}

for filename, folder in archives.items():

    archive_path = base_path / filename
    extract_path = raw_path / folder

    extract_path.mkdir(parents=True, exist_ok=True)

    if not archive_path.exists():
        print(f"File not found: {filename}")
        continue

    print(f"Extracting {filename}...")

    with tarfile.open(archive_path, "r:bz2") as tar:
        tar.extractall(
            path=extract_path,
            filter="data"
        )

    print(f"Successfully extracted: {folder}")

print("\nDataset extraction completed!")
