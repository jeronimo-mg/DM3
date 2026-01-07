import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

import google.generativeai as genai

# Setup API Key
API_KEY = "AIzaSyDEGeFAcn7NaxmAhFy2WEKcTd_rDwCzakI"
genai.configure(api_key=API_KEY)

def test_image_gen():
    prompt = "A detailed fantasy map of a small village in a forest clearing, D&D style, parchment texture."
    
    # Try Imagen 3 first (if available in this SDK, usually handled differently)
    # The models_list showed: models/imagen-3.0-generate-001
    # But usually genai.GenerativeModel is for text/multimodal, not pure image generation unless using specific "image generation" models.
    # We saw "models/gemini-2.0-flash-exp-image-generation" which DOES support 'generateContent'
    
    model_name = "gemini-2.0-flash-exp-image-generation"
    print(f"Testing Image Generation with {model_name}...")
    
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        
        # Check if response contains image
        if hasattr(response, 'parts'):
            print("Response received.")
            for part in response.parts:
                if part.inline_data:
                    print(f"Image generated! MimeType: {part.inline_data.mime_type}, Size: {len(part.inline_data.data)} bytes")
                    # Save it
                    with open("test_map.png", "wb") as f:
                        f.write(part.inline_data.data)
                    print("Saved to test_map.png")
                    return
        print("No image found in response.")
        print(response.text)
        
    except Exception as e:
        print(f"Error with {model_name}: {e}")
        
    # Attempt 2: Imagen (via 'predict' usually unrelated to generate_content in this SDK?)
    # actually check_models showed: models/imagen-4.0-generate-preview-06-06 supported_methods: ['predict']
    # 'predict' is confusing in this SDK context.
    
    # Let's try gemini-2.0-flash-exp first.

if __name__ == "__main__":
    test_image_gen()
