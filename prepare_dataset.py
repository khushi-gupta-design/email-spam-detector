import pandas as pd
from pathlib import Path
from email import policy
from email.parser import BytesParser

folders = {
    "dataset/raw/easy_ham": 0,
    "dataset/raw/hard_ham": 0,
    "dataset/raw/spam": 1,
}

def read_email(path):
    with open(path, "rb") as f:
        msg = BytesParser(policy=policy.default).parse(f)

    subject = msg["subject"] or ""

    body_part = msg.get_body(preferencelist=("plain", "html"))
    body = ""
    if body_part:
        try:
            body = body_part.get_content()
        except LookupError:
            payload = body_part.get_payload(decode=True) or b""
            body = payload.decode("utf-8", errors="ignore")
    return str(subject) + " " + str(body)

rows = []
skipped = 0

for folder, label in folders.items():
    for file in Path(folder).rglob("*"):
        if not file.is_file() or file.name == "cmds":
            continue
        try:
            text = read_email(file)
            rows.append((text, label))
        except Exception as e:
            skipped += 1
            if skipped <= 3:
                print(file.name, "->",repr(e))

df = pd.DataFrame(rows, columns=["text", "label"])

Path("dataset/processed").mkdir(parents=True, exist_ok=True)
df.to_csv("dataset/processed/emails.csv", index=False)

print("Shape:", df.shape)
print(df["label"].value_counts())
print("Skipped files:", skipped)