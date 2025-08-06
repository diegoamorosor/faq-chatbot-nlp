#!/usr/bin/env python3
"""
Aplicación Flask simplificada para el chatbot FAQ
"""

from flask import Flask, render_template, request, jsonify
import sys
import os
import json
from datetime import datetime

# Agregar el directorio src al path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from chatbot_core import ChatbotCore, ChatbotSession

app = Flask(__name__)
app.config['SECRET_KEY'] = 'chatbot_secret_key_2025'

# Inicializar chatbot
chatbot_core = None
active_sessions = {}

def initialize_chatbot():
    """Inicializa el núcleo del chatbot."""
    global chatbot_core
    try:
        faq_path = os.path.join(os.path.dirname(__file__), 'data', 'faq_database.json')
        chatbot_core = ChatbotCore(faq_path)
        print("✓ Chatbot inicializado correctamente")
        return True
    except Exception as e:
        print(f"✗ Error al inicializar chatbot: {e}")
        return False

@app.route('/')
def index():
    """Página principal del chatbot."""
    return render_template('simple_index.html')

@app.route('/api/chat', methods=['POST'])
def chat_api():
    """API REST para el chat."""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', 'default')
        
        if not user_message:
            return jsonify({
                'error': 'Mensaje vacío',
                'success': False
            }), 400
        
        # Obtener o crear sesión
        if session_id not in active_sessions:
            active_sessions[session_id] = ChatbotSession(chatbot_core)
        
        session = active_sessions[session_id]
        
        # Procesar mensaje
        response = session.chat(user_message)
        
        return jsonify({
            'response': response['response'],
            'confidence': response['confidence'],
            'category': response['category'],
            'timestamp': datetime.now().isoformat(),
            'success': True
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 500

@app.route('/api/stats')
def get_stats():
    """Obtiene estadísticas del chatbot."""
    try:
        total_sessions = len(active_sessions)
        total_messages = sum(len(session.get_history()) for session in active_sessions.values())
        
        # Estadísticas por categoría
        category_stats = {}
        for session in active_sessions.values():
            for entry in session.get_history():
                category = entry['category']
                category_stats[category] = category_stats.get(category, 0) + 1
        
        return jsonify({
            'total_sessions': total_sessions,
            'total_messages': total_messages,
            'category_stats': category_stats,
            'success': True
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 500

if __name__ == '__main__':
    # Inicializar chatbot
    if not initialize_chatbot():
        print("No se pudo inicializar el chatbot. Saliendo...")
        sys.exit(1)
    
    print("Iniciando servidor del chatbot...")
    print("Accede a http://localhost:5001 para usar el chatbot")
    
    # Ejecutar aplicación
    app.run(host='0.0.0.0', port=5001, debug=False)

