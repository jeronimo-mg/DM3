import os
import sys

# Add backend to path so we can import modules
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from backend.llm_client import LLMClient

def test_vision():
    client = LLMClient()
    
    # Path to the user's uploaded image (from metadata)
    # Using the most recent one
    image_path = r"C:/Users/jeron/.gemini/antigravity/brain/a94752d1-b154-4f1c-aa21-4e641d50838e/uploaded_image_1767486701748.jpg"
    
    # Check if file exists, if not try the png
    if not os.path.exists(image_path):
         image_path = r"C:/Users/jeron/.gemini/antigravity/brain/a94752d1-b154-4f1c-aa21-4e641d50838e/uploaded_image_1767544176076.png"
         
    if not os.path.exists(image_path):
        print(f"Error: Could not find image at {image_path}")
        return

    print(f"Testing Vision Model with image: {image_path}")
    
    with open(image_path, "rb") as f:
        image_data = f.read()
        
    mime_type = "image/jpeg" if image_path.endswith(".jpg") or image_path.endswith(".jpeg") else "image/png"
    
    print("Sending request to LLMClient.analyze_character_sheet (USING GEMMA-3-27B)...")
    
    # Manually overriding the model inside the test logic isn't possible directly 
    # if calling client method which has hardcoded model.
    # So I will test 'genai' directly here.
    import google.generativeai as genai
    model = genai.GenerativeModel("gemma-3-27b-it")
    
    prompt = "Analise esta imagem de ficha de personagem de D&D."
    
    image_part = {
        "mime_type": mime_type,
        "data": image_data
    }
    
    try:
        response = model.generate_content([prompt, image_part])
        print("\n--- Result ---")
        print(response.text)
        print("--------------\n")
    except Exception as e:
        print(f"\nFATAL ERROR with Gemma: {e}")

if __name__ == "__main__":
    test_vision()
