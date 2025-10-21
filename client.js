const grpc = require('@grpc/grpc-js');
const protoLoader = require('@grpc/proto-loader');
const path = require('path');

const PROTO_PATH = path.join(__dirname, 'hello.proto');
const packageDefinition = protoLoader.loadSync(PROTO_PATH, {
  keepCase: true,
  longs: String,
  enums: String,
  defaults: true,
  oneofs: true
});

// Comme il n'y a pas de package, on prend directement HelloService
const helloProto = grpc.loadPackageDefinition(packageDefinition);

const target = '10.244.216.217:50051';  // ton IP serveur
const client = new helloProto.HelloService(target, grpc.credentials.createInsecure());

const args = process.argv.slice(2);
if (args.length < 2) {
  console.log('Usage: node client.js <lang> <name>');
  process.exit(1);
}
const [lang, name] = args;

// --- RPC simple ---
client.SayHello({ lang, name }, (err, response) => {
  if (err) return console.error(err);
  console.log(`✅ SayHello: ${response.message}`);
});

// --- RPC streaming ---
const stream = client.StreamHello({ lang, name, count: 5 });
stream.on('data', reply => console.log(`#${reply.index}: ${reply.message}`));
stream.on('error', err => console.error('Streaming error:', err));
stream.on('end', () => console.log('Streaming terminé'));