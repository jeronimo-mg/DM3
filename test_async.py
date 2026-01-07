import asyncio
from backend.map_automation import MapAutomator

async def test():
    print("🚀 Starting Async Test...")
    try:
        automator = MapAutomator(headless=True)
        print("🤖 Instantiated Automator.")
        
        map_type = "region"
        print(f"⌛ Requesting {map_type}...")
        
        url = await automator.generate_map(map_type)
        
        if url:
            print(f"✅ Success! URL Length: {len(url)}")
        else:
            print("⚠️ Returned None (but no exception?)")
            
    except Exception as e:
        print(f"❌ Exception Caught: {repr(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
