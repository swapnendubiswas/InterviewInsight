import matplotlib
matplotlib.use("Agg")   # Disable Tkinter backend (IMPORTANT)

import matplotlib.pyplot as plt
from io import BytesIO
import base64

def generate_score_graph(scores):
    if not scores:
        scores = [0]

    plt.figure(figsize=(6, 4))  # Better looking graph
    plt.plot(scores, marker='o', linewidth=2)
    plt.title("Performance Trend")
    plt.xlabel("Interview Number")
    plt.ylabel("Score")
    plt.grid(True)

    buf = BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)

    graph = base64.b64encode(buf.getvalue()).decode("utf-8")
    plt.close()
    return graph
