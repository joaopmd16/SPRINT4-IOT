#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
coletor.py — Leitor serial para capturar dados do ESP32/MPU6050.
Lê dados via Serial a 100 Hz e os salva em um arquivo CSV rotulado com a classe correspondente.
Inclui modo simulação para gerar os dados sem necessidade de hardware físico.

Requisitos:
    pip install pyserial

Uso:
    python coletor.py                         # Modo interativo (pergunta a porta e classe)
    python coletor.py --port COM3 --class normal
    python coletor.py --simulate --class anomala
    python coletor.py --generate-mock         # Cria instantaneamente um CSV completo com as duas classes (12000 amostras)
"""

import os
import sys
import csv
import time
import argparse
import random
import math
from datetime import datetime

# Configurações globais
BAUD_RATE = 115200
DEFAULT_CSV = "dados_coleta_sprint.csv"
SAMPLE_RATE_HZ = 100
COLECT_DURATION_S = 60
EXPECTED_SAMPLES = SAMPLE_RATE_HZ * COLECT_DURATION_S # 6000 amostras

def detectar_portas_seriais():
    """Detecta portas seriais disponíveis no sistema."""
    import serial.tools.list_ports
    ports = serial.tools.list_ports.comports()
    return [p.device for p in ports]

def obter_amostra_simulada(i, classe):
    """Gera uma amostra simulada realista do MPU6050 (100 Hz)."""
    t_val = i / float(SAMPLE_RATE_HZ)
    if classe == "normal":
        # Sensor em repouso sobre a mesa:
        # Aceleração da gravidade de ~1.0g no eixo Z, com ruído estocástico muito pequeno
        ax = random.normalvariate(0.0, 0.015)
        ay = random.normalvariate(0.0, 0.015)
        az = random.normalvariate(1.0, 0.015)  # 1g de gravidade
    else:
        # Sensor sendo chacoalhado / motor vibrando:
        # Ondas senoidais simulando vibração mecânica + ruído de alta magnitude
        ax = 0.35 * math.sin(2 * math.pi * 28 * t_val) + random.normalvariate(0.0, 0.15)
        ay = 0.45 * math.sin(2 * math.pi * 35 * t_val) + random.normalvariate(0.0, 0.18)
        az = 1.0 + 0.55 * math.sin(2 * math.pi * 22 * t_val) + random.normalvariate(0.0, 0.22)
    return round(ax, 4), round(ay, 4), round(az, 4)

def salvar_amostras_csv(dados, caminho_csv):
    """Salva uma lista de amostras no arquivo CSV."""
    diretorio = os.path.dirname(caminho_csv)
    if diretorio and not os.path.exists(diretorio):
        os.makedirs(diretorio, exist_ok=True)
    
    existe = os.path.exists(caminho_csv)
    
    with open(caminho_csv, mode="a" if existe else "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not existe:
            writer.writerow(["timestamp", "aceleracao_x", "aceleracao_y", "aceleracao_z", "classe"])
        
        for d in dados:
            writer.writerow(d)

def coletar_serial(porta, classe, caminho_csv):
    """Coleta dados da porta serial real do ESP32."""
    import serial
    print(f"\n[Coletor] Conectando na porta {porta} com {BAUD_RATE} baud...")
    
    try:
        # Abre a conexão serial (sem resetar o ESP32 ao abrir se possível)
        ser = serial.Serial(porta, BAUD_RATE, timeout=2)
        # Limpa buffers
        ser.reset_input_buffer()
        time.sleep(1.0)
        print(f"[Coletor] Conectado! Coletando classe '{classe}' por {COLECT_DURATION_S} segundos...")
        print("[Coletor] Certifique-se de que o ESP32 está transmitindo os dados.")
        
        amostras = []
        contador = 0
        t_inicio = time.time()
        
        while contador < EXPECTED_SAMPLES:
            linha = ser.readline().decode("utf-8", errors="ignore").strip()
            if not linha:
                continue
            
            # Tenta converter a linha recebida em coordenadas X, Y, Z
            try:
                partes = linha.split(",")
                if len(partes) != 3:
                    continue # Ignora lixo de inicialização
                
                ax, ay, az = float(partes[0]), float(partes[1]), float(partes[2])
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
                amostras.append([timestamp, ax, ay, az, classe])
                
                contador += 1
                if contador % 500 == 0 or contador == EXPECTED_SAMPLES:
                    progresso = (contador / EXPECTED_SAMPLES) * 100
                    print(f" -> Progresso: {contador}/{EXPECTED_SAMPLES} amostras ({progresso:.1f}%) coletadas...")
            except ValueError:
                # Linha corrompida ou cabeçalhos do ESP32
                if "[ESP32]" in linha:
                    print(f"[ESP32 debug] {linha}")
                continue
                
        ser.close()
        t_total = time.time() - t_inicio
        print(f"[Coletor] Coleta finalizada! {len(amostras)} amostras em {t_total:.2f}s (Frequência efetiva: {len(amostras)/t_total:.1f} Hz)")
        
        salvar_amostras_csv(amostras, caminho_csv)
        print(f"[Coletor] Amostras adicionadas com sucesso em '{caminho_csv}'.")
        
    except serial.SerialException as e:
        print(f"[Erro] Falha ao abrir ou ler a porta serial: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n[Coletor] Coleta interrompida pelo usuário.")
        if amostras:
            salvar_amostras_csv(amostras, caminho_csv)
            print(f"[Coletor] {len(amostras)} amostras parciais salvas.")

def coletar_simulado(classe, caminho_csv):
    """Simula a coleta de dados de 1 minuto em tempo real (para testes)."""
    print(f"\n[Simulador] Iniciando coleta SIMULADA da classe '{classe}'...")
    print(f"[Simulador] Serão geradas {EXPECTED_SAMPLES} amostras em tempo real a 100 Hz (~10ms por amostra)...")
    
    amostras = []
    t_inicio = time.time()
    
    for i in range(EXPECTED_SAMPLES):
        t_esperado = t_inicio + (i * 0.01)  # Intervalo de 10ms
        t_dormir = t_esperado - time.time()
        if t_dormir > 0:
            time.sleep(t_dormir)
            
        ax, ay, az = obter_amostra_simulada(i, classe)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        amostras.append([timestamp, ax, ay, az, classe])
        
        if (i + 1) % 1000 == 0:
            print(f" -> Geradas {i + 1}/{EXPECTED_SAMPLES} amostras...")
            
    t_total = time.time() - t_inicio
    print(f"[Simulador] Coleta simulada concluída! {len(amostras)} amostras geradas em {t_total:.2f}s.")
    
    salvar_amostras_csv(amostras, caminho_csv)
    print(f"[Simulador] Amostras simuladas salvas em '{caminho_csv}'.")

def gerar_mock_completo(caminho_csv):
    """Gera um arquivo CSV completo com 12.000 amostras simuladas instantaneamente (sem esperas)."""
    print(f"\n[Gerador Mock] Gerando base de dados completa em '{caminho_csv}'...")
    
    if os.path.exists(caminho_csv):
        print(f"[Gerador Mock] Removendo arquivo antigo '{caminho_csv}'...")
        os.remove(caminho_csv)
        
    amostras = []
    
    # 1. Gerar classe normal (6000 amostras)
    t_start = time.time()
    for i in range(EXPECTED_SAMPLES):
        ax, ay, az = obter_amostra_simulada(i, "normal")
        # Simula timestamps passados espaçados por 10ms
        delta_t = (EXPECTED_SAMPLES * 2 - i) * 0.01
        timestamp = datetime.fromtimestamp(t_start - delta_t).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        amostras.append([timestamp, ax, ay, az, "normal"])
        
    # 2. Gerar classe anomala (6000 amostras)
    for i in range(EXPECTED_SAMPLES):
        ax, ay, az = obter_amostra_simulada(i, "anomala")
        delta_t = (EXPECTED_SAMPLES - i) * 0.01
        timestamp = datetime.fromtimestamp(t_start - delta_t).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        amostras.append([timestamp, ax, ay, az, "anomala"])
        
    salvar_amostras_csv(amostras, caminho_csv)
    print(f"[Gerador Mock] Sucesso! Base de dados gerada com {len(amostras)} amostras rotuladas:")
    print(f"  - 6000 amostras da classe 'normal'")
    print(f"  - 6000 amostras da classe 'anomala'")
    print(f"  - Total: 12000 amostras.")

def main():
    parser = argparse.ArgumentParser(description="Coletor de Dados Serial MPU6050/ESP32")
    parser.add_argument("--port", help="Porta serial a ser utilizada (ex: COM3, /dev/ttyUSB0)")
    parser.add_argument("--class", dest="classe", choices=["normal", "anomala"], help="Classe da condição a coletar")
    parser.add_argument("--csv", default=DEFAULT_CSV, help="Nome do arquivo CSV de saída")
    parser.add_argument("--simulate", action="store_true", help="Usa gerador simulado em vez da porta serial")
    parser.add_argument("--generate-mock", action="store_true", help="Gera instantaneamente uma base completa de 12.000 amostras")
    args = parser.parse_args()

    # Caso seja requisitado o mock instantâneo
    if args.generate_mock:
        gerar_mock_completo(args.csv)
        sys.exit(0)

    # Fluxo interativo ou via argumentos
    classe = args.classe
    simulate = args.simulate
    porta = args.port

    if not args.simulate and not args.generate_mock and not args.port:
        # Se não foram fornecidos parâmetros, tenta modo interativo
        print("=== Coletor de Dados MPU6050 / ESP32 - Modo Interativo ===")
        print("Escolha a fonte dos dados:")
        print("1. Sensor Físico (Porta Serial)")
        print("2. Simulação em Tempo Real (Sem Hardware)")
        opcao_fonte = input("Selecione (1 ou 2): ").strip()
        
        if opcao_fonte == "2":
            simulate = True
        else:
            portas = detectar_portas_seriais()
            if not portas:
                print("\n[Aviso] Nenhuma porta serial física foi detectada!")
                print("Deseja rodar em modo de Simulação em Tempo Real? (s/n)")
                if input().lower().startswith("s"):
                    simulate = True
                else:
                    print("[Erro] Finalizando pois nenhuma porta serial está disponível.")
                    sys.exit(1)
            else:
                print("\nPortas seriais detectadas:")
                for i, p in enumerate(portas):
                    print(f"{i + 1}. {p}")
                try:
                    idx = int(input(f"Selecione a porta (1 a {len(portas)}): ").strip()) - 1
                    porta = portas[idx]
                except (ValueError, IndexError):
                    print("[Erro] Seleção inválida.")
                    sys.exit(1)

    if not classe:
        print("\nQual condição do ativo você deseja coletar agora?")
        print("1. Condição NORMAL (Motor parado / MPU em repouso)")
        print("2. Condição ANÔMALA (Motor vibrando / MPU chacoalhando)")
        opcao_classe = input("Selecione (1 ou 2): ").strip()
        classe = "normal" if opcao_classe == "1" else "anomala"

    # Executa a coleta apropriada
    if simulate:
        coletar_simulado(classe, args.csv)
    else:
        coletar_serial(porta, classe, args.csv)

if __name__ == "__main__":
    main()
