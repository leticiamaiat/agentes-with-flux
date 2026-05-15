/**
 * IVIBE Chat Widget - Embed Script
 * Usage: <script src="http://201.49.23.97:8000/static/chat-widget.js" data-chat-id="ivibe-001"></script>
 */

(function() {
    'use strict';

    // Detectar URL da API dinamicamente (suporta dev e prod)
    const API_BASE = window.location.origin.includes('localhost') || window.location.origin.includes('127.0.0.1')
      ? 'http://localhost:8000'
      : window.location.protocol + '//' + window.location.hostname + ':8000';
    const API_URL = API_BASE + '/chat';
    const AGENT_NAME = 'Túlio';

    // CSS do Widget
    const styles = `
        #ivibe-chat-widget {
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 9999;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue', sans-serif;
        }

        #ivibe-chat-button {
            width: 60px;
            height: 60px;
            border-radius: 50%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border: none;
            cursor: pointer;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            display: flex;
            align-items: center;
            justify-content: center;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        #ivibe-chat-button:hover {
            transform: scale(1.05);
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
        }

        #ivibe-chat-button svg {
            width: 28px;
            height: 28px;
            fill: white;
        }

        #ivibe-chat-window {
            position: fixed;
            bottom: 90px;
            right: 20px;
            width: 380px;
            height: 600px;
            max-height: calc(100vh - 120px);
            background: white;
            border-radius: 16px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
            display: none;
            flex-direction: column;
            overflow: hidden;
            animation: slideUp 0.3s ease-out;
        }

        #ivibe-chat-window.open {
            display: flex;
        }

        @keyframes slideUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .ivibe-chat-header {
            padding: 16px 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .ivibe-chat-header-info {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .ivibe-chat-avatar {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.2);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 600;
            font-size: 18px;
        }

        .ivibe-chat-title {
            font-weight: 600;
            font-size: 16px;
        }

        .ivibe-chat-status {
            font-size: 12px;
            opacity: 0.9;
        }

        .ivibe-chat-close {
            background: none;
            border: none;
            color: white;
            cursor: pointer;
            padding: 4px;
            opacity: 0.8;
            transition: opacity 0.2s;
        }

        .ivibe-chat-close:hover {
            opacity: 1;
        }

        .ivibe-chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f9fafb;
        }

        .ivibe-chat-message {
            margin-bottom: 16px;
            display: flex;
        }

        .ivibe-chat-message.user {
            justify-content: flex-end;
        }

        .ivibe-chat-message-content {
            max-width: 75%;
            padding: 10px 14px;
            border-radius: 16px;
            font-size: 14px;
            line-height: 1.5;
            word-wrap: break-word;
        }

        .ivibe-chat-message.user .ivibe-chat-message-content {
            background: #667eea;
            color: white;
            border-bottom-right-radius: 4px;
        }

        .ivibe-chat-message.bot .ivibe-chat-message-content {
            background: white;
            color: #1f2937;
            border: 1px solid #e5e7eb;
            border-bottom-left-radius: 4px;
        }

        .ivibe-chat-typing {
            display: flex;
            gap: 4px;
            padding: 10px 14px;
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 16px;
            border-bottom-left-radius: 4px;
            max-width: 60px;
        }

        .ivibe-chat-typing-dot {
            width: 8px;
            height: 8px;
            background: #9ca3af;
            border-radius: 50%;
            animation: typing 1s infinite;
        }

        .ivibe-chat-typing-dot:nth-child(2) {
            animation-delay: 0.15s;
        }

        .ivibe-chat-typing-dot:nth-child(3) {
            animation-delay: 0.3s;
        }

        @keyframes typing {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-4px); }
        }

        .ivibe-chat-input-container {
            padding: 16px;
            background: white;
            border-top: 1px solid #e5e7eb;
        }

        .ivibe-chat-input-wrapper {
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .ivibe-chat-input {
            flex: 1;
            padding: 10px 16px;
            border: 1px solid #e5e7eb;
            border-radius: 24px;
            font-size: 14px;
            outline: none;
            background: #f9fafb;
            transition: border-color 0.2s;
        }

        .ivibe-chat-input:focus {
            border-color: #667eea;
            background: white;
        }

        .ivibe-chat-input:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .ivibe-chat-send {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: #667eea;
            border: none;
            color: white;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: background 0.2s;
        }

        .ivibe-chat-send:hover:not(:disabled) {
            background: #5568d3;
        }

        .ivibe-chat-send:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .ivibe-chat-messages::-webkit-scrollbar {
            width: 6px;
        }

        .ivibe-chat-messages::-webkit-scrollbar-track {
            background: #f1f1f1;
        }

        .ivibe-chat-messages::-webkit-scrollbar-thumb {
            background: #c1c1c1;
            border-radius: 3px;
        }

        @media (max-width: 480px) {
            #ivibe-chat-window {
                width: calc(100vw - 40px);
                height: calc(100vh - 120px);
                right: 20px;
            }
        }
    `;

    // Injetar CSS
    const styleSheet = document.createElement('style');
    styleSheet.textContent = styles;
    document.head.appendChild(styleSheet);

    // Estado do chat
    let isOpen = false;
    let isTyping = false;
    let messages = [
        { id: '1', text: 'Olá! Como posso ajudar?', sender: 'bot' }
    ];

    // Criar elementos
    const widgetContainer = document.createElement('div');
    widgetContainer.id = 'ivibe-chat-widget';

    const chatButton = document.createElement('button');
    chatButton.id = 'ivibe-chat-button';
    chatButton.innerHTML = `
        <svg viewBox="0 0 24 24">
            <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z"/>
        </svg>
    `;

    const chatWindow = document.createElement('div');
    chatWindow.id = 'ivibe-chat-window';

    widgetContainer.appendChild(chatButton);
    widgetContainer.appendChild(chatWindow);
    document.body.appendChild(widgetContainer);

    // Funções
    function renderMessages() {
        const messagesHTML = messages.map(msg => `
            <div class="ivibe-chat-message ${msg.sender}">
                <div class="ivibe-chat-message-content">${msg.text}</div>
            </div>
        `).join('');

        const typingHTML = isTyping ? `
            <div class="ivibe-chat-message bot">
                <div class="ivibe-chat-typing">
                    <div class="ivibe-chat-typing-dot"></div>
                    <div class="ivibe-chat-typing-dot"></div>
                    <div class="ivibe-chat-typing-dot"></div>
                </div>
            </div>
        ` : '';

        chatWindow.innerHTML = `
            <div class="ivibe-chat-header">
                <div class="ivibe-chat-header-info">
                    <div class="ivibe-chat-avatar">T</div>
                    <div>
                        <div class="ivibe-chat-title">${AGENT_NAME}</div>
                        <div class="ivibe-chat-status">Online</div>
                    </div>
                </div>
                <button class="ivibe-chat-close" onclick="window.ivibeChatWidget.close()">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
                    </svg>
                </button>
            </div>
            <div class="ivibe-chat-messages" id="ivibe-messages">
                ${messagesHTML}
                ${typingHTML}
            </div>
            <div class="ivibe-chat-input-container">
                <form class="ivibe-chat-input-wrapper" onsubmit="window.ivibeChatWidget.send(event)">
                    <input
                        type="text"
                        id="ivibe-chat-input"
                        class="ivibe-chat-input"
                        placeholder="Message..."
                        ${isTyping ? 'disabled' : ''}
                    />
                    <button type="submit" class="ivibe-chat-send" ${isTyping ? 'disabled' : ''}>
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"/>
                        </svg>
                    </button>
                </form>
            </div>
        `;

        const messagesDiv = document.getElementById('ivibe-messages');
        if (messagesDiv) {
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
    }

    async function sendMessage(text) {
        messages.push({ id: Date.now().toString(), text: text, sender: 'user' });
        isTyping = true;
        renderMessages();

        try {
            const res = await fetch(API_URL, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text, agent_id: 'tulio' })
            });

            if (!res.ok) throw new Error('Erro na API');

            const data = await res.json();
            await new Promise(resolve => setTimeout(resolve, 800));

            messages.push({
                id: (Date.now() + 1).toString(),
                text: data.reply || 'Desculpe, não consegui processar sua mensagem.',
                sender: 'bot'
            });
        } catch (error) {
            messages.push({
                id: (Date.now() + 1).toString(),
                text: 'Desculpe, ocorreu um erro. Tente novamente.',
                sender: 'bot'
            });
        } finally {
            isTyping = false;
            renderMessages();
        }
    }

    // API pública do widget
    window.ivibeChatWidget = {
        open: function() {
            isOpen = true;
            chatWindow.classList.add('open');
            renderMessages();
        },
        close: function() {
            isOpen = false;
            chatWindow.classList.remove('open');
        },
        toggle: function() {
            if (isOpen) {
                this.close();
            } else {
                this.open();
            }
        },
        send: function(event) {
            if (event) event.preventDefault();
            if (isTyping) return;

            const input = document.getElementById('ivibe-chat-input');
            const text = input.value.trim();
            if (!text) return;

            input.value = '';
            sendMessage(text);
        }
    };

    // Event listeners
    chatButton.addEventListener('click', () => {
        window.ivibeChatWidget.toggle();
    });

    // Inicializar
    renderMessages();
})();
