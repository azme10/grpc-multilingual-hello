#!/usr/bin/env python3
"""
Serveur Web Bridge - Fait le pont entre le client web mobile et le serveur gRPC
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import grpc
import hello_pb2
import hello_pb2_grpc

app = Flask(__name__)
CORS(app)  # Permet les requêtes depuis le smartphone

GRPC_SERVER = 'localhost:50051'

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>gRPC Client Mobile</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 500px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                padding: 30px;
            }
            h1 {
                text-align: center;
                color: #667eea;
                margin-bottom: 30px;
                font-size: 28px;
            }
            .emoji {
                font-size: 48px;
                text-align: center;
                margin-bottom: 20px;
            }
            label {
                display: block;
                margin-bottom: 8px;
                color: #333;
                font-weight: 600;
            }
            input, select {
                width: 100%;
                padding: 15px;
                margin-bottom: 20px;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                font-size: 16px;
                transition: border-color 0.3s;
            }
            input:focus, select:focus {
                outline: none;
                border-color: #667eea;
            }
            button {
                width: 100%;
                padding: 15px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 18px;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.2s;
                margin-bottom: 10px;
            }
            button:active {
                transform: scale(0.98);
            }
            button:disabled {
                background: #ccc;
                cursor: not-allowed;
            }
            #result {
                margin-top: 20px;
                padding: 20px;
                border-radius: 10px;
                display: none;
            }
            #result.success {
                background: #d4edda;
                border: 2px solid #28a745;
                color: #155724;
            }
            #result.error {
                background: #f8d7da;
                border: 2px solid #dc3545;
                color: #721c24;
            }
            #result.streaming {
                background: #d1ecf1;
                border: 2px solid #17a2b8;
                color: #0c5460;
            }
            .message {
                font-size: 18px;
                margin: 10px 0;
                padding: 10px;
                background: rgba(255,255,255,0.5);
                border-radius: 5px;
            }
            .loading {
                text-align: center;
                color: #667eea;
                margin: 10px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="emoji">🌐📱</div>
            <h1>Client gRPC Mobile</h1>
            
            <label for="name">👤 Votre nom:</label>
            <input type="text" id="name" placeholder="Entrez votre nom" value="Mobile User">
            
            <label for="lang">🌍 Langue:</label>
            <select id="lang">
                <option value="fr">🇫🇷 Français</option>
                <option value="en">🇬🇧 English</option>
                <option value="ar">🇸🇦 العربية</option>
            </select>
            
            <button onclick="sendSimple()">📤 Envoyer Simple</button>
            <button onclick="sendStream()">🔄 Envoyer Streaming (5 messages)</button>
            
            <div id="result"></div>
        </div>

        <script>
            const API_URL = window.location.origin;
            
            function showResult(message, type) {
                const result = document.getElementById('result');
                result.innerHTML = message;
                result.className = type;
                result.style.display = 'block';
            }
            
            function showLoading() {
                showResult('<div class="loading">⏳ Envoi en cours...</div>', 'streaming');
            }
            
            async function sendSimple() {
                const name = document.getElementById('name').value || 'User';
                const lang = document.getElementById('lang').value;
                
                showLoading();
                
                try {
                    const response = await fetch(`${API_URL}/grpc/hello`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ name, lang })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        showResult(`<div class="message">✅ ${data.message}</div>`, 'success');
                    } else {
                        showResult(`<div class="message">❌ Erreur: ${data.error}</div>`, 'error');
                    }
                } catch (error) {
                    showResult(`<div class="message">❌ Erreur de connexion: ${error}</div>`, 'error');
                }
            }
            
            async function sendStream() {
                const name = document.getElementById('name').value || 'User';
                const lang = document.getElementById('lang').value;
                
                showResult('<div class="loading">🔄 Streaming en cours...</div>', 'streaming');
                
                try {
                    const response = await fetch(`${API_URL}/grpc/stream`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ name, lang, count: 5 })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        let html = '<div class="loading">✅ Messages reçus:</div>';
                        data.messages.forEach(msg => {
                            html += `<div class="message">#${msg.index}: ${msg.message}</div>`;
                        });
                        showResult(html, 'success');
                    } else {
                        showResult(`<div class="message">❌ Erreur: ${data.error}</div>`, 'error');
                    }
                } catch (error) {
                    showResult(`<div class="message">❌ Erreur de connexion: ${error}</div>`, 'error');
                }
            }
        </script>
    </body>
    </html>
    '''

@app.route('/grpc/hello', methods=['POST'])
def grpc_hello():
    """Simple RPC call"""
    try:
        data = request.json
        name = data.get('name', 'User')
        lang = data.get('lang', 'en')
        
        with grpc.insecure_channel(GRPC_SERVER) as channel:
            stub = hello_pb2_grpc.HelloServiceStub(channel)
            response = stub.SayHello(hello_pb2.LanguageRequest(lang=lang, name=name))
            
            return jsonify({
                'success': True,
                'message': response.message
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/grpc/stream', methods=['POST'])
def grpc_stream():
    """Streaming RPC call"""
    try:
        data = request.json
        name = data.get('name', 'User')
        lang = data.get('lang', 'en')
        count = data.get('count', 5)
        
        with grpc.insecure_channel(GRPC_SERVER) as channel:
            stub = hello_pb2_grpc.HelloServiceStub(channel)
            responses = stub.StreamHello(
                hello_pb2.LanguageRequest(lang=lang, name=name, count=count)
            )
            
            messages = []
            for response in responses:
                messages.append({
                    'message': response.message,
                    'index': response.index
                })
            
            return jsonify({
                'success': True,
                'messages': messages
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("=" * 70)
    print("🌐 Serveur Web Bridge pour Client Mobile")
    print("=" * 70)
    print("\n📱 Ouvre cette URL sur ton smartphone:")
    print(f"\n   http://192.168.1.11:8080/")
    print("\n💡 Assure-toi que:")
    print("   1. Le serveur gRPC (server.py) tourne sur localhost:50051")
    print("   2. Ton smartphone est sur le même réseau WiFi")
    print("   3. Le pare-feu autorise le port 8080")
    print("=" * 70)
    
    app.run(host='0.0.0.0', port=8080, debug=True)
