# server.py
from concurrent import futures
import time
import grpc
import hello_pb2
import hello_pb2_grpc

class HelloService(hello_pb2_grpc.HelloServiceServicer):
    def SayHello(self, request, context):
        lang = request.lang.lower()
        name = request.name or "User"
        msg = self._greeting(lang, name)
        return hello_pb2.HelloReply(message=msg, index=0)

    def StreamHello(self, request, context):
        lang = request.lang.lower()
        name = request.name or "User"
        count = request.count if request.count > 0 else 5
        for i in range(1, count+1):
            if context.is_active():
                yield hello_pb2.HelloReply(message=self._greeting(lang, f"{name} #{i}"), index=i)
                time.sleep(1)  # small delay to observe streaming
            else:
                break

    def _greeting(self, lang, name):
        if lang == "fr":
            return f"Bonjour, {name} !"
        elif lang == "ar":
            # simple arabic greeting (utf-8)
            return f"مرحبا، {name}!"
        else:
            return f"Hello, {name}!"

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    hello_pb2_grpc.add_HelloServiceServicer_to_server(HelloService(), server)
    server.add_insecure_port('[::]:50051')  # bind to all interfaces
    server.start()
    print("✅ Serveur démarré sur 0.0.0.0:50051")
    print("📡 En attente de connexions...")
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur...")
        server.stop(0)

if __name__ == "__main__":
    serve()