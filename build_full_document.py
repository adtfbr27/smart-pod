import os
import sys
import docx
from build_docx_core import create_journal_doc
from build_docx_ch1 import add_chapter_1
from build_docx_ch2 import add_chapter_2
from build_docx_ch3 import add_chapter_3_and_beyond

def main():
    print("--- Starting generation of Tugas_Jurnal_IoT_YNTKTS_Bab1-Bab3.docx ---")
    doc, helpers = create_journal_doc()

    print("Adding Chapter 1 (Introduction)...")
    add_chapter_1(doc, helpers)

    print("Adding Chapter 2 (Methodology)...")
    add_chapter_2(doc, helpers)

    print("Adding Chapter 3 (Results and Discussion), Chapter 4 (Conclusion), and References...")
    add_chapter_3_and_beyond(doc, helpers)

    output_filename = "Tugas_Jurnal_IoT_YNTKTS_Bab1-Bab3.docx"
    doc.save(output_filename)
    print(f"\n=======================================================")
    print(f"SUCCESS: Document successfully created and saved to:")
    print(f"{os.path.abspath(output_filename)}")
    print(f"File size: {os.path.getsize(output_filename):,} bytes")
    print(f"=======================================================")

if __name__ == "__main__":
    main()
