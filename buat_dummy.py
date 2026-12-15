import os
from pypdf import PdfWriter
from docx import Document
from PIL import Image

BASE_DIR = "dataset_01_sebelum_sanitasi"
os.makedirs(BASE_DIR, exist_ok=True)

SYNTHETIC_META = {
    "author": "admin_dev_01",
    "internal_path": "/home/dev/project_alpha/src/v2/",
    "software": "DocBuilder Enterprise v1.4.2",
    "comments": "Draft internal divisi keamanan - belum direview",
    "device": "Workstation-LAB-04 (DummyCam X100)"
}

def generate_dummy_files():
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)
    writer.add_metadata({
        "/Author": SYNTHETIC_META["author"],
        "/Creator": SYNTHETIC_META["software"],
        "/Producer": f"PDFEngine ({SYNTHETIC_META['internal_path']})",
        "/Subject": SYNTHETIC_META["comments"],
        "/Keywords": SYNTHETIC_META["device"]
    })
    with open(os.path.join(BASE_DIR, "dokumen_dummy.pdf"), "wb") as f:
        writer.write(f)

    doc = Document()
    doc.add_heading("Laporan Simulasi Dummy", level=1)
    doc.add_paragraph("Konten sintetis untuk pengujian sanitasi metadata OSINT.")
    cp = doc.core_properties
    cp.author = SYNTHETIC_META["author"]
    cp.last_modified_by = SYNTHETIC_META["internal_path"]
    cp.category = SYNTHETIC_META["software"]
    cp.comments = SYNTHETIC_META["comments"]
    cp.keywords = SYNTHETIC_META["device"]
    doc.save(os.path.join(BASE_DIR, "laporan_dummy.docx"))

    img = Image.new("RGB", (400, 300), color=(45, 85, 130))
    exif = img.getexif()
    exif[315] = SYNTHETIC_META["author"]
    exif[305] = SYNTHETIC_META["software"]
    exif[270] = SYNTHETIC_META["internal_path"]
    exif[33432] = SYNTHETIC_META["comments"]
    exif[272] = SYNTHETIC_META["device"]
    img.save(os.path.join(BASE_DIR, "gambar_dummy.jpg"), format="JPEG", exif=exif)

if __name__ == "__main__":
    generate_dummy_files()
    print(f"[OK] Berhasil membuat 3 berkas dummy (1 PDF, 1 DOCX, 1 JPEG) di '{BASE_DIR}/'")
