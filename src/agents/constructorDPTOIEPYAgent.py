import os
import spade
from spade.behaviour import CyclicBehaviour
from spade.behaviour import OneShotBehaviour
from spade.message import Message
from spade.template import Template
from slixmpp.jid import JID
import subprocess
from pathlib import Path
import json
# from extratores.DPTOIE_PY.src.main_agent import mainDPTOIE
from agents.utils.gerar_grafo_dptoie_py import generateGraphs

GATEWAY_JID = "gateway@localhost"
BASE_DIR = Path(__file__).resolve().parent  
DPTOIE_PATH = "../extratores/DPTOIE_PY"
MODEL_NAME = "DPTOIE-PY"
AVALIADOR_JID = "avaliador@localhost"

class ExtractBehaviour(CyclicBehaviour):
    """Escuta mensagens do Gateway, processa e envia para o Modifier."""
    async def run(self):
        
        msg = await self.receive(timeout=10)
        if msg:
            
            data = json.loads(msg.body)
            process_id = data["id_processamento"]
            input_path = data["input_path"]
            output_path = data["output_path"]
            pasta_destino = output_path + f"/{MODEL_NAME}"
            os.makedirs(pasta_destino, exist_ok=True)
            csv_extractions_path = pasta_destino + "/extractions_dptoie.csv"
            print(f"[DPTOIE-PY]: Extração pelo DPTOIE-PY iniciada...")
            try:
                commandLine = f"cd ./src/extratores/DPTOIE_PY && poetry install && poetry run python -m src.main -i \"{input_path}\" -o \"{csv_extractions_path}\""
                # result = subprocess.run(commandLine, shell=True, check=True, capture_output=True, text=True)
                print(f"[DPTOIE-PY]: Extração pelo DPTOIE-PY concluída.")
                self.agent.add_behaviour(GenerateGraphBehaviour(process_id, csv_extractions_path, output_path))
            except subprocess.CalledProcessError as e:
                print("[DPTOIE-PY ERRO] Falha ao fazer as extrações do DPTOIE!")
                print("[DPTOIE-PY ERRO] Código de erro:", e.returncode)
                print("[DPTOIE-PY ERRO] Saída de erro:", e.stderr)
            

class GenerateGraphBehaviour(OneShotBehaviour):
    def __init__(self, process_id, input_path, output_path):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.process_id = process_id

    async def run(self):
        print(f"[DPTOIE-PY]: Geração dos grafos DPTOIE-PY iniciado...")
        # generateGraphs(self.input_path, self.output_path)
        print(f"[DPTOIE-PY]: Grafos DPTOIE-PY gerados com sucesso.")

        data = {
            "id_processamento": self.process_id,
            "model_name": MODEL_NAME,
        }

        msg_avaliador = Message(to=AVALIADOR_JID)
        msg_avaliador.set_metadata("performative", "INFORM")
        msg_avaliador.body = json.dumps(data, indent=4)
        await self.send(msg_avaliador)

# --- 2. CLASSE DO AGENTE ---
class ConstructorDPTOIEPYAgent(spade.agent.Agent):
    async def setup(self):
        # Definir o template para que apenas as mensagens esperadas cheguem ao comportamento
        template = Template(sender=JID(GATEWAY_JID), metadata={"performative": "REQUEST"})
        
        # Adiciona o comportamento e aplica o template
        self.add_behaviour(ExtractBehaviour(), template)
        print(f"[DPTOIE-PY]: Agente {self.jid} configurado e escutando mensagens.")

