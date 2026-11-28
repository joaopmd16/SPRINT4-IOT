# Sprint 4 – IoT: monitoramento de motor

FIAP · Inteligência Artificial · 2º semestre de 2026

| Nome | RM |
|---|---|
| Arthur Baptista dos Santos | 565346 |
| João Pedro de Moura Dutra Franco | 561738 |
| Nelson Félix Neto | 565603 |

## O que foi feito

- Documento final organizado nos 3 itens do enunciado: evolução (50 pts), resultados (25 pts) e limitações (25 pts).
- Tabela com a origem de cada dado:
  - Sprint 3: **simulação**;
  - capturas ESP32: **experimento representativo**;
  - Dataset Forzy e Forzy Cloud: **motor real**.
- Quadro comparativo Sprint 3 x Sprint 4 de coleta, registro, visualização e ML.
- Rodamos de novo o `visualizar.py` da Sprint 3 e retreinamos o autoencoder. Os números bateram com os entregues.
- Teste do autoencoder com 600 leituras normais reais e 600 anomalias injetadas: **acurácia de 98,5% e F1 de 0,985**.
- 5 figuras de evidência, geradas pelo script `evidencias/gerar_evidencias.py`.

## Arquivos

| Arquivo | O que é |
|---|---|
| `Sprint4_IoT_Documentacao_Final.pdf` | Entregável principal |
| `documentacao_final_iot.md` | Mesmo conteúdo em Markdown |
| `evidencias/` | Figuras, resultado do teste do modelo e script |

## Estrutura do repositório

| Pasta / arquivo | Conteúdo |
|---|---|
| `Sprint4_IoT_Documentacao_Final.pdf` | **Documentação final (entregável)** |
| `Resumo_Sprint4_iot.pdf` | Resumo do que foi feito |
| `sprint3/` | Entrega da Sprint 3 (firmware ESP32, `coletor.py`, `visualizar.py`, base CSV e gráfico) |
| `sistema_final/` | Versão final do IMS Forzy: firmware RMS, `serial_bridge.py`, `daily_bridge.py`, autoencoder (`treinar_modelo.py`, `modelo.js`) e dados (`data/`, `dados/`) |
| `evidencias/` | Figuras, prints das telas e o script `gerar_evidencias.py` |
