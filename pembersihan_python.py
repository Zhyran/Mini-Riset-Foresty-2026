import os
import shutil
from pypdf import PdfReader, PdfWriter
from docx import Document
from PIL import Image

DIR_RAW = "Sebelum Pembersihan"
DIR_PRG = "Setelah Pembersihan Python"

def sanitize_files():
    if not os.path.exists(DIR_RAW):
        print(f"[ERROR] Folder '{DIR_RAW}' tidak ditemukan!")
        return

    os.makedirs(DIR_PRG, exist_ok=True)
    files = sorted(os.listdir(DIR_RAW))

    for fname in files:
        src = os.path.join(DIR_RAW, fname)
        if not os.path.isfile(src):
            continue

        dst = os.path.join(DIR_PRG, fname)
        ext = os.path.splitext(fname)[1].lower()

        if ext == ".pdf":
            reader = PdfReader(src)
            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)
            writer.add_metadata({"/Producer": "", "/Creator": ""})
            with open(dst, "wb") as f:
                writer.write(f)
            print(f"[OK] Sanitasi PDF selesai   : {fname} -> {DIR_PRG}/")

        elif ext == ".docx":
            shutil.copy2(src, dst)
            doc = Document(dst)
            cp = doc.core_properties
            cp.author = ""
            cp.last_modified_by = ""
            cp.category = ""
            cp.comments = ""
            cp.keywords = ""
            cp.title = ""
            cp.subject = ""
            doc.save(dst)
            print(f"[OK] Sanitasi DOCX selesai  : {fname} -> {DIR_PRG}/")

        elif ext in [".jpg", ".jpeg"]:
            with Image.open(src) as img:
                clean_img = Image.new(img.mode, img.size)
                clean_img.putdata(list(img.getdata()))
                clean_img.save(dst, format="JPEG")
            print(f"[OK] Sanitasi JPEG selesai  : {fname} -> {DIR_PRG}/")

if __name__ == "__main__":
    print("=== MENJALANKAN SANITASI TERPROGRAM (PYTHON) ===")
    sanitize_files()
