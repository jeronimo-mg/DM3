from backend.llm_client import LLMClient
import os

def test_map_trigger():
    client = LLMClient()
    narrative = """
    "Muito bem, Dorn Pedra-Forte! O cheiro de cerveja barata e lenha queimada paira no ar da taverna "O Machado e a Caneca", em Valenwood. A taverna é modesta, mas acolhedora, com mesas de madeira rústica e um fogo crepitante na lareira. Você está sentado em um canto, terminando sua caneca de hidromel, quando um homem corpulento, com cicatrizes no rosto e vestes de couro desgastadas, se aproxima de você. Ele se senta à sua mesa sem pedir licença, apoiando um mapa amassado sobre a madeira.

    "Você parece um anão de fibra, um guerreiro de respeito," ele diz, com a voz rouca. "Meu nome é Borin, e estou precisando de ajuda. Minha vila, Pedra Cinzenta, está sendo aterrorizada por goblins. Eles vêm das Colinas Uivantes, roubando gado e atacando viajantes. A guarda da vila é pequena e inexperiente, e nós não temos como lidar com eles sozinhos."

    Borin aponta para um local marcado no mapa. "Pedra Cinzenta fica a dois dias de viagem a leste daqui. Ofereço 50 peças de ouro e o melhor machado que a forja da vila pode produzir por sua ajuda. O que me diz, anão? Você aceita o desafio?"
    """
    
    print("Testing Architect with Narrative...")
    result = client.generate_map_json(narrative)
    
    print("\n--- Result ---")
    print(result)
    
    if "watabou_region" in result:
        print("✅ Success: Triggered Region Map")
    else:
        print("❌ Failed: Did not trigger Region Map")

if __name__ == "__main__":
    test_map_trigger()
