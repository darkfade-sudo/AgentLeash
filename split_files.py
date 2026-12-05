import os, re

text = open("all_code.txt", encoding="utf-8").read()
parts = re.split(r"^#####\s*FILE:\s*(.+?)\s*$", text, flags=re.M)

files = {}
for i in range(1, len(parts), 2):
    path = parts[i].strip().strip("`").replace("\\", "/")
    if path.startswith("/") or ".." in path:
        continue
    content = parts[i + 1].strip("\n")
    content = re.sub(r"^```[a-zA-Z]*\n", "", content)
    content = re.sub(r"\n```$", "", content)
    files[path] = content

for path, content in files.items():
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content + "\n")
    print("wrote", path)

print(len(files), "files created")