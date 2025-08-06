#!/usr/bin/env python3
"""
Script para descargar los datos necesarios de NLTK
"""

import nltk
import ssl

try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Descargar datos necesarios de NLTK
print("Descargando datos de NLTK...")

# Datos básicos para tokenización y stopwords
nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('averaged_perceptron_tagger')
try:
    nltk.download('vader_sentiment')
except:
    pass

print("Configuración de NLTK completada!")

