#!/usr/bin/env python3
"""
Aplicación Flask para el chatbot FAQ
"""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import sys
import os
import json
from datetime import datetime

# Agregar el directorio src al path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from chatbot_core import ChatbotCore, ChatbotSession

app = Flask(__name__)
app.config['SECRET_KEY'] = 'chatbot_secret_key_2025'
socketio = SocketIO(app, cors_allowed_origins="*")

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
    return render_template('index.html')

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

@app.route('/api/history/<session_id>')
def get_history(session_id):
    """Obtiene el historial de una sesión."""
    try:
        if session_id in active_sessions:
            history = active_sessions[session_id].get_history()
            return jsonify({
                'history': history,
                'success': True
            })
        else:
            return jsonify({
                'history': [],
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

# Eventos de WebSocket
@socketio.on('connect')
def handle_connect():
    """Maneja conexión de WebSocket."""
    print(f"Cliente conectado: {request.sid}")
    emit('status', {'message': 'Conectado al chatbot', 'connected': True})

@socketio.on('disconnect')
def handle_disconnect():
    """Maneja desconexión de WebSocket."""
    print(f"Cliente desconectado: {request.sid}")

@socketio.on('chat_message')
def handle_chat_message(data):
    """Maneja mensajes de chat via WebSocket."""
    try:
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', request.sid)
        
        if not user_message:
            emit('error', {'message': 'Mensaje vacío'})
            return
        
        # Obtener o crear sesión
        if session_id not in active_sessions:
            active_sessions[session_id] = ChatbotSession(chatbot_core)
        
        session = active_sessions[session_id]
        
        # Procesar mensaje
        response = session.chat(user_message)
        
        # Enviar respuesta
        emit('chat_response', {
            'response': response['response'],
            'confidence': response['confidence'],
            'category': response['category'],
            'timestamp': datetime.now().isoformat(),
            'user_message': user_message
        })
        
    except Exception as e:
        emit('error', {'message': str(e)})

@app.errorhandler(404)
def not_found(error):
    """Maneja errores 404."""
    return jsonify({'error': 'Endpoint no encontrado', 'success': False}), 404

@app.errorhandler(500)
def internal_error(error):
    """Maneja errores 500."""
    return jsonify({'error': 'Error interno del servidor', 'success': False}), 500

if __name__ == '__main__':
    # Inicializar chatbot
    if not initialize_chatbot():
        print("No se pudo inicializar el chatbot. Saliendo...")
        sys.exit(1)
    
    print("Iniciando servidor del chatbot...")
    print("Accede a http://localhost:5000 para usar el chatbot")
    
    # Ejecutar aplicación
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)

