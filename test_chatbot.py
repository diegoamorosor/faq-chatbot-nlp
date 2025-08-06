#!/usr/bin/env python3
"""
Script de prueba para el chatbot FAQ
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from chatbot_core import ChatbotCore, ChatbotSession

def test_chatbot():
    """
    Prueba las funcionalidades básicas del chatbot.
    """
    print("=== Prueba del Chatbot FAQ ===\n")
    
    # Inicializar chatbot
    try:
        chatbot = ChatbotCore('data/faq_database.json')
        session = ChatbotSession(chatbot)
        print("✓ Chatbot inicializado correctamente\n")
    except Exception as e:
        print(f"✗ Error al inicializar chatbot: {e}")
        return
    
    # Casos de prueba
    test_cases = [
        "hola",
        "qué servicios ofrecen",
        "cuál es su horario",
        "cómo puedo contactarlos",
        "suma 5 y 3",
        "qué hora es",
        "clima",
        "pregunta que no existe",
        "adiós"
    ]
    
    print("Probando respuestas del chatbot:\n")
    
    for i, test_input in enumerate(test_cases, 1):
        print(f"{i}. Usuario: {test_input}")
        
        try:
            response = session.chat(test_input)
            print(f"   Bot: {response['response']}")
            print(f"   [Categoría: {response['category']}, Confianza: {response['confidence']:.2f}]\n")
        except Exception as e:
            print(f"   ✗ Error: {e}\n")
    
    # Mostrar historial
    print("=== Historial de la conversación ===")
    history = session.get_history()
    for entry in history:
        print(f"[{entry['timestamp']}] Usuario: {entry['user_input']}")
        print(f"[{entry['timestamp']}] Bot: {entry['bot_response']}")
        print(f"   Confianza: {entry['confidence']:.2f}, Categoría: {entry['category']}\n")

if __name__ == "__main__":
    test_chatbot()

