import os
import zipfile
import xml.etree.ElementTree as ET
from pypdf import PdfReader
from docx import Document
from PIL import Image, ExifTags

DIR_RAW = "Sebelum Pembersihan"
DIR_STD = "Setelah Pembersihan Bawaan"
DIR_PRG = "Setelah Pembersihan Python"

def extract_all_metadata(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    found_tags = {}

    if ext == ".pdf":
        reader = PdfReader(filepath)
        if reader.metadata:
            for k, v in reader.metadata.items():
                if v and str(v).strip():
                    found_tags[str(k)] = str(v).strip()

    elif ext == ".docx":
        doc = Document(filepath)
        cp = doc.core_properties
        core_fields = {
            "author": cp.author,
            "last_modified_by": cp.last_modified_by,
            "category": cp.category,
            "comments": cp.comments,
            "keywords": cp.keywords,
            "title": cp.title,
            "subject": cp.subject
        }
        for k, v in core_fields.items():
            if v and str(v).strip():
                found_tags[k] = str(v).strip()

        with zipfile.ZipFile(filepath, "r") as z:
            if "docProps/app.xml" in z.namelist():
                xml_content = z.read("docProps/app.xml")
                root = ET.fromstring(xml_content)
                for elem in root:
                    tag_name = elem.tag.split("}")[-1]
                    if tag_name in ["Application", "AppVersion", "Company"] and elem.text and elem.text.strip():
                        found_tags[f"app:{tag_name}"] = elem.text.strip()

    elif ext in [".jpg", ".jpeg"]:
        with Image.open(filepath) as img:
            exif = img.getexif()
            for tag_id, val in exif.items():
                tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
                val_str = str(val).strip()
                if val_str:
                    if len(val_str) > 45:
                        val_str = f"<Windows EXIF Padding ({len(val)} bytes)>"
                    found_tags[tag_name] = val_str

    return found_tags

def count_total_attributes(folder_path):
    total = 0
    per_file = {}
    for fname in sorted(os.listdir(folder_path)):
        if ":Zone.Identifier" in fname:
            continue
        fpath = os.path.join(folder_path, fname)
        if not os.path.isfile(fpath):
            continue
        tags = extract_all_metadata(fpath)
        total += len(tags)
        per_file[fname] = tags
    return total, per_file

def run_audit():
    baseline_total, _ = count_total_attributes(DIR_RAW)
    folders = [
        ("1. Sebelum Pembersihan", DIR_RAW, False),
        ("2. Setelah Pembersihan Bawaan", DIR_STD, True),
        ("3. Setelah Pembersihan Python", DIR_PRG, True)
    ]

    print("=" * 84)
    print("HASIL AUDIT PERSENTASE PENGURANGAN METADATA (READ-ONLY)")
    print("=" * 84)

    for label, folder, show_residual in folders:
        total, details = count_total_attributes(folder)
        retention = (total / baseline_total) * 100
        reduction = max(0.0, 100.0 - retention)
        print(f"{label:<31} | Terdeteksi: {total:>2}/{baseline_total} | Pengurangan: {reduction:>6.1f}%")

        if show_residual:
            for fname, tags in details.items():
                if tags:
                    print(f"   -> {fname} (sisa {len(tags)} tag): {tags}")
                else:
                    print(f"   -> {fname} (sisa 0 tag): Bersih")

    print("=" * 84)

if __name__ == "__main__":
    run_audit()
