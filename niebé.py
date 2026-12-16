import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FormatStrFormatter

# Police : on prend la première réellement installée
polices_dispo = {f.name for f in font_manager.fontManager.ttflist}
for police in ["Calibri", "Carlito", "Arial", "Helvetica", "DejaVu Sans"]:
    if police in polices_dispo:
        plt.rcParams["font.family"] = police
        print("Police utilisée :", police)
        break

# 1. Chargement du fichier Excel
fichier_excel = "PROJET COURTOIS pour code.xlsx"
nom_feuille = "Feuille 1"

df = pd.read_excel(fichier_excel, sheet_name=nom_feuille, header=None)

# 2. Blocs dans la feuille :
# (Nom_DAP, ligne_k, ligne_temp, ligne_debut_donnees, ligne_fin_donnees)
blocs = [
    ("DAP 60", 3, 4, 6, 22),
    ("DAP 67", 25, 26, 28, 43),
    ("DAP 73", 48, 49, 51, 66),
]

# Colonnes pour 60°C, 70°C, 80°C, 90°C :
# (Etiquette_Temperature, colonne_x, colonne_y)
colonnes_temps = [
    ("60°C", 0, 1),
    ("70°C", 3, 4),
    ("80°C", 6, 7),
    ("90°C", 9, 10),
]

# Dossier de sortie pour les 12 images
dossier_sortie = "courbes_12_style_article"
os.makedirs(dossier_sortie, exist_ok=True)

# 3. Génération des 12 courbes séparées
for dap_nom, ligne_k, ligne_t, r_debut, r_fin in blocs:
    for t_label, col_x, col_y in colonnes_temps:
        k_val = float(str(df.iloc[ligne_k, col_y]).replace(",", "."))

        sous_df = df.iloc[r_debut : r_fin + 1, [col_x, col_y]].dropna()
        x_num = pd.to_numeric(
            sous_df.iloc[:, 0].astype(str).str.replace(",", "."), errors="coerce"
        )
        y_num = pd.to_numeric(
            sous_df.iloc[:, 1].astype(str).str.replace(",", "."), errors="coerce"
        )
        valides = (~x_num.isna()) & (~y_num.isna())

        x_exp = x_num[valides].to_numpy(dtype=float)
        y_exp = y_num[valides].to_numpy(dtype=float)

        # Modèle de Newton aux instants expérimentaux
        mr_newton = np.exp(-k_val * x_exp)

        fig, ax = plt.subplots(figsize=(4.8, 3.0))
        # top=0.88 : espace gardé en haut (comme s'il y avait un titre)
        # right=0.92 : marge blanche à droite pour ne pas couper "8.00"
        fig.subplots_adjust(left=0.17, right=0.92, bottom=0.20, top=0.88)

        # EXP. Data : ligne + carrés orange
        ax.plot(
            x_exp, y_exp,
            linestyle="-", linewidth=2.25, color="#ed7d31",
            marker="s", markersize=7,
            markerfacecolor="#ed7d31", markeredgecolor="#ed7d31",
            clip_on=False, label="EXP. Data", zorder=3,
        )

        # NEWTON : losanges bleus par-dessus
        ax.plot(
            x_exp, mr_newton,
            linestyle="None", color="#5b9bd5",
            marker="D", markersize=6.5,
            markerfacecolor="#5b9bd5", markeredgecolor="#5b9bd5",
            clip_on=False, label="NEWTON", zorder=4,
        )

        ax.set_xlabel("Drying Time, Hours", fontsize=12, fontweight="bold")
        ax.set_ylabel("Moisture Ratio, MR", fontsize=12, fontweight="bold")

        x_max = 2 * np.ceil(x_exp.max() / 2)
        ax.set_xlim(0, x_max)
        ax.set_xticks(np.arange(0, x_max + 0.01, 2))
        ax.set_ylim(0, 1.00)
        ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.xaxis.set_major_formatter(FormatStrFormatter("%.2f"))
        ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))

        for s in ax.spines.values():
            s.set_linewidth(0.8)
            s.set_color("black")
        ax.tick_params(length=0, labelsize=12, pad=4)

        # Légende : NEWTON en premier, symboles à taille réelle
        handles, labels = ax.get_legend_handles_labels()
        ax.legend(
            handles[::-1], labels[::-1],
            loc="upper right", frameon=False, fontsize=12,
            markerscale=1, handlelength=2.2, labelspacing=1.0,
        )

        temp_clean = t_label.replace("°C", "C").lower()
        dap_clean = dap_nom.replace(" ", "_").lower()
        nom_fichier = f"{dossier_sortie}/{dap_clean}_{temp_clean}.png"
        plt.savefig(nom_fichier, dpi=300)
        plt.show()
        plt.close(fig)
