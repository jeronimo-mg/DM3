import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from backend.llm_client import LLMClient

def test_architect():
    client = LLMClient()
    
    # Narrative with footprints and forest context
    narrative = """
Com um grunhido de determinação, você se ajoelha ao lado de Borin, o ferreiro, e examina as pegadas com atenção. Seus olhos treinados para notar detalhes, mesmo na terra batida e poeirenta, começam a trabalhar. A luz do sol da tarde lança sombras longas, mas você consegue discernir algumas características importantes. As pegadas são, de fato, grandes – maiores do que as de qualquer lobo ou urso que você já tenha visto. Cada pegada possui três dedos longos e curvados, terminando em garras afiadas que deixaram marcas profundas na terra. A forma das pegadas sugere que a criatura anda sobre os dedos, como um predador furtivo. Você nota algo mais intrigante: as pegadas não são contínuas. Elas parecem saltar e se desviar em padrões irregulares, como se a criatura estivesse se movendo com pressa ou confusão. Além disso, há um leve rastro de um líquido escuro e viscoso ao redor das pegadas, que cheira fracamente a enxofre.
"""
    
    print("Testing Architect with Footprint Narrative...")
    print("-" * 20)
    
    try:
        json_result = client.generate_map_json(narrative)
        if not json_result:
            print("Architect returned NO_MAP (Empty String).")
        else:
            print("Architect generated JSON:")
            print(json_result)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_architect()
