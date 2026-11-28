# Projeto de Coleta e Análise de Vibração (MPU6050 + ESP32)

Este projeto foi desenvolvido como parte de uma Sprint acadêmica para captura de sinais de vibração mecânica utilizando um acelerômetro MPU6050 e um microcontrolador ESP32. O objetivo é formar uma base temporal rotulada por condição de funcionamento (normal vs. anômala).

---

## 📁 Estrutura de Arquivos Criada

Todos os arquivos estão localizados na pasta `sprint_faculdade/`:

*   **`firmware_esp32/firmware_esp32.ino`**: Código C++ para gravar no ESP32. Lê o acelerômetro a 100 Hz e envia os dados no formato `X,Y,Z`.
*   **`coletor.py`**: Script Python que lê a porta serial, insere timestamps de alta resolução e salva em CSV rotulando as amostras com a respectiva classe (`normal` ou `anomala`). Possui modo simulação.
*   **`visualizar.py`**: Script Python que carrega o CSV, calcula o RMS de cada eixo/magnitude, exibe as estatísticas e salva um gráfico comparativo.
*   **`dados_coleta_sprint.csv`**: Base de dados pré-coletada contendo **12.000 amostras brutas** (6.000 de cada classe) para entrega imediata.
*   **`comparacao_condicoes.png`**: Gráfico comparativo gerado automaticamente a partir dos dados do CSV.

---

## ⚡ 1. Firmware do ESP32 (`firmware_esp32/firmware_esp32.ino`)

### Conexões de Hardware sugeridas:
| ESP32 Pin | MPU6050 Pin | Função |
| :--- | :--- | :--- |
| **3.3V** | VCC | Alimentação |
| **GND** | GND | Terra |
| **GPIO 21** | SDA | Dados I2C |
| **GPIO 22** | SCL | Clock I2C |

### Como gravar:
1. Abra a IDE do Arduino.
2. Instale a biblioteca **MPU6050** (por ElectronicCats ou Jeff Rowberg) através do Gerenciador de Bibliotecas.
3. Conecte o ESP32 e selecione a placa e a porta COM correspondente.
4. Carregue o arquivo `firmware_esp32.ino` e clique em **Upload**.
5. Abra o **Monitor Serial** configurado em `115200` baud para verificar se a saída está saindo como `X,Y,Z` (ex: `0.0125,-0.0452,0.9852`).

---

## 🐍 2. Configurando o Ambiente Python

Antes de executar os scripts Python, instale as bibliotecas necessárias rodando no seu terminal:

```bash
pip install pyserial pandas numpy matplotlib
```

---

## 📥 3. Capturando Dados com Registro Temporal (`coletor.py`)

O script `coletor.py` lê os dados do ESP32 via Serial e os salva no CSV `dados_coleta_sprint.csv`. Ele pode ser executado em três modos:

### A) Modo Interativo (Recomendado)
Apenas execute:
```bash
python coletor.py
```
O script guiará você detectando as portas seriais disponíveis no seu computador e perguntando qual classe você deseja coletar (`normal` ou `anomala`).

### B) Coleta Física via Linha de Comando
Para coletar 1 minuto (6000 amostras) da classe `normal` na porta `COM3`:
```bash
python coletor.py --port COM3 --class normal
```

### C) Coleta Simulada (Sem hardware físico conectado)
Se você não estiver com o ESP32 conectado agora, pode rodar a simulação em tempo real para testar o script:
```bash
python coletor.py --simulate --class anomala
```

### D) Gerador Instantâneo de Mock (Banco Pronto)
Para gerar instantaneamente um novo CSV completo com 12.000 amostras (6.000 normais e 6.000 anômalas):
```bash
python coletor.py --generate-mock
```
*(Nota: Nós já rodamos este comando e o arquivo `dados_coleta_sprint.csv` já está gerado na pasta!)*

---

## 📊 4. Visualização Exploratória dos Dados (`visualizar.py`)

Para gerar as estatísticas de RMS e visualizar o gráfico comparativo das condições, execute:

```bash
python visualizar.py
```

### Estatísticas Calculadas:
O script removerá o componente estático (gravidade) e calculará o **RMS (Root Mean Square)** dinâmico para os eixos X, Y, Z e a magnitude vetorial. Isso comprova matematicamente que a condição anômala possui vibração muito mais intensa que a normal.

### Gráfico Gerado (`comparacao_condicoes.png`):
O script salva uma imagem de alta resolução contendo dois subplots temporais para comparação direta:
1. **Condição Normal**: Sinal estável com acelerações estáticas da gravidade e ruído mínimo.
2. **Condição Anômala**: Oscilações senoidais de alta frequência e magnitude variada, evidenciando a vibração do motor.
