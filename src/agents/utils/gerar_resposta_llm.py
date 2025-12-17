import os
from google import genai
from google.genai.errors import APIError
import requests

from groq import Groq
from openai import OpenAI
import networkx as nx
import random
import os


prompt_parte1 = f"""
Role/Persona: Você é um Especialista Sênior em Processamento de Linguagem Natural (NLP), com foco em avaliação de sistemas de Extração de Informação Aberta (OpenIE).
Contexto: Estou realizando um estudo comparativo entre diferentes modelos de OpenIE. Eu tenho um conjunto de dados onde diferentes modelos extraíram informações para gerar Grafos de Conhecimento. Vou fornecer a você os dados brutos de 10 grafos de conhecimento gerados por cada modelo (representados como listas de triplas: Sujeito, Predicado, Objeto).
Sua Tarefa: Sua tarefa é analisar a qualidade semântica e estrutural dessas extrações e determinar qual modelo performou melhor.
Critérios de Avaliação: Para cada modelo, atribua uma nota de 1 a 10 baseada nos seguintes pilares:
Quantidade de fatos extraídos por sentença: esse é um ponto muito importante: É melhor um modelo levemente redundante que um modelo que extrai poucos fatos.
Coerência Semântica: As triplas fazem sentido gramatical e lógico? (Ex: evitar triplas quebradas como ("O cão", "é", "de")).
Independência Contextual: A tripla faz sentido sozinha ou depende de texto anterior que foi perdido?
Expressividade do Predicado: O predicado captura a relação corretamente ou é vago demais? 
Atomicidade: O modelo conseguiu separar informações complexas em triplas atômicas ou criou "nós gigantes" com frases inteiras?
Redundância/Ruído: O modelo gerou muitas triplas duplicadas ou irrelevantes?

Formato dos Dados: Abaixo estão os dados. Os dados estão organizados por modelo.

--- INÍCIO DOS DADOS ---\n
"""

prompt_parte2 = """"
\n--- FIM DOS DADOS ---
A saída deve ser um texto extruturado sem nenhum tipo de marcação e não sugerir próximos passos.
Saída Esperada:
Uma análise Comparativa
Uma tabela de pontuação (0-10)
Um Veredito: Indique qual é o "Melhor Modelo" para a construção de um Knowledge Graph.
"""


def get_sentenca(input_path_txt, i):
    try:
        with open(input_path_txt, 'r', encoding='utf-8') as arquivo:
            for indice, linha in enumerate(arquivo, start=1):
                if indice == i:
                    return linha.rstrip() # rstrip remove a quebra de linha (\n) no final
        return None

    except FileNotFoundError:
        return "Erro: Arquivo não encontrado."
    except Exception as e:
        return f"Ocorreu um erro: {e}"


def get_grafos_aleatorios(input_path_txt, path, modelos, qtd_grafos):
    quantidade_a_sortear = min(10, qtd_grafos)
    indices_aleatorios = random.sample(range(1, qtd_grafos + 1), quantidade_a_sortear)
    
    # Dicionário para armazenar os grafos: { 'nome_do_modelo': [{sentenca, grafo}] }
    grafos_por_modelo = {}

    for modelo in modelos:
        lista_grafos_modelo = []
        model_path = os.path.join(path, modelo,"graph_by_sentences")
        for i in indices_aleatorios:
            nome_arquivo = f"G_{modelo}_sentence_{i}.gml"
            caminho_grafo = os.path.join(model_path, nome_arquivo)
            
            try:
                sentenca = get_sentenca(input_path_txt, i)
                G = nx.read_gml(caminho_grafo)
                
                lista_grafos_modelo.append({
                    "sentenca": sentenca,
                    "grafo": G
                })
                
            except FileNotFoundError:
                print(f"Aviso: Arquivo {nome_arquivo} não encontrado em {model_path}.")
            except Exception as e:
                print(f"Erro ao ler {nome_arquivo}: {e}")
        
        grafos_por_modelo[modelo] = lista_grafos_modelo

    return grafos_por_modelo

# Exemplo de uso:
# pastas_alvo = ['dados/experimento_1', 'dados/experimento_2']
# resultado = get_grafos_aleatorios(pastas_alvo, 100)



def feedback(input_path_txt, path, modelos, qtd_sentencas) -> str:

    grafos = get_grafos_aleatorios(input_path_txt, path, modelos, qtd_sentencas)
    string_grafos_modelos = ""
    for modelo in modelos:
        string_grafos_modelos += f"Modelo {modelo}:\n"
        for i in range(0, len(grafos[modelo])):
            myEdges = []
            for edge in grafos[modelo][i]["grafo"].edges(data=True):
                myEdges.append((edge[0], edge[2]["label"], edge[1]))
            string_grafos_modelos += f"Sentença {i + 1}: {grafos[modelo][i]["sentenca"]}\n"
            string_grafos_modelos += f"Grafo: {str(myEdges)}\n\n"
        string_grafos_modelos += "\n"

    prompt = prompt_parte1 + string_grafos_modelos + prompt_parte2
    return obter_resposta_openai(prompt_usuario=prompt)
    

def obter_resposta_gemini(prompt_usuario: str, modelo: str = "gemini-2.5-flash-lite"):
    api_key = "apikey"
    try:
        with genai.Client(api_key=api_key) as client:
            response = client.models.generate_content(
                model=modelo,
                contents=prompt_usuario,
            )
            return response.text

    except APIError as e:
        return f"🔥 Erro da API do Google: {e}"
    except Exception as e:
        return f"💀 Erro inesperado: {e}"


def obter_resposta_groq(prompt_usuario):
    API_KEY = 'apikey'


    client = Groq(
        api_key=API_KEY,
    )

    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt_usuario,
            }
        ],
        model="llama-3.3-70b-versatile",
    )

    print(chat_completion.choices[0].message.content)


def obter_resposta_openai(prompt_usuario):
    client = OpenAI(api_key="apikey")
    try:    
        response = client.responses.create(
            model="gpt-4o-mini-2024-07-18",
            input=prompt_usuario
        )
        return response.output_text

    except Exception as e:
        return f"🔥 Erro da API do GPT: {e}"