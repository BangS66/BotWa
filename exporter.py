import csv
import json

def export_json(data, filename="contacts.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def export_csv(data, filename="contacts.csv"):
    with open(filename, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "phone", "chat_preview"])
        for row in data:
            writer.writerow([row.get("name", ""), row.get("phone",""), row.get("chat","")])

def export_vcf(data, filename="contacts.vcf"):
    with open(filename, "w", encoding="utf-8") as f:
        for i, row in enumerate(data, start=1):
            phone = row.get("phone", "")
            name = row.get("name", f"Contact {i}")
            f.write("BEGIN:VCARD\n")
            f.write("VERSION:3.0\n")
            f.write(f"N:{name};;;;\n")
            f.write(f"FN:{name}\n")
            f.write(f"TEL;TYPE=CELL:{phone}\n")
            f.write("END:VCARD\n")

def export_txt(data, filename="contacts.txt"):
    with open(filename, "w", encoding="utf-8") as f:
        for row in data:
            name = row.get("name", row.get("phone"))
            phone = row.get("phone", "")
            f.write(f"{name},{phone}\n")
