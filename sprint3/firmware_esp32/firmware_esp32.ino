/**
 * firmware_esp32.ino
 * 
 * Este firmware configura o ESP32 e o sensor MPU6050 para coletar dados de 
 * aceleração nos eixos X, Y e Z com uma frequência precisa de 100 Hz (uma amostra a cada 10ms).
 * Os dados são enviados via Serial no formato simplificado CSV: "X,Y,Z"
 * 
 * Conexões sugeridas ESP32 ↔ MPU6050:
 *   3.3V -> VCC
 *   GND  -> GND
 *   GPIO 21 (SDA) -> SDA
 *   GPIO 22 (SCL) -> SCL
 */

#include <Wire.h>
#include <MPU6050.h>

// Criação do objeto para o sensor MPU6050
MPU6050 mpu;

// Frequência de amostragem: 100 Hz -> Período de 10.000 microssegundos (10 ms)
const unsigned long SAMPLE_INTERVAL_US = 10000;
unsigned long nextSampleTime = 0;

void setup() {
  // Inicializa a comunicação serial na velocidade de 115200 bps
  Serial.begin(115200);
  while (!Serial) {
    delay(10); // Aguarda a inicialização da porta serial
  }

  // Inicializa o barramento I2C (Padrão ESP32: SDA=21, SCL=22)
  Wire.begin(21, 22);
  
  // Aumenta a velocidade do I2C para 400kHz (Fast Mode) para reduzir tempo de leitura
  Wire.setClock(400000);

  Serial.println("[ESP32] Inicializando sensor MPU6050...");
  mpu.initialize();

  // Verifica a conexão com o MPU6050
  if (mpu.testConnection()) {
    Serial.println("[ESP32] MPU6050 conectado com sucesso!");
  } else {
    Serial.println("[ESP32] ERRO: Falha na conexão com o MPU6050. Verifique as conexões.");
    while (1) {
      delay(1000);
    }
  }

  // Define a escala do acelerômetro para ±2g (sensibilidade padrão: 16384 LSB/g)
  // Isso nos dá a melhor resolução para pequenas vibrações
  mpu.setFullScaleAccelRange(MPU6050_ACCEL_FS_2);

  // Inicializa o tempo para a próxima coleta
  nextSampleTime = micros();
}

void loop() {
  // Controle de tempo preciso para garantir a frequência de 100 Hz (10 ms)
  // Evita o acúmulo de atrasos causados pela leitura do I2C e pelo Serial.print
  unsigned long now = micros();
  if (now >= nextSampleTime) {
    // Define o tempo do próximo intervalo somando o período
    nextSampleTime += SAMPLE_INTERVAL_US;

    // Se o atraso for muito grande (ex: travamento), sincroniza com o tempo atual
    if (micros() - nextSampleTime > SAMPLE_INTERVAL_US) {
      nextSampleTime = micros() + SAMPLE_INTERVAL_US;
    }

    // Variáveis para receber os valores brutos do acelerômetro
    int16_t ax_raw, ay_raw, az_raw;

    // Lê apenas os valores do acelerômetro (economiza tempo de transmissão no I2C)
    mpu.getAcceleration(&ax_raw, &ay_raw, &az_raw);

    // Converte os valores brutos em g (escala de ±2g -> divide por 16384.0)
    float ax = ax_raw / 16384.0;
    float ay = ay_raw / 16384.0;
    float az = az_raw / 16384.0;

    // Exibe os valores no Monitor Serial em formato estruturado (X, Y, Z)
    // Esse formato é facilmente lido pelo script Python
    Serial.print(ax, 4);
    Serial.print(",");
    Serial.print(ay, 4);
    Serial.print(",");
    Serial.println(az, 4);
  }
}
