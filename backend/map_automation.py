import base64
import asyncio
from playwright.async_api import async_playwright

class MapAutomator:
    def __init__(self, headless=True):
        self.headless = headless
        self.sources = {
            "city": "https://watabou.itch.io/medieval-fantasy-city-generator",
            "region": "https://watabou.itch.io/perilous-shores",
            "dungeon": "https://watabou.github.io/one-page-dungeon/", 
            "wilderness": "https://www.redblobgames.com/maps/mapgen4/"
        }

    async def generate_map(self, map_type="city") -> str:
        """
        Generates a map using the specified tool type (Async).
        types: 'city', 'region', 'dungeon', 'wilderness'
        """
        url = self.sources.get(map_type, self.sources["city"])
        print(f"🤖 [Automator] Launching browser for {map_type} ({url})...")
        
        try:
            async with async_playwright() as p:
                # Use SwiftShader
                browser = await p.chromium.launch(
                    headless=self.headless,
                    args=["--use-gl=swiftshader", "--disable-web-security"]
                )
                try:
                    context = await browser.new_context(viewport={'width': 1200, 'height': 1200})
                    page = await context.new_page()
                    
                    await page.goto(url, timeout=60000)
                    
                    data_url = None
                    
                    if map_type == "wilderness":
                        # Mapgen4 (WebGL)
                        await page.wait_for_selector('canvas', timeout=60000)
                        await asyncio.sleep(8) 
                        data_bytes = await page.screenshot(type='png')
                        data_url = "data:image/png;base64," + base64.b64encode(data_bytes).decode('utf-8')

                    elif map_type == "dungeon":
                        # One Page Dungeon (GitHub - Direct SVG)
                        await page.wait_for_selector('svg', timeout=30000) # Wait for SVG
                        # Press Enter to generate new if needed, but default is fine.
                        await asyncio.sleep(5)
                        # SVG might be #map
                        data_bytes = await page.screenshot(type='png', full_page=True)
                        data_url = "data:image/png;base64," + base64.b64encode(data_bytes).decode('utf-8')
                    
                    else:
                        # Watabou Tools (Itch.io Iframe)
                        selector = 'iframe#game_drop'
                        await page.wait_for_selector(selector, timeout=30000)
                        iframe_element = page.locator(selector).first
                        direct_url = await iframe_element.get_attribute("src")
                        
                        if direct_url:
                            print(f"🔗 [Automator] Navigating to direct URL: {direct_url}")
                            await page.goto(direct_url, timeout=60000)
                            
                            await page.wait_for_selector('canvas', timeout=60000)
                            print("🎨 Rendering wait (10s)...")
                            await asyncio.sleep(5) 
                            
                            await asyncio.sleep(1) # Short stabilization

                            await asyncio.sleep(1) # Short stabilization

                            # Use element screenshot for exact cropping
                            # We already found iframe_element above
                            if iframe_element:
                                data_bytes = await iframe_element.screenshot(type='png')
                            else:
                                # Fallback
                                data_bytes = await page.screenshot(type='png', full_page=True)
                                
                            data_url = "data:image/png;base64," + base64.b64encode(data_bytes).decode('utf-8')
                        else:
                            raise Exception("Could not find iframe src")
                    
                    return data_url

                finally:
                    await browser.close()
        
        except Exception as e:
            print(f"❌ [Automator] Error generating {map_type}: {e}")
            try:
                from .paths import get_data_dir
                log_path = get_data_dir() / "automation_error.log"
                with open(log_path, "w", encoding="utf-8") as f:
                    f.write(f"Error: {repr(e)}\n")
                    import traceback
                    traceback.print_exc(file=f)
            except Exception:
                pass
            return None

if __name__ == "__main__":
    automator = MapAutomator(headless=True)
    for t in ["region", "wilderness"]:
        print(f"--- Testing {t} ---")
        res = automator.generate_map(t)
        if res:
            print(f"✅ {t}: Success ({len(res)} bytes)")
        else:
            print(f"❌ {t}: Failed")
