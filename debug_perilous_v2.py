from playwright.sync_api import sync_playwright
import time

def debug():
    url = "https://watabou.itch.io/perilous-shores"
    print(f"1. Navigating to {url}...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1200, 'height': 1200})
        page = context.new_page()
        page.goto(url)
        
        print("2. Page loaded. Waiting for iframe#game_drop...")
        try:
            page.wait_for_selector('iframe#game_drop', timeout=10000)
            print("3. Iframe found.")
            
            iframe = page.locator('iframe#game_drop').first
            src = iframe.get_attribute("src")
            print(f"4. Iframe src: {src}")
            
            if src:
                print(f"5. Navigating to direct URL: {src}")
                page.goto(src)
                
                print("6. Waiting for canvas...")
                page.wait_for_selector('canvas', timeout=20000)
                print("7. Canvas found.")
                
                # Check dimensions
                dim = page.evaluate("() => { const c = document.querySelector('canvas'); return {w: c.width, h: c.height}; }")
                print(f"8. Canvas dimensions: {dim}")
                
                data_url = page.locator('canvas').first.evaluate("node => node.toDataURL('image/png')")
                print(f"9. Data URL extracted (len={len(data_url)})")
                
            else:
                print("❌ Src is empty.")
                
        except Exception as e:
            print(f"❌ Error: {e}")
            
        browser.close()

if __name__ == "__main__":
    debug()
