#!/usr/bin/env python3
"""
Núcleo principal del chatbot FAQ
"""

import json
import re
import random
import spacy
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import datetime
import math

class ChatbotCore:
    """
    Clase principal del chatbot que maneja el procesamiento de lenguaje natural
    y la generación de respuestas.
    """
    
    def __init__(self, faq_database_path):
        """
        Inicializa el chatbot cargando la base de datos y configurando NLP.
        
        Args:
            faq_database_path (str): Ruta al archivo JSON con preguntas y respuestas
        """
        self.nlp = spacy.load('es_core_news_sm')
        self.stop_words = set(stopwords.words('spanish'))
        self.vectorizer = TfidfVectorizer()
        
        # Cargar base de datos de FAQ
        with open(faq_database_path, 'r', encoding='utf-8') as f:
            self.faq_data = json.load(f)
        
        # Preparar patrones para matching
        self._prepare_patterns()
        
        # Umbral de confianza para respuestas
        self.confidence_threshold = 0.3
    
    def _prepare_patterns(self):
        """
        Prepara los patrones de texto para búsqueda eficiente.
        """
        self.patterns = {}
        self.pattern_texts = []
        
        for categoria, data in self.faq_data['categorias'].items():
            for patron in data['patrones']:
                processed_pattern = self._preprocess_text(patron)
                self.patterns[processed_pattern] = categoria
                self.pattern_texts.append(processed_pattern)
        
        # Entrenar vectorizador con patrones
        if self.pattern_texts:
            self.vectorizer.fit(self.pattern_texts)
    
    def _preprocess_text(self, text):
        """
        Preprocesa el texto eliminando stopwords y normalizando.
        
        Args:
            text (str): Texto a procesar
            
        Returns:
            str: Texto procesado
        """
        # Convertir a minúsculas
        text = text.lower()
        
        # Tokenizar
        tokens = word_tokenize(text, language='spanish')
        
        # Eliminar stopwords y caracteres especiales
        tokens = [token for token in tokens if token.isalnum() and token not in self.stop_words]
        
        return ' '.join(tokens)
    
    def _find_best_match(self, user_input):
        """
        Encuentra la mejor coincidencia para la entrada del usuario.
        
        Args:
            user_input (str): Entrada del usuario
            
        Returns:
            tuple: (categoria, confianza)
        """
        processed_input = self._preprocess_text(user_input)
        
        if not processed_input or not self.pattern_texts:
            return None, 0.0
        
        # Vectorizar entrada del usuario
        user_vector = self.vectorizer.transform([processed_input])
        pattern_vectors = self.vectorizer.transform(self.pattern_texts)
        
        # Calcular similitudes
        similarities = cosine_similarity(user_vector, pattern_vectors)[0]
        
        # Encontrar mejor coincidencia
        best_match_idx = similarities.argmax()
        best_similarity = similarities[best_match_idx]
        
        if best_similarity >= self.confidence_threshold:
            best_pattern = self.pattern_texts[best_match_idx]
            categoria = self.patterns[best_pattern]
            return categoria, best_similarity
        
        return None, best_similarity
    
    def _handle_simple_task(self, user_input):
        """
        Maneja tareas simples como cálculos, fecha/hora, etc.
        
        Args:
            user_input (str): Entrada del usuario
            
        Returns:
            str: Respuesta de la tarea o None si no es una tarea
        """
        user_input_lower = user_input.lower()
        
        # Calculadora
        if any(word in user_input_lower for word in ['calcula', 'suma', 'resta', 'multiplica', 'divide']):
            return self._handle_calculator(user_input)
        
        # Fecha y hora
        if any(word in user_input_lower for word in ['hora', 'fecha', 'día']):
            return self._handle_datetime()
        
        # Clima (simulado)
        if any(word in user_input_lower for word in ['clima', 'tiempo', 'temperatura']):
            return self._handle_weather()
        
        return None
    
    def _handle_calculator(self, user_input):
        """
        Maneja operaciones matemáticas básicas.
        
        Args:
            user_input (str): Entrada con operación matemática
            
        Returns:
            str: Resultado del cálculo
        """
        try:
            # Buscar números y operadores en el texto
            numbers = re.findall(r'\\d+(?:\\.\\d+)?', user_input)
            
            if len(numbers) >= 2:
                num1 = float(numbers[0])
                num2 = float(numbers[1])
                
                if 'suma' in user_input.lower() or '+' in user_input:
                    result = num1 + num2
                    return f"El resultado de {num1} + {num2} es {result}"
                elif 'resta' in user_input.lower() or '-' in user_input:
                    result = num1 - num2
                    return f"El resultado de {num1} - {num2} es {result}"
                elif 'multiplica' in user_input.lower() or '*' in user_input or 'por' in user_input.lower():
                    result = num1 * num2
                    return f"El resultado de {num1} × {num2} es {result}"
                elif 'divide' in user_input.lower() or '/' in user_input or 'entre' in user_input.lower():
                    if num2 != 0:
                        result = num1 / num2
                        return f"El resultado de {num1} ÷ {num2} es {result}"
                    else:
                        return "No se puede dividir entre cero."
                else:
                    # Si no se especifica operación, asumir suma
                    result = num1 + num2
                    return f"El resultado de {num1} + {num2} es {result}"
            
            # Evaluar expresiones matemáticas simples de forma segura
            expression = re.sub(r'[^0-9+\\-*/().\\s]', '', user_input)
            if expression and all(c in '0123456789+-*/(). ' for c in expression):
                result = eval(expression)
                return f"El resultado de {expression} es {result}"
                
        except Exception as e:
            return "Lo siento, no pude realizar ese cálculo. Intenta con una operación más simple."
        
        return "No pude identificar la operación matemática. Intenta algo como 'suma 5 y 3' o '10 + 5'."
    
    def _handle_datetime(self):
        """
        Proporciona información de fecha y hora actual.
        
        Returns:
            str: Fecha y hora actual
        """
        now = datetime.datetime.now()
        fecha = now.strftime("%d de %B de %Y")
        hora = now.strftime("%H:%M")
        dia_semana = now.strftime("%A")
        
        # Traducir día de la semana al español
        dias = {
            'Monday': 'lunes', 'Tuesday': 'martes', 'Wednesday': 'miércoles',
            'Thursday': 'jueves', 'Friday': 'viernes', 'Saturday': 'sábado', 'Sunday': 'domingo'
        }
        dia_semana = dias.get(dia_semana, dia_semana)
        
        return f"Hoy es {dia_semana}, {fecha}, y son las {hora}."
    
    def _handle_weather(self):
        """
        Proporciona información simulada del clima.
        
        Returns:
            str: Información del clima (simulada)
        """
        climas = [
            "El clima está soleado con una temperatura de 22°C.",
            "Está parcialmente nublado con 18°C.",
            "Hay probabilidad de lluvia, temperatura de 16°C.",
            "El día está despejado con 25°C.",
            "Está nublado con una temperatura de 20°C."
        ]
        return random.choice(climas) + " (Información simulada)"
    
    def get_response(self, user_input):
        """
        Genera una respuesta para la entrada del usuario.
        
        Args:
            user_input (str): Mensaje del usuario
            
        Returns:
            dict: Respuesta con texto y metadatos
        """
        if not user_input.strip():
            return {
                'response': "Por favor, escribe algo para que pueda ayudarte.",
                'confidence': 0.0,
                'category': 'error'
            }
        
        # Verificar si es una tarea simple
        task_response = self._handle_simple_task(user_input)
        if task_response:
            return {
                'response': task_response,
                'confidence': 1.0,
                'category': 'task'
            }
        
        # Buscar en FAQ
        categoria, confianza = self._find_best_match(user_input)
        
        if categoria:
            respuestas = self.faq_data['categorias'][categoria]['respuestas']
            respuesta = random.choice(respuestas)
            return {
                'response': respuesta,
                'confidence': confianza,
                'category': categoria
            }
        else:
            # Respuesta por defecto
            respuesta = random.choice(self.faq_data['respuestas_por_defecto'])
            return {
                'response': respuesta,
                'confidence': 0.0,
                'category': 'default'
            }


class ChatbotSession:
    """
    Maneja una sesión de chat individual con historial.
    """
    
    def __init__(self, chatbot_core):
        """
        Inicializa una nueva sesión de chat.
        
        Args:
            chatbot_core (ChatbotCore): Instancia del núcleo del chatbot
        """
        self.chatbot = chatbot_core
        self.history = []
        self.session_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def chat(self, user_input):
        """
        Procesa un mensaje del usuario y devuelve la respuesta.
        
        Args:
            user_input (str): Mensaje del usuario
            
        Returns:
            dict: Respuesta completa con metadatos
        """
        response_data = self.chatbot.get_response(user_input)
        
        # Agregar al historial
        self.history.append({
            'timestamp': datetime.datetime.now().isoformat(),
            'user_input': user_input,
            'bot_response': response_data['response'],
            'confidence': response_data['confidence'],
            'category': response_data['category']
        })
        
        return response_data
    
    def get_history(self):
        """
        Obtiene el historial de la conversación.
        
        Returns:
            list: Lista de intercambios de la conversación
        """
        return self.history

