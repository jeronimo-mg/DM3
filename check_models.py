import google.generativeai as genai
import os

API_KEY = "AIzaSyDEGeFAcn7NaxmAhFy2WEKcTd_rDwCzakI"
genai.configure(api_key=API_KEY)

print("Listing available models...")
try:
    for m in genai.list_models():
        print(f"name: {m.name}")
        print(f"  description: {m.description}")
        print(f"  supported_generation_methods: {m.supported_generation_methods}")
except Exception as e:
    print(f"Error listing models: {e}")
