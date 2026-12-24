
from pathlib import Path

folders = {
    "Easy Ham": "dataset/raw/easy_ham",
    "Hard Ham": "dataset/raw/hard_ham",
    "Spam": "dataset/raw/spam"
}

for label, folder in folders.items():

    path = Path(folder)

    files = [
        f for f in path.rglob("*")
        if f.is_file()
    ]

    print(label, ":", len(files), "files")

