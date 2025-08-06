// Chatbot Frontend JavaScript
class ChatbotApp {
    constructor() {
        this.socket = null;
        this.sessionId = this.generateSessionId();
        this.isConnected = false;
        this.isTyping = false;
        
        this.initializeElements();
        this.initializeSocket();
        this.bindEvents();
        this.updateStatus('Conectando...');
    }
    
    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }
    
    initializeElements() {
        this.elements = {
            messageInput: document.getElementById('messageInput'),
            sendBtn: document.getElementById('sendBtn'),
            chatMessages: document.getElementById('chatMessages'),
            typingIndicator: document.getElementById('typingIndicator'),
            status: document.getElementById('status'),
            clearBtn: document.getElementById('clearBtn'),
            statsBtn: document.getElementById('statsBtn'),
            statsModal: document.getElementById('statsModal'),
            closeStatsModal: document.getElementById('closeStatsModal'),
            statsContent: document.getElementById('statsContent'),
            quickBtns: document.querySelectorAll('.quick-btn')
        };
    }
    
    initializeSocket() {
        try {
            this.socket = io();
            
            this.socket.on('connect', () => {
                this.isConnected = true;
                this.updateStatus('Conectado', true);
                console.log('Conectado al servidor');
            });
            
            this.socket.on('disconnect', () => {
                this.isConnected = false;
                this.updateStatus('Desconectado', false);
                console.log('Desconectado del servidor');
            });
            
            this.socket.on('chat_response', (data) => {
                this.hideTypingIndicator();
                this.addMessage(data.response, 'bot', data.category, data.confidence);
                this.scrollToBottom();
            });
            
            this.socket.on('error', (data) => {
                this.hideTypingIndicator();
                this.addMessage('Lo siento, ocurrió un error: ' + data.message, 'bot', 'error', 0);
                this.scrollToBottom();
            });
            
            this.socket.on('status', (data) => {
                console.log('Estado:', data);
            });
            
        } catch (error) {
            console.error('Error al inicializar WebSocket:', error);
            this.fallbackToREST();
        }
    }
    
    fallbackToREST() {
        console.log('Usando API REST como respaldo');
        this.updateStatus('Conectado (REST)', true);
        this.isConnected = true;
    }
    
    bindEvents() {
        // Enviar mensaje
        this.elements.sendBtn.addEventListener('click', () => this.sendMessage());
        
        // Enter para enviar
        this.elements.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Botones rápidos
        this.elements.quickBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const message = btn.getAttribute('data-message');
                this.elements.messageInput.value = message;
                this.sendMessage();
            });
        });
        
        // Limpiar chat
        this.elements.clearBtn.addEventListener('click', () => this.clearChat());
        
        // Estadísticas
        this.elements.statsBtn.addEventListener('click', () => this.showStats());
        this.elements.closeStatsModal.addEventListener('click', () => this.hideStats());
        
        // Cerrar modal al hacer clic fuera
        this.elements.statsModal.addEventListener('click', (e) => {
            if (e.target === this.elements.statsModal) {
                this.hideStats();
            }
        });
        
        // Auto-resize del input
        this.elements.messageInput.addEventListener('input', () => {
            this.updateSendButton();
        });
        
        this.updateSendButton();
    }
    
    updateStatus(message, connected = false) {
        this.elements.status.textContent = message;
        this.elements.status.className = connected ? 'status connected' : 'status';
    }
    
    updateSendButton() {
        const hasText = this.elements.messageInput.value.trim().length > 0;
        this.elements.sendBtn.disabled = !hasText || !this.isConnected || this.isTyping;
    }
    
    async sendMessage() {
        const message = this.elements.messageInput.value.trim();
        if (!message || !this.isConnected || this.isTyping) return;
        
        // Agregar mensaje del usuario
        this.addMessage(message, 'user');
        this.elements.messageInput.value = '';
        this.updateSendButton();
        
        // Mostrar indicador de escritura
        this.showTypingIndicator();
        
        try {
            if (this.socket && this.socket.connected) {
                // Usar WebSocket
                this.socket.emit('chat_message', {
                    message: message,
                    session_id: this.sessionId
                });
            } else {
                // Usar API REST
                await this.sendMessageREST(message);
            }
        } catch (error) {
            console.error('Error al enviar mensaje:', error);
            this.hideTypingIndicator();
            this.addMessage('Error al enviar el mensaje. Por favor, intenta de nuevo.', 'bot', 'error', 0);
        }
        
        this.scrollToBottom();
    }
    
    async sendMessageREST(message) {
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    session_id: this.sessionId
                })
            });
            
            const data = await response.json();
            
            this.hideTypingIndicator();
            
            if (data.success) {
                this.addMessage(data.response, 'bot', data.category, data.confidence);
            } else {
                this.addMessage('Error: ' + data.error, 'bot', 'error', 0);
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessage('Error de conexión. Por favor, verifica tu conexión a internet.', 'bot', 'error', 0);
        }
    }
    
    addMessage(text, sender, category = '', confidence = 0) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.innerHTML = sender === 'bot' ? '<i class="fas fa-robot"></i>' : '<i class="fas fa-user"></i>';
        
        const content = document.createElement('div');
        content.className = 'message-content';
        
        const textDiv = document.createElement('div');
        textDiv.className = 'message-text';
        textDiv.innerHTML = this.formatMessage(text);
        
        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.textContent = this.formatTime(new Date());
        
        // Agregar información de confianza para mensajes del bot
        if (sender === 'bot' && category && confidence > 0) {
            const metaDiv = document.createElement('div');
            metaDiv.className = 'message-meta';
            metaDiv.style.fontSize = '11px';
            metaDiv.style.color = '#718096';
            metaDiv.style.marginTop = '5px';
            metaDiv.textContent = `Categoría: ${category} | Confianza: ${(confidence * 100).toFixed(0)}%`;
            content.appendChild(metaDiv);
        }
        
        content.appendChild(textDiv);
        content.appendChild(timeDiv);
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);
        
        this.elements.chatMessages.appendChild(messageDiv);
        
        // Animación de entrada
        setTimeout(() => {
            messageDiv.style.opacity = '1';
            messageDiv.style.transform = 'translateY(0)';
        }, 10);
    }
    
    formatMessage(text) {
        // Convertir URLs a enlaces
        const urlRegex = /(https?:\\/\\/[^\\s]+)/g;
        text = text.replace(urlRegex, '<a href="$1" target="_blank" rel="noopener">$1</a>');
        
        // Convertir saltos de línea
        text = text.replace(/\\n/g, '<br>');
        
        return text;
    }
    
    formatTime(date) {
        return date.toLocaleTimeString('es-ES', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }
    
    showTypingIndicator() {
        this.isTyping = true;
        this.elements.typingIndicator.style.display = 'flex';
        this.updateSendButton();
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        this.isTyping = false;
        this.elements.typingIndicator.style.display = 'none';
        this.updateSendButton();
    }
    
    scrollToBottom() {
        setTimeout(() => {
            this.elements.chatMessages.scrollTop = this.elements.chatMessages.scrollHeight;
        }, 100);
    }
    
    clearChat() {
        if (confirm('¿Estás seguro de que quieres limpiar el chat?')) {
            // Mantener solo el mensaje de bienvenida
            const welcomeMessage = this.elements.chatMessages.querySelector('.welcome-message').parentElement;
            this.elements.chatMessages.innerHTML = '';
            this.elements.chatMessages.appendChild(welcomeMessage);
            
            // Generar nueva sesión
            this.sessionId = this.generateSessionId();
        }
    }
    
    async showStats() {
        this.elements.statsModal.classList.add('show');
        this.elements.statsContent.innerHTML = '<div class="loading">Cargando estadísticas...</div>';
        
        try {
            const response = await fetch('/api/stats');
            const data = await response.json();
            
            if (data.success) {
                this.renderStats(data);
            } else {
                this.elements.statsContent.innerHTML = '<div class="error">Error al cargar estadísticas</div>';
            }
        } catch (error) {
            this.elements.statsContent.innerHTML = '<div class="error">Error de conexión</div>';
        }
    }
    
    renderStats(data) {
        const html = `
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-number">${data.total_sessions}</div>
                    <div class="stat-label">Sesiones</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${data.total_messages}</div>
                    <div class="stat-label">Mensajes</div>
                </div>
            </div>
            <h3 style="margin-bottom: 15px;">Categorías más consultadas</h3>
            <div class="category-stats">
                ${Object.entries(data.category_stats)
                    .sort(([,a], [,b]) => b - a)
                    .map(([category, count]) => `
                        <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #e2e8f0;">
                            <span style="text-transform: capitalize;">${category}</span>
                            <span style="font-weight: 600; color: var(--primary-color);">${count}</span>
                        </div>
                    `).join('')}
            </div>
        `;
        
        this.elements.statsContent.innerHTML = html;
    }
    
    hideStats() {
        this.elements.statsModal.classList.remove('show');
    }
}

// Inicializar la aplicación cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    window.chatbot = new ChatbotApp();
});

// Manejar errores globales
window.addEventListener('error', (e) => {
    console.error('Error global:', e.error);
});

// Manejar errores de promesas no capturadas
window.addEventListener('unhandledrejection', (e) => {
    console.error('Promesa rechazada:', e.reason);
});

