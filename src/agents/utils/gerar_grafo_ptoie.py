import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import csv
import os
import spacy
from spacy.cli import download

MODEL_NAME = "pt_core_news_lg"
# Carrega o modelo de português do spaCy
try:
    nlp = spacy.load(MODEL_NAME)
except OSError:
    download(MODEL_NAME)  # baixa o modelo diretamente
    nlp = spacy.load(MODEL_NAME)

def save_graph_sentence(idSentenca, graph, path_output_folder):
    pasta_destino = os.path.join(path_output_folder, "PTOIE-Flair/graph_by_sentences")
    os.makedirs(pasta_destino, exist_ok=True)

    nome_arquivo = f"G_PTOIE-Flair_sentence_{idSentenca}.gml"
    gml_path = os.path.join(pasta_destino, nome_arquivo)
    nx.write_gml(graph, gml_path)

def save_graph_completo(graph, path_output_folder):
    pasta_destino = os.path.join(path_output_folder, "PTOIE-Flair/complete_graph")
    os.makedirs(pasta_destino, exist_ok=True)

    nome_arquivo = f"G_PTOIE-Flair_complete.gml"
    gml_path = os.path.join(pasta_destino, nome_arquivo)

    nx.write_gml(graph, gml_path)


def generateGraphs(path_csv_extractions, path_output_folder):
    df_extracoes = pd.read_csv(path_csv_extractions, delimiter=';', quotechar='"')
    df_extracoes.columns = df_extracoes.columns.str.strip()

    # Cria o grafo direcionado (Directed Graph)
    G = None
    G_Completo = nx.DiGraph()
    id_graph = 1

    for index, row in df_extracoes.iterrows():
        arg1 = row['ARG1']
        arg2 = row['ARG2']
        rel = row['REL']
        
        if not pd.isna(row["ID SENTENÇA"]):
            if(G != None):
                save_graph_sentence(id_graph, G, path_output_folder)
                id_graph += 1
            G = nx.DiGraph()

        if pd.isna(arg1) or pd.isna(rel) or pd.isna(arg2):
            continue

        arg1 = str(arg1).strip().replace('""', '')
        doc = nlp(arg1)
        arg1 = " ".join([token.text for token in doc])

        arg2 = str(arg2).strip().replace('""', '')
        doc = nlp(arg2)
        arg2 = " ".join([token.text for token in doc])

        rel = str(rel).strip().replace('""', '')
        doc = nlp(rel)
        rel = " ".join([token.text for token in doc])

        G.add_node(arg1)
        G.add_node(arg2)

        G.add_edge(arg1, arg2, label=rel)
        G_Completo.add_node(arg1)
        G_Completo.add_node(arg2)
        G_Completo.add_edge(arg1, arg2, label=rel)

    save_graph_sentence(id_graph, G, path_output_folder)
    save_graph_completo(G_Completo, path_output_folder)