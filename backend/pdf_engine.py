import fitz
import re
import os
import shutil

class PDFEngine:
    def __init__(self, pdf_path, output_dir="contexts"):
        self.pdf_path = pdf_path
        self.output_dir = output_dir
        self.doc = fitz.open(pdf_path)
        self.toc_items = []
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def extract_toc(self):
        """
        Extracts TOC from Page 3 using regex.
        Returns a list of dicts: {'title': str, 'page': int}
        """
        page = self.doc.load_page(3) # Page 3 0-indexed is index 3? No, user said page 3. Python 0-indexed.
        # Previously we saw "SUMÁRIO" on Page 3 (index 3).
        # Let's assume index 3.
        text = page.get_text()
        
        lines = text.split('\n')
        items = []
        
        # Regex to find lines ending with dots and number
        # Example: "O Mestre.............................................................................. 4"
        # Or: "INTRODUÇÃO                                                4"
        # Regex: text followed by visible spaces/dots and a number at end of line.
        
        # We also need to capture headers like "CAPÍTULO 1..." which might not have dots but have number.
        # From dump: "CAPÍTULO 1: SEU PRÓPRIO MUNDO.........................9"
        
        pattern = re.compile(r'^(.*?)(?:\.+|\s+)(\d+)$')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            match = pattern.search(line)
            if match:
                title = match.group(1).strip()
                page_num_str = match.group(2)
                try:
                    page_num = int(page_num_str)
                    items.append({'title': title, 'page': page_num})
                except ValueError:
                    continue
            else:
                # Handle "PARTE X" or items that might be mis-parsed?
                # "PARTE 1                                                          7" matches the regex due to \s+
                pass
                
        self.toc_items = items
        return items

    def generate_contexts(self):
        # 1. Main Intro (Cover to TOC)
        # Pages 0 to 3.
        # Note: PDF page numbers in TOC are "visual" numbers.
        # "INTRODUÇÃO 4" means Printed Page 4.
        # Usually Printed Page 1 is index 0? Or Cover is unnumbered?
        # We need to align Printed Pagenum with PDF index.
        # From dump:
        # Page 3 contained SUMÁRIO.
        # Page 4 contained "4\n\nINTRODUÇÃO".
        # So Index 4 = Printed 4.
        # Index 3 = Printed 3.
        # So Mapping is 1:1 (Index == Printed).
        
        print("Extracting Main Context (Metadata/Intro)...")
        intro_text = ""
        for i in range(4): # 0, 1, 2, 3
            intro_text += self.doc.load_page(i).get_text() + "\n"
            
        with open(os.path.join(self.output_dir, "main_intro.txt"), "w", encoding="utf-8") as f:
            f.write(intro_text)
            
        # 2. Items
        print(f"Extracting {len(self.toc_items)} context items...")
        
        for i, item in enumerate(self.toc_items):
            title = item['title']
            start_page = item['page'] # This is index, assuming 1:1
            
            # Determine end page
            if i + 1 < len(self.toc_items):
                next_item_page = self.toc_items[i+1]['page']
                if next_item_page > start_page:
                    end_page = next_item_page - 1
                else:
                    end_page = start_page # Same page
            else:
                # Last item, go to end of doc
                end_page = self.doc.page_count - 1
            
            # Extract text
            item_text = f"Title: {title}\nPages: {start_page}-{end_page}\n\n"
            
            # Safety check
            if start_page >= self.doc.page_count:
                print(f"Skipping {title} (Page {start_page} out of range)")
                continue
                
            current_p = start_page
            while current_p <= end_page and current_p < self.doc.page_count:
                item_text += self.doc.load_page(current_p).get_text() + "\n"
                current_p += 1
            
            # Save file
            # Make safe filename
            safe_title = re.sub(r'[^\w\s-]', '', title).strip().lower()
            safe_title = re.sub(r'[-\s]+', '-', safe_title)
            filename = f"item_{i:03d}_{safe_title}.txt"
            
            with open(os.path.join(self.output_dir, filename), "w", encoding="utf-8") as f:
                f.write(item_text)

if __name__ == "__main__":
    engine = PDFEngine("dd-5e-guia-do-mestre.pdf")
    items = engine.extract_toc()
    print(f"Found {len(items)} items in TOC.")
    # for x in items: print(x)
    engine.generate_contexts()
    print("Context generation complete.")
