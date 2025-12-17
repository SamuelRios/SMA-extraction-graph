import os
import spade
from spade.behaviour import OneShotBehaviour
from spade.behaviour import CyclicBehaviour
from spade.message import Message
from spade.template import Template
from slixmpp.jid import JID
import subprocess
from pathlib import Path
import json
from agents.utils.gerar_metricas import gerarMetricas
from agents.utils.gerarGraficos import montarGraficos
from agents.utils.gerar_resposta_llm import feedback

GATEWAY_JID = "gateway@localhost"

class addNovoProcessamento(CyclicBehaviour):
    """Escuta mensagens do Gateway, memoriza id do processamento para aguardar resposta dos agentes construtores."""
    async def run(self):
        
        msg = await self.receive(timeout=10)
        if msg:
            data = json.loads(msg.body)
            self.agent.memoria_processamento[data["id_processamento"]] = {
                "input_path_txt": data["input_path_txt"],
                "output_path": data["output_path"],
                "models_name": []
            }
            for (jid, cls) in self.agent.jid_agentes_contrutores:
                template = Template(sender=JID(jid), metadata={"performative": "INFORM"})
                self.agent.add_behaviour(getRespostaConstrutor(jid), template)
                print(f"[Avaliador]: Agente construtor {jid} registrado para aguardo do processamento {data['id_processamento']}.")


class getRespostaConstrutor(CyclicBehaviour):
    """Aguarda resposta dos agentes construtores."""
    def __init__(self, jid_agente):
        super().__init__()
        self.jid_agente = jid_agente

    async def run(self):
        
        msg = await self.receive(timeout=10)
        if msg:
            data = json.loads(msg.body)
            memoria_processamento = self.agent.memoria_processamento[data["id_processamento"]] 
            
            memoria_processamento["models_name"].append(data["model_name"])
            
            if len(memoria_processamento["models_name"]) == len(self.agent.jid_agentes_contrutores):
                print(f"[Avaliador]: Todos os agentes construtores finalizaram o processamento {data['id_processamento']}. Iniciando geração das métricas.")
                self.agent.add_behaviour(GenerateDataAnalyse(data['id_processamento']))

class GenerateDataAnalyse(OneShotBehaviour):
    def __init__(self, id_processamento):
        super().__init__()
        self.id_processamento = id_processamento

    async def run(self):
        memoria_processamento = self.agent.memoria_processamento[self.id_processamento]
        input_path = memoria_processamento["input_path_txt"]
        print(f"[Avaliador]: Geração das métricas iniciada...")
        output_models = []
        for i in range(len(memoria_processamento["models_name"])):
            output_models.append({
                "model_name": memoria_processamento["models_name"][i],
                "output_path": memoria_processamento["output_path"] + f'\\{memoria_processamento["models_name"][i]}\\graph_by_sentences'
            })

        analise = gerarMetricas(input_path, output_models)
        
        data = {
            # "imagens": montarGraficos(analise, memoria_processamento["models_name"], memoria_processamento["output_path"]),
            "mensagem" : feedback(memoria_processamento["input_path_txt"], memoria_processamento["output_path"], memoria_processamento["models_name"], len(analise))
        }
        print(data["mensagem"])

        msg_gateway = Message(to=GATEWAY_JID)
        msg_gateway.set_metadata("performative", "INFORM")
        msg_gateway.body = json.dumps(data, indent=4)
        await self.send(msg_gateway)
        print(f"[Avaliador]: Métricas geradas.")


class AvaliadorAgent(spade.agent.Agent):

    def __init__(self, jid, password, jid_agentes_contrutores):
        super().__init__(jid, password)
        self.memoria_processamento = {}
        self.jid_agentes_contrutores = jid_agentes_contrutores

    
    async def setup(self):

        template = Template(sender=JID(GATEWAY_JID), metadata={"performative": "REQUEST"})
        self.add_behaviour(addNovoProcessamento(), template)
        print(f"[Avaliador]: Agente {self.jid} configurado e escutando mensagens.")

