import matplotlib.pyplot as plt
import numpy as np
import itertools
import io
import base64



def montarGraficos(analise, model_names, output):
    imagens = []
    imagens.append(boxplot_numero_nos(analise, model_names, output))
    imagens.append(boxplot_grau_medio(analise, model_names, output))
    imagens.append(barra_grafos_vazios(analise, model_names, output))
    imagens.append(barras_isomorfismo(analise, model_names, output))
    imagens.append(heatmap_subgrafo(analise, model_names, output))
    return imagens

def boxplot_numero_nos(analise, model_names, output):
    # monta os datasets 
    datasets = [
        [a[f"G_{m}"]["qtd_nos"] for a in analise]
        for m in model_names
    ]

    titulos = model_names
    n = len(datasets)

    fig, axs = plt.subplots(n, 1, figsize=(10, 2.5 * n), sharex=False)

    # garante iterabilidade
    if n == 1:
        axs = [axs]

    for i in range(n):
        axs[i].boxplot(
            datasets[i],
            vert=False,
            patch_artist=True,
            labels=[titulos[i]],
            boxprops=dict(facecolor='white', color='black'),
            medianprops=dict(color='blue', linewidth=2),
            whiskerprops=dict(color='black'),
            capprops=dict(color='black'),
            flierprops=dict(marker='o', color='red', markersize=5)
        )

        if i < n - 1:
            max_val = max(datasets[i])
            step = 1 if max_val <= 50 else 2
            axs[i].set_xticks(np.arange(0, max_val + 1, step))
        else:
            # último gráfico: garante início em 0 e adiciona tick 2 se não existir
            axs[i].set_xlim(left=0)
            current_ticks = axs[i].get_xticks()
            new_ticks = np.unique(np.append(current_ticks, 2))
            axs[i].set_xticks(new_ticks)

        axs[i].set_xlabel("Nós (qtd)")
        axs[i].grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    
    buffer = io.BytesIO()

    fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    png_bytes = buffer.getvalue()
    base64_encoded_bytes = base64.b64encode(png_bytes)
    base64_string = base64_encoded_bytes.decode('utf-8')
    data_uri = f"data:image/png;base64,{base64_string}"
    return data_uri

def boxplot_grau_medio(analise, model_names, output):
    # monta os datasets
    datasets = [
        [a[f"G_{m}"]["grau_medio"] for a in analise]
        for m in model_names
    ]

    titulos = model_names
    n = len(datasets)

    fig, axs = plt.subplots(n, 1, figsize=(10, 2.5 * n), sharex=False)

    # garante que axs seja iterável mesmo com 1 subplot
    if n == 1:
        axs = [axs]

    for i in range(n):
        axs[i].boxplot(
            datasets[i],
            vert=False,
            patch_artist=True,
            labels=[titulos[i]],
            boxprops=dict(facecolor='white', color='black'),
            medianprops=dict(color='blue', linewidth=2),
            whiskerprops=dict(color='black'),
            capprops=dict(color='black'),
            flierprops=dict(marker='o', color='red', markersize=5)
        )

        # lógica de ticks semelhante ao seu exemplo
        max_val = max(datasets[i])
        step = 1 if max_val <= 50 else 2
        axs[i].set_xticks(np.arange(0, max_val + 1, step))

        axs[i].set_xlabel("Grau médio")
        axs[i].grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    
    buffer = io.BytesIO()

    fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    png_bytes = buffer.getvalue()
    base64_encoded_bytes = base64.b64encode(png_bytes)
    base64_string = base64_encoded_bytes.decode('utf-8')
    data_uri = f"data:image/png;base64,{base64_string}"
    return data_uri


def barra_grafos_vazios(analise, model_names, output):
    rates = {
        m: sum(a[f"G_{m}"]["is_empty"] for a in analise)
        for m in model_names
    }

    fig, ax = plt.subplots()
    bars = plt.bar(rates.keys(), rates.values())
    for bar in bars:
        height = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"{int(height)}",
            ha="center",
            va="bottom"
        )
    plt.title("Proporção de grafos vazios")
    plt.ylabel("Proporção")
    
    buffer = io.BytesIO()

    fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    png_bytes = buffer.getvalue()
    base64_encoded_bytes = base64.b64encode(png_bytes)
    base64_string = base64_encoded_bytes.decode('utf-8')
    data_uri = f"data:image/png;base64,{base64_string}"
    return data_uri

def barras_isomorfismo(analise, model_names, output):
    # Descobrir modelos automaticamente
    model_names = sorted({
        k.replace("G_", "")
        for k in analise[0].keys()
        if k.startswith("G_")
    })

    pares = []
    valores = []

    for m1, m2 in itertools.combinations(model_names, 2):
        iso_key = f"isomorphic_{m1}_{m2}"
        iso_key_rev = f"isomorphic_{m2}_{m1}"

        count = sum(
            r.get(iso_key, r.get(iso_key_rev, False))
            for r in analise
        )

        pares.append(f"{m1} × {m2}")
        valores.append(count)

    # Plot
    fig, ax = plt.subplots()
    bars = plt.bar(pares, valores)
    plt.ylabel("Número de sentenças isomórficas")
    plt.title("Isomorfismo entre pares de modelos (valores brutos)")
    plt.xticks(rotation=45, ha="right")
    for bar in bars:
        height = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"{int(height)}",
            ha="center",
            va="bottom"
        )
    plt.tight_layout()
    
    buffer = io.BytesIO()

    fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    png_bytes = buffer.getvalue()
    base64_encoded_bytes = base64.b64encode(png_bytes)
    base64_string = base64_encoded_bytes.decode('utf-8')
    data_uri = f"data:image/png;base64,{base64_string}"
    return data_uri


def heatmap_subgrafo(analise, model_names, output):
    n = len(model_names)
    matrix = np.zeros((n, n))

    for i, m1 in enumerate(model_names):
        for j, m2 in enumerate(model_names):
            if i == j:
                matrix[i, j] = len(analise)  # diagonal = máximo possível
            else:
                sub_key = f"{m1}_sub_{m2}"
                iso_key = f"isomorphic_{m1}_{m2}"
                iso_key_rev = f"isomorphic_{m2}_{m1}"

                count = 0

                for r in analise:
                    is_sub = r.get(sub_key, False)
                    is_iso = r.get(iso_key, r.get(iso_key_rev, False))

                    if (
                        is_sub
                        and not is_iso
                        and not r[f"G_{m1}"]["is_empty"]
                        and not r[f"G_{m2}"]["is_empty"]
                    ):
                        count += 1

                matrix[i, j] = count

    # Plot
    fig, ax = plt.subplots()
    plt.imshow(matrix)
    plt.xticks(range(n), model_names)
    plt.yticks(range(n), model_names)
    plt.colorbar(label="Proporção de sentenças")
    for i in range(len(model_names)):
        for j in range(len(model_names)):
            plt.text(
                j, i,
                int(matrix[i, j]),
                ha="center",
                va="center"
            )
    plt.title("Heatmap de subgrafo (A ⊆ B, não isomórfico)")
    plt.xlabel("Supergrafo (B)")
    plt.ylabel("Subgrafo (A)")
    
    buffer = io.BytesIO()

    fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    png_bytes = buffer.getvalue()
    base64_encoded_bytes = base64.b64encode(png_bytes)
    base64_string = base64_encoded_bytes.decode('utf-8')
    data_uri = f"data:image/png;base64,{base64_string}"
    return data_uri