from agents.constructorDPTOIEPYAgent import ConstructorDPTOIEPYAgent
from agents.contructorPTOIEAgent import ConstructorPTOIEAgent
from agents.contructorDPTOIEAgent import ConstructorDPTOIEAgent
from agents.avaliadorAgent import AvaliadorAgent
from agents.webgateway_agent import WebGatewayAgent
import asyncio
import spade


JID_AGENTES_CONSTRUTURES = [
    ("constructor_dptoie_py@localhost", ConstructorDPTOIEPYAgent),
    ("constructor_ptoie@localhost", ConstructorPTOIEAgent),
    ("constructor_dptoie@localhost", ConstructorDPTOIEAgent)
]


AVALIADOR_JID = "avaliador@localhost"
GATEWAY_JID = "gateway@localhost"

PASSWORD = "PASSWORD"



async def startNewConstructorAgent(JID_agent, password, class_agent):
    await class_agent(JID_agent, password).start()

async def startAvaliadorAgent(JID_agent, password, jid_agentes_construtores):
     return await AvaliadorAgent(JID_agent, password, jid_agentes_construtores).start()

async def startGatewayAgent(JID_agent, password, jid_agentes_contrutores):
    return await WebGatewayAgent(JID_agent, password, jid_agentes_contrutores).start()

# FUNÇÃO PRINCIPAL PARA EXECUTAR O SISTEMA
async def main():
    for(JID, class_agent) in JID_AGENTES_CONSTRUTURES:
        await startNewConstructorAgent(JID, PASSWORD, class_agent)

    await startAvaliadorAgent(AVALIADOR_JID, PASSWORD, JID_AGENTES_CONSTRUTURES)

    await startGatewayAgent(GATEWAY_JID, PASSWORD, JID_AGENTES_CONSTRUTURES)

    print("\n--- Agentes em execução. Pressione CTRL+C para parar. ---")
    await asyncio.Future() 


if __name__ == "__main__":
    spade.run(main())