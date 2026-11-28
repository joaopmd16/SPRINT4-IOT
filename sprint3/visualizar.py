#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
visualizar.py — Script para análise exploratória e visualização dos dados brutos.
Carrega a base de dados em CSV, calcula métricas estatísticas e plota gráficos comparando
a condição normal com a condição anômala.

Requisitos:
    pip install pandas matplotlib numpy

Uso:
    python visualizar.py
    python visualizar.py --csv meu_arquivo.csv
"""

import os
import sys
import argparse
import math

# Tratamento de importações com aviso amigável
try:
    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
except ImportError:
    print("[Erro] As bibliotecas necessárias não estão instaladas.")
    print("Execute: pip install pandas matplotlib numpy")
    sys.exit(1)

DEFAULT_CSV = "dados_coleta_sprint.csv"
OUTPUT_IMAGE = "comparacao_condicoes.png"

def calcular_rms(series):
    """Calcula o valor RMS (Root Mean Square) de uma série temporal removendo o componente DC."""
    # Remove componente DC (média) para calcular apenas a componente dinâmica de vibração
    arr = series.values - series.mean()
    return math.sqrt(np.mean(arr ** 2))

def main():
    parser = argparse.ArgumentParser(description="Visualizador de Dados de Vibração MPU6050")
    parser.add_argument("--csv", default=DEFAULT_CSV, help="Caminho do arquivo CSV contendo os dados")
    parser.add_argument("--output", default=OUTPUT_IMAGE, help="Nome do arquivo de imagem de saída do gráfico")
    args = parser.parse_args()

    caminho_csv = args.csv
    
    if not os.path.exists(caminho_csv):
        print(f"[Erro] Arquivo '{caminho_csv}' não encontrado!")
        print("Certifique-se de executar o coletor primeiro ou usar o gerador de mock:")
        print("  python coletor.py --generate-mock")
        sys.exit(1)

    print(f"[Visualizador] Lendo dados de '{caminho_csv}'...")
    
    # Carrega dados
    df = pd.read_csv(caminho_csv)
    
    # Valida formato do CSV
    colunas_obrigatorias = {"timestamp", "aceleracao_x", "aceleracao_y", "aceleracao_z", "classe"}
    if not colunas_obrigatorias.issubset(df.columns):
        print(f"[Erro] O arquivo CSV deve conter as colunas: {list(colunas_obrigatorias)}")
        print(f"Colunas atuais: {list(df.columns)}")
        sys.exit(1)

    # Exibe informações gerais
    print("\nResumo do Conjunto de Dados:")
    contagem_classes = df["classe"].value_counts()
    for classe, count in contagem_classes.items():
        print(f"  - Classe '{classe}': {count} amostras")
    print(f"  - Total de amostras: {len(df)}")

    # Separa os dados por classe
    df_normal = df[df["classe"] == "normal"].copy()
    df_anomala = df[df["classe"] == "anomala"].copy()

    if df_normal.empty:
        print("[Aviso] Sem amostras da classe 'normal' no arquivo CSV.")
    if df_anomala.empty:
        print("[Aviso] Sem amostras da classe 'anomala' no arquivo CSV.")

    # Calcula magnitude do vetor de aceleração (Mag = sqrt(x^2 + y^2 + z^2))
    df_normal["magnitude"] = np.sqrt(df_normal["aceleracao_x"]**2 + df_normal["aceleracao_y"]**2 + df_normal["aceleracao_z"]**2)
    df_anomala["magnitude"] = np.sqrt(df_anomala["aceleracao_x"]**2 + df_anomala["aceleracao_y"]**2 + df_anomala["aceleracao_z"]**2)

    # Exibe estatísticas comparativas rápidas
    print("\nEstatísticas Descritivas (Vibração Dinâmica - RMS):")
    for nome, df_sub in [("Normal (Repouso)", df_normal), ("Anômala (Vibrando)", df_anomala)]:
        if not df_sub.empty:
            rms_x = calcular_rms(df_sub["aceleracao_x"])
            rms_y = calcular_rms(df_sub["aceleracao_y"])
            rms_z = calcular_rms(df_sub["aceleracao_z"])
            rms_mag = calcular_rms(df_sub["magnitude"])
            print(f"  * Condição {nome}:")
            print(f"      RMS Eixo X: {rms_x:.4f} g")
            print(f"      RMS Eixo Y: {rms_y:.4f} g")
            print(f"      RMS Eixo Z: {rms_z:.4f} g")
            print(f"      RMS Magnitude Vetorial: {rms_mag:.4f} g")

    # Plota os gráficos comparativos
    # Para visualização no gráfico, selecionamos uma janela menor de tempo (ex: 300 amostras = 3 segundos) 
    # para que as formas de onda fiquem visíveis e claras, em vez de um borrão de 1 minuto.
    janela_plot = 300
    df_normal_slice = df_normal.head(janela_plot)
    df_anomala_slice = df_anomala.head(janela_plot)

    # Cria figura com 2 subplots empilhados
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharey=True)
    
    # Subplot 1: Condição Normal
    if not df_normal_slice.empty:
        amostras_x = np.arange(len(df_normal_slice))
        ax1.plot(amostras_x, df_normal_slice["aceleracao_x"], label="Eixo X (Lateral)", color="#1f77b4", alpha=0.85)
        ax1.plot(amostras_x, df_normal_slice["aceleracao_y"], label="Eixo Y (Longitudinal)", color="#2ca02c", alpha=0.85)
        ax1.plot(amostras_x, df_normal_slice["aceleracao_z"], label="Eixo Z (Vertical)", color="#ff7f0e", alpha=0.85)
        ax1.plot(amostras_x, df_normal_slice["magnitude"], label="Magnitude", color="#d62728", linestyle="--", linewidth=1.5)
        
        ax1.set_title("Condição NORMAL (Motor desligado / MPU6050 em repouso sobre a mesa)", fontsize=12, fontweight='bold', pad=10)
        ax1.set_ylabel("Aceleração (g)", fontsize=10)
        ax1.grid(True, linestyle=":", alpha=0.6)
        ax1.legend(loc="upper right", framealpha=0.9)
    else:
        ax1.text(0.5, 0.5, "Sem dados para a classe Normal", ha="center", va="center")

    # Subplot 2: Condição Anômala
    if not df_anomala_slice.empty:
        amostras_x = np.arange(len(df_anomala_slice))
        ax2.plot(amostras_x, df_anomala_slice["aceleracao_x"], label="Eixo X (Lateral)", color="#1f77b4", alpha=0.85)
        ax2.plot(amostras_x, df_anomala_slice["aceleracao_y"], label="Eixo Y (Longitudinal)", color="#2ca02c", alpha=0.85)
        ax2.plot(amostras_x, df_anomala_slice["aceleracao_z"], label="Eixo Z (Vertical)", color="#ff7f0e", alpha=0.85)
        ax2.plot(amostras_x, df_anomala_slice["magnitude"], label="Magnitude", color="#d62728", linestyle="--", linewidth=1.5)
        
        ax2.set_title("Condição ANÔMALA (Motor ligado / MPU6050 vibrando ou chacoalhando)", fontsize=12, fontweight='bold', pad=10)
        ax2.set_xlabel("Número da Amostra (Intervalo de 10ms - Total de 3 segundos)", fontsize=10)
        ax2.set_ylabel("Aceleração (g)", fontsize=10)
        ax2.grid(True, linestyle=":", alpha=0.6)
        ax2.legend(loc="upper right", framealpha=0.9)
    else:
        ax2.text(0.5, 0.5, "Sem dados para a classe Anômala", ha="center", va="center")

    # Título principal da figura
    plt.suptitle("Sprint Faculdade: Visualização de Dados Brutos de Vibração (MPU6050 & ESP32)", fontsize=14, fontweight='bold', y=0.98)
    
    # Ajusta layout para não cortar elementos
    plt.tight_layout()
    
    # Salva imagem
    plt.savefig(args.output, dpi=150)
    print(f"\n[Visualizador] Gráfico salvo com sucesso em '{args.output}'.")
    
    # Mostra o gráfico na tela se possível (ambiente interativo)
    try:
        plt.show()
    except Exception:
        # Silencia erros de falta de servidor X/GUI no terminal
        pass

if __name__ == "__main__":
    main()
