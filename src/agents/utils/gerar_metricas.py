import networkx as nx
import itertools

def contract(texto):
    expandidas =  {
        ("em", "o"): "no",
        ("em", "a"): "na",
        ("em", "os"): "nos",
        ("em", "as"): "nas",
        ("de", "o"): "do",
        ("de", "a"): "da",
        ("en", "o"): "no",
        ("en", "a"): "na",
        ("de", "os"): "dos",
        ("a", "o"): "ao",
        ("de", "as"): "das",
        ("a", "a"): "à",
        ("por", "o"): "pelo",
        ("por", "a"): "pela",
        ("en", "os"): "nos",
        ("a", "os"): "aos",
        ("en", "as"): "nas",
        ("a", "as"): "às",
        ("de", "um"): "dum",
        ("de", "umas"): "duma",
        ("por", "os"): "pelos",
        ("em", "um"): "num",
        ("em", "uma"): "numa",
        ("por", "as"): "pelas",
        ("de", "outros"): "doutros",
        ("em", "alguns"): "nalguns",
        ("de", "alguns"): "dalguns",
        ("em", "outras"): "noutras",
        ("de", "algumas"): "dalgumas",
        ("de", "outra"): "doutra",
        ("em", "outros"): "noutros",
        ("em", "algumas"): "nalgumas",
        ("de", "outras"): "doutras",
        ("em", "outro"): "noutro",
        ("de", "onde"): "donde",
        ("de", "outro"): "doutro",
        ("em", "outra"): "noutra",
        ("de", "alguma"): "dalguma",
        ("de", "algum"): "dalgum",
        ("de", "alguém"): "dalguém",
    }

    tokens = texto.split()
    resultado = []

    i = 0
    while i < len(tokens):
        # Se faltam dois tokens, tentar contrair
        if i + 1 < len(tokens):
            par = (tokens[i].lower(), tokens[i+1].lower())
            if par in expandidas:
                resultado.append(expandidas[par])
                i += 2
                continue
                
        # Caso contrário, mantém o token
        resultado.append(tokens[i])
        i += 1

    return " ".join(resultado)

def is_isomorfic(G1, G2):
    
    if(is_subgraph(G1, G2) and is_subgraph(G2, G1)):
        return True
    else: return False

def is_subgraph(G1, G2):
    
    # Verifica vértices
    G1_nodes = []
    for n in G1.nodes():
        G1_nodes.append(contract(n).lower())
    if(len(G1_nodes) == 0): return False
    G2_nodes = []
    for n in G2.nodes():
        G2_nodes.append(contract(n).lower())

    for v in G1_nodes:
        if v not in G2_nodes:
            return False

    # Verifica arestas
    G1_edges = [
        (contract(u).lower(), contract(v).lower(), contract(G1.edges[u, v]["label"]).lower())
        for u, v in G1.edges()
    ]

    G2_edges = [
        (contract(u).lower(), contract(v).lower(), contract(G2.edges[u, v]["label"]).lower())
        for u, v in G2.edges()
    ]

    G2_set = set(G2_edges)
    return all(edge in G2_set for edge in G1_edges)

def getQtdSentencas(input_path_txt):
    contador = 0
    with open(input_path_txt, 'r', encoding='utf-8') as arquivo:
        # Itera sobre cada linha no arquivo
        for linha in arquivo:
            contador += 1
    
    return contador

def gerarMetricas(input_path_txt, array_output_models):
    qtdSentencas = getQtdSentencas(input_path_txt)

    analise = []

    for i in range(1, qtdSentencas + 1):


        graphs = {}

        for model in array_output_models:
            path = f"{model["output_path"]}/G_{model["model_name"]}_sentence_{i}.gml"
            graphs[model["model_name"]] = nx.read_gml(path)

        analise_i = {}

        def grau_medio(grafo):
            n = grafo.number_of_nodes()
            return sum(dict(grafo.degree()).values()) / n if n > 0 else 0

        for model_name, G in graphs.items():
            analise_i[f"G_{model_name}"] = {
                "is_empty": G.number_of_nodes() == 0,
                "qtd_nos": G.number_of_nodes(),
                "grau_medio": grau_medio(G),
            }
            

        for m1_name, m2_name in itertools.combinations(graphs.keys(), 2):
            G1 = graphs[m1_name]
            G2 = graphs[m2_name]

            iso_key = f"isomorphic_{m1_name}_{m2_name}"
            sub_1_2 = f"{m1_name}_sub_{m2_name}"
            sub_2_1 = f"{m2_name}_sub_{m1_name}"

            analise_i[iso_key] = False
            analise_i[sub_1_2] = False
            analise_i[sub_2_1] = False
            
            if G1.number_of_nodes() == 0 or G2.number_of_nodes() == 0:
                continue

            if is_isomorfic(G1, G2):
                analise_i[iso_key] = True
                analise_i[sub_1_2] = True
                analise_i[sub_2_1] = True
            else:
                if is_subgraph(G1, G2):
                    analise_i[sub_1_2] = True
                elif is_subgraph(G2, G1):
                    analise_i[sub_2_1] = True

        analise.append(analise_i)
    return analise


