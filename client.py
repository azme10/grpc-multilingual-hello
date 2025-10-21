import grpc
import hello_pb2
import hello_pb2_grpc

def test_connection(server_address):
    """Tester la connexion au serveur"""
    try:
        with grpc.insecure_channel(server_address) as channel:
            grpc.channel_ready_future(channel).result(timeout=5)
            return True
    except grpc.FutureTimeoutError:
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def simple_rpc(stub, lang, name):
    """Appel RPC simple - SayHello"""
    try:
        print(f"\n📤 Envoi de la requête (langue: {lang}, nom: {name})...")
        response = stub.SayHello(hello_pb2.LanguageRequest(lang=lang, name=name))
        print(f"✅ Réponse du serveur: {response.message}")
        return True
    except grpc.RpcError as e:
        print(f"❌ Erreur RPC: {e.code()}")
        print(f"   Détails: {e.details()}")
        return False

def streaming_rpc(stub, lang, name, count):
    """Appel RPC avec streaming - StreamHello"""
    try:
        print(f"\n🔄 Démarrage du streaming ({count} messages)...")
        print(f"   Langue: {lang}, Nom: {name}\n")
        
        responses = stub.StreamHello(hello_pb2.LanguageRequest(lang=lang, name=name, count=count))
        
        for response in responses:
            print(f"   📨 Message #{response.index}: {response.message}")
        
        print("\n✅ Streaming terminé!")
        return True
    except grpc.RpcError as e:
        print(f"❌ Erreur RPC: {e.code()}")
        print(f"   Détails: {e.details()}")
        return False

def main():
    print("=" * 70)
    print("🌐 CLIENT gRPC - HelloWorld Multilingue")
    print("=" * 70)
    
    # Demander l'adresse du serveur
    server_ip = input("\n📍 Entrez l'adresse IP du serveur (ex: 192.168.1.105 ou localhost): ").strip()
    
    if not server_ip:
        server_ip = "localhost"
        print(f"   → Utilisation de {server_ip} par défaut")
    
    # Ajouter le port si nécessaire
    if ':' not in server_ip:
        server_address = f"{server_ip}:50051"
    else:
        server_address = server_ip
    
    # Tester la connexion
    print(f"\n🔍 Test de connexion à {server_address}...")
    if not test_connection(server_address):
        print(f"❌ Impossible de se connecter au serveur {server_address}")
        print("\n💡 Vérifications à faire:")
        print("   1. Le serveur est-il lancé?")
        print("   2. L'adresse IP est-elle correcte?")
        print("   3. Les deux PCs sont-ils sur le même réseau?")
        print("   4. Le pare-feu autorise-t-il le port 50051?")
        return
    
    print("✅ Connexion au serveur réussie!\n")
    
    # Créer le stub
    channel = grpc.insecure_channel(server_address)
    stub = hello_pb2_grpc.HelloServiceStub(channel)
    
    # Demander le nom
    name = input("👤 Entrez votre nom: ").strip()
    if not name:
        name = "User"
    
    # Choisir la langue
    print("\n🌍 Choisissez une langue:")
    print("   1 : Français (fr)")
    print("   2 : Anglais (en)")
    print("   3 : Arabe (ar)")
    
    choice = input("\nVotre choix (1-3): ").strip()
    
    lang_map = {"1": "fr", "2": "en", "3": "ar"}
    lang = lang_map.get(choice, "en")
    
    # Test 1: RPC Simple
    print("\n" + "=" * 70)
    print("TEST 1: RPC Simple (SayHello)")
    print("=" * 70)
    simple_rpc(stub, lang, name)
    
    # Test 2: RPC Streaming
    print("\n" + "=" * 70)
    print("TEST 2: RPC Streaming (StreamHello)")
    print("=" * 70)
    
    test_streaming = input("\n❓ Voulez-vous tester le streaming? (o/n): ").lower()
    if test_streaming == 'o':
        try:
            count = int(input("   Combien de messages? (1-10): "))
            count = max(1, min(count, 10))  # Entre 1 et 10
        except:
            count = 5
        
        streaming_rpc(stub, lang, name, count)
    
    print("\n" + "=" * 70)
    print("✅ Tests terminés!")
    print("=" * 70)
    
    channel.close()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Programme arrêté par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
