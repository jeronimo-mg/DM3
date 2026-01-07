import fitz  # PyMuPDF
import sys
import json

def analyze_pdf(pdf_path):
    print(f"Analyzing: {pdf_path}")
    doc = fitz.open(pdf_path)
    
    # TOC was empty. Let's dump the first 20 pages to finding the "Sumário"
    print("Dumping text from Page 3 (TOC)...")
    page = doc.load_page(3) # 0-indexed? Page 3 in PDF usually means index 2 or 3.
    # The output previously showed "--- PAGE 3 ---" containing SUMÁRIO.
    # Note: `load_page(i)` uses 0-index.
    # If "--- PAGE 3 ---" had Sumário, that was index 3.
    # Let's dump index 3 fully.
    text = page.get_text()
    print(text)
    return # Stop here


    
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python analyze_pdf_structure.py <pdf_path>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    analyze_pdf(pdf_path)
