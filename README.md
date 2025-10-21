# 🌐 TP gRPC - Application Client/Serveur Multilingue

Application distribuée client/serveur utilisant gRPC avec support multilingue (Français, Anglais, Arabe, Espagnol, Tunisien).

## 📋 Description

Ce projet implémente une architecture client/serveur gRPC HelloWorld avec les fonctionnalités suivantes :
- **RPC Simple** : Envoi d'une requête et réception d'une réponse personnalisée
- **RPC Streaming** : Streaming de messages multiples du serveur vers le client
- **Support multilingue** : 5 langues disponibles (FR, EN, AR, ES, TN)
- **Multi-plateformes** : Clients Python, JavaScript/Node.js et Web mobile
- **Tests répartis** : Local, inter-PC et PC-Smartphone

## 🛠️ Technologies Utilisées

- **Backend** : Python 3.x, gRPC, Protocol Buffers
- **Client Desktop** : Python, Node.js
- **Client Mobile** : HTML5/JavaScript avec Flask (Web Bridge)
- **Serveur** : Python avec gRPC

## 📁 Structure du Projet

```
tp-grpc/
├── hello.proto              # Définition Protocol Buffer
├── hello_pb2.py            # Fichiers générés (Python)
├── hello_pb2_grpc.py       # Fichiers générés (Python gRPC)
├── server.py               # Serveur gRPC Python
├── client.py               # Client Python interactif
├── client.js               # Client Node.js
├── web_bridge.py           # Serveur web pour client mobile
├── package.json            # Dépendances Node.js
├── requirements.txt        # Dépendances Python
└── README.md              # Ce fichier
```

## 🚀 Installation

### Prérequis

- Python 3.8+
- Node.js 12+
- pip et npm

### Installation des dépendances Python

```bash
# Créer un environnement virtuel
python3 -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les packages
pip install grpcio grpcio-tools protobuf flask flask-cors
```

### Installation des dépendances Node.js

```bash
npm install @grpc/grpc-js @grpc/proto-loader
```

### Génération des fichiers Protocol Buffer

```bash
# Pour Python
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. hello.proto
```

## 📖 Utilisation

### 1️⃣ Test Local

#### Démarrer le serveur

```bash
source venv/bin/activate
python server.py
```

Le serveur démarre sur `0.0.0.0:50051`

#### Client Python

```bash
source venv/bin/activate
python client.py
```

Interface interactive :
- Entrez l'adresse du serveur (localhost ou IP)
- Choisissez votre nom
- Sélectionnez la langue (1-3)
- Testez RPC simple et streaming

#### Client Node.js

```bash
node client.js fr Mensus    # Français
node client.js en John      # Anglais
node client.js ar Ahmed     # Arabe
```

### 2️⃣ Test Réparti (2 PCs)

**Sur le PC Serveur :**

```bash
# Autoriser le port dans le pare-feu
sudo ufw allow 50051/tcp

# Lancer le serveur
python server.py
```

**Sur le PC Client :**

```bash
# Client Python
python client.py
# Entrez l'adresse IP du serveur : 192.168.x.x

# Ou Client Node.js
node client.js fr YourName
```

> 💡 Assurez-vous que les deux PCs sont sur le même réseau local

### 3️⃣ Test PC-Smartphone

**Sur le PC :**

```bash
# Terminal 1 : Serveur gRPC
python server.py

# Terminal 2 : Serveur Web Bridge
python web_bridge.py

# Autoriser le port 8080
sudo ufw allow 8080/tcp
```

**Sur le Smartphone Android/iOS :**

1. Connectez-vous au même réseau WiFi que le PC
2. Ouvrez votre navigateur
3. Accédez à : `http://[IP_DU_PC]:8080/`
4. Utilisez l'interface mobile pour :
   - Entrer votre nom
   - Choisir la langue
   - Tester RPC simple
   - Tester streaming

Pour trouver l'IP du PC :
```bash
ip addr show | grep "inet " | grep -v "127.0.0.1"
```

## 📡 API Protocol Buffer

```protobuf
syntax = "proto3";

service HelloService {
  rpc SayHello(LanguageRequest) returns (HelloReply) {}
  rpc StreamHello(LanguageRequest) returns (stream HelloReply) {}
}

message LanguageRequest {
  string lang = 1;   // "fr", "en", "ar"
  string name = 2;   // Nom de l'utilisateur
  int32 count = 3;   // Nombre de messages (streaming)
}

message HelloReply {
  string message = 1;  // Message de salutation
  int32 index = 2;     // Index (pour streaming)
}
```

## 🌍 Langues Supportées

| Code | Langue | Exemple |
|------|--------|---------|
| `fr` | Français | Bonjour, [Nom] ! |
| `en` | Anglais | Hello, [Nom] ! |
| `ar` | Arabe | مرحبا، [Nom]! |
| `es` | Espagnol | Hola, [Nom] ! |
| `tn` | Tunisien | Salam Alaykom [Nom] ! |

## 🔧 Configuration

### Port du serveur gRPC
Modifiez dans `server.py` :
```python
server.add_insecure_port('[::]:50051')  # Changer 50051
```

### Port du serveur Web
Modifiez dans `web_bridge.py` :
```python
app.run(host='0.0.0.0', port=8080)  # Changer 8080
```

### Adresse du serveur gRPC pour le client Node.js
Modifiez dans `client.js` :
```javascript
const target = '192.168.x.x:50051';
```

## 🐛 Dépannage

### Erreur "Method not found"
- Vérifiez que le fichier `hello.proto` est identique côté client et serveur
- Régénérez les fichiers Protocol Buffer
- Redémarrez le serveur

### Erreur "Connection refused"
- Vérifiez que le serveur est démarré
- Vérifiez l'adresse IP et le port
- Vérifiez le pare-feu : `sudo ufw status`
- Testez la connexion : `ping [IP_SERVEUR]`

### Problème de port déjà utilisé
```bash
# Trouver le processus utilisant le port
sudo lsof -i :50051
# Ou
sudo netstat -tulpn | grep 50051

# Arrêter le processus
kill [PID]
```

## 📊 Tests Effectués

✅ **Test 1 : Local**
- Serveur et client sur la même machine
- Test RPC simple et streaming

✅ **Test 2 : Réparti (2 PCs)**
- Serveur sur PC1 (192.168.x.x:50051)
- Client Python et Node.js sur PC2
- Communication inter-PC réussie

✅ **Test 3 : PC-Smartphone**
- Serveur gRPC sur PC
- Client web mobile via navigateur smartphone
- Interface responsive et fonctionnelle

## 📝 Auteur

Projet réalisé dans le cadre d'un TP sur les systèmes distribués et gRPC.

## 📄 Licence

Ce projet est à usage éducatif.

## 🔗 Liens Utiles

- [gRPC Official Documentation](https://grpc.io/)
- [Protocol Buffers](https://developers.google.com/protocol-buffers)
- [gRPC Python Quickstart](https://grpc.io/docs/languages/python/quickstart/)
- [gRPC Node.js](https://grpc.io/docs/languages/node/)

---

**Note** : Assurez-vous que tous les PCs/appareils sont sur le même réseau local pour les tests répartis.
