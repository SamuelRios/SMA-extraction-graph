import spade
from spade.behaviour import OneShotBehaviour
from spade.behaviour import CyclicBehaviour
from spade.message import Message
from spade.template import Template
from slixmpp.jid import JID
from aiohttp import web # Biblioteca HTTP assíncrona
import json
import uuid
import socketio

HTTP_PORT = 8080 # Porta que o Agente Gateway irá escutar as requisições HTTP do Flask
GATEWAY_JID = "gateway@localhost"
AVALIADOR_JID = "avaliador@localhost"
GATEWAY_PASSWORD = "gatewaypassword"


@web.middleware
async def cors_middleware(request, handler):
    # Preflight
    if request.method == "OPTIONS":
        response = web.Response(status=200)
    else:
        response = await handler(request)

    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "*"
    response.headers["Access-Control-Allow-Credentials"] = "true"

    return response

sio = socketio.AsyncServer(
    async_mode="aiohttp",
    cors_allowed_origins="*",
    max_http_buffer_size=10_000_000,
    transports=["websocket"],
)

def generate_process_id():
    return str(uuid.uuid4())

# --- 1. FUNÇÃO DE CALLBACK HTTP ---
async def handle_request(request):
    """
    Função que será chamada quando o Agente Gateway receber um POST HTTP
    no endpoint /iniciar_processamento.
    """
    try:
        data = await request.json()
        if not data.get('input_path') :
            return web.json_response(
                {"status": "erro", "mensagem": "Parâmetro 'input_path' não encontrado."}, 
                status=400
            )
        if not data.get('output_path') :
            return web.json_response(
                {"status": "erro", "mensagem": "Parâmetro 'caminho_json' não encontrado."}, 
                status=400
            )
        
        print(f"[GATEWAY RECEBIDO]: Recebida solicitação HTTP.")

        process_id = generate_process_id()

        data["id_processamento"] = process_id

        metadata = {
            "id_processamento": process_id,
            "input_path_txt": data['input_path'],
            "output_path": data["output_path"]
        }

        agente_gateway = request.app['agent']
        
        msg_avaliador = Message(to=AVALIADOR_JID)
        msg_avaliador.set_metadata("performative", "REQUEST")
        msg_avaliador.body = json.dumps(metadata, indent=4)   
        agente_gateway.add_behaviour(SendMsgBehaviour(msg_avaliador))


        data_string = json.dumps(data, indent=4)

        for (jid_contrutor, cls) in agente_gateway.jid_agentes_contrutores:
            msg_construtor = Message(to=jid_contrutor)
            msg_construtor.set_metadata("performative", "REQUEST")
            msg_construtor.body = data_string
            
            agente_gateway.add_behaviour(SendMsgBehaviour(msg_construtor))

        return web.json_response(
            {"status": "sucesso", "mensagem": "Solicitação encaminhada ao Agente Constructor."}, 
            status=202
        )

    except Exception as e:
        print(f"[GATEWAY ERRO]: Erro no processamento da requisição: {e}")
        return web.json_response({"status": "erro", "mensagem": str(e)}, status=500)

class SendMsgBehaviour(OneShotBehaviour):
    """Comportamento temporário para enviar a mensagem XMPP."""
    def __init__(self, msg):
        super().__init__()
        self.msg = msg

    async def run(self):
        await self.send(self.msg)
        print(f"[GATEWAY ENVIADO]: Mensagem XMPP para {self.msg.to} enviada com sucesso.")


class SendResultsBehaviour(CyclicBehaviour):
    """
    Comportamento que escuta por mensagens XMPP de outros agentes 
    (ex: Avaliador) e retransmite a carga útil via WebSocket para os clientes.
    """
    async def run(self):

        msg = await self.receive(timeout=10) # Timeout para não bloquear indefinidamente
        
        if msg:
            print("MSG RECEBIDA >.>")
            try:
                data = json.loads(msg.body)
                await self.agent.sio.emit("resultados", data)
                
                print(f"[WS EMITIDO]: Mensagem WebSocket enviada.")
                
            except json.JSONDecodeError:
                print(f"[ERRO JSON]: Mensagem recebida não é um JSON válido. Corpo: {msg.body[:50]}...")
            except Exception as e:
                print(f"[ERRO WS]: Falha ao emitir mensagem WebSocket: {e}")


class HTTPServerBehaviour(OneShotBehaviour):
    async def run(self):
        print("[GATEWAY]: Iniciando servidor HTTP aiohttp...")
        
        app = web.Application(middlewares=[cors_middleware])
        app['agent'] = self.agent 

        sio.attach(app)

        app.add_routes([
            web.post('/iniciar_processamento', handle_request),
        ])

        sio.on("connect", self.connect)
        sio.on("disconnect", self.disconnect)
        
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, host='localhost', port=HTTP_PORT)
        
        print(f"[GATEWAY]: Servidor escutando em http://localhost:{HTTP_PORT}/iniciar_processamento")
        await site.start()

    async def connect(self, sid, environ):
        """Chamado quando um cliente WebSocket se conecta."""
        print(f"[WS] Cliente conectado: {sid}")
        # Você pode usar self.agent para interagir com o agente SPADE

    async def disconnect(self, sid):
        """Chamado quando um cliente WebSocket se desconecta."""
        print(f"[WS] Cliente desconectado: {sid}")


# --- 3. CLASSE DO AGENTE ---
class WebGatewayAgent(spade.agent.Agent):
    sio = sio
    def __init__(self, jid, password, jid_agentes_contrutores):
            super().__init__(jid, password)
            self.jid_agentes_contrutores = jid_agentes_contrutores

    async def setup(self):
        self.add_behaviour(HTTPServerBehaviour())

        template = Template(sender=JID(AVALIADOR_JID), metadata={"performative": "INFORM"}) 
        self.add_behaviour(SendResultsBehaviour(), template)
        print(f"[GATEWAY]: Agente {self.jid} configurado.")



