import numpy as np
import pandas as pd
from scipy import signal
from scipy.integrate import cumulative_trapezoid
import matplotlib.pyplot as plt

# --- 1. Definir o Sistema de Controle (FT) ---
# G1(s) = 73.24 / (0.118s^3 + 2.469s^2 + s)
num1 = [73.24]
den1 = [0.118, 2.469, 1, 0]
G1 = signal.TransferFunction(num1, den1)

# --- 2. Definir Parâmetros de Simulação ---
T_sampling = 0.02     # Período de amostragem em segundos
num_samples = 1000    # Número de amostras (dados)
tempo_total = num_samples * T_sampling # 20 segundos

# Vetor de tempo (1000 pontos de 0.02s em 0.02s)
t = np.arange(0, tempo_total, T_sampling)

# Garantir que o vetor tenha exatamente 1000 pontos
if len(t) < num_samples:
    t = np.append(t, t[-1] + T_sampling)
elif len(t) > num_samples:
    t = t[:num_samples]

# --- 3. Gerar o Comando de Entrada (thrOut_cmd: 0 a 1000 PWM) ---

# Define os limites de variação para o PWM
min_pwm = 150
max_pwm = 235

# 3.1. Gerar um perfil PWM mais suave (tipo "onda")
# Usaremos uma combinação de ondas senoidais ou um spline interpolado
# Vamos criar alguns pontos de controle para o PWM e interpolá-los
num_control_points = 10 # Número de pontos para interpolar
t_control_points = np.linspace(0, tempo_total, num_control_points)
# Valores de PWM para os pontos de controle, dentro da faixa min_pwm a max_pwm
pwm_control_values = np.random.uniform(min_pwm, max_pwm, num_control_points)

# Interpolar esses pontos para obter uma curva suave
from scipy.interpolate import interp1d
f_interp = interp1d(t_control_points, pwm_control_values, kind='cubic') # 'cubic' para uma curva mais suave
thrOut_cmd_base = f_interp(t)

# 3.2. Adicionar um pequeno ruído (menos "aleatório" que antes) à curva base do PWM
# Este ruído será de menor amplitude e mais suave para não criar picos.
# Usaremos um ruído filtrado ou um ruído aleatório de menor desvio padrão.
# Vamos usar um ruído menor e depois suavizar ligeiramente, ou simplesmente um desvio padrão menor
std_dev_pwm_noise = 5 # Desvio padrão do ruído no PWM (e.g., +/- 5 PWM)
pwm_noise = std_dev_pwm_noise * np.random.randn(num_samples)

# Aplicar o ruído ao comando PWM base
thrOut_cmd = thrOut_cmd_base + pwm_noise

# Limitar o PWM para garantir que esteja dentro da faixa desejada (150-235)
thrOut_cmd = np.clip(thrOut_cmd, min_pwm, max_pwm)

# --- 4. Simular a Resposta de Velocidade ---
# Assumimos que G1(s) é PWM -> Velocidade Vertical
t_out, velocidade_ideal, x_out = signal.lsim(G1, thrOut_cmd, t)

# --- 5. Calcular a Altitude (Integração Acumulada) ---
# Usa a função de SciPy para a integral acumulada
z_m_ideal = cumulative_trapezoid(velocidade_ideal, t, initial=0) 

# Ajuste de tamanho, caso necessário
if len(z_m_ideal) > len(t):
    z_m_ideal = z_m_ideal[:-1]
elif len(z_m_ideal) < len(t):
    z_m_ideal = np.append(z_m_ideal, z_m_ideal[-1])


# --- 6. Aplicar Ruído de Sensor (MAIS RUÍDO AQUI!) ---
# AUMENTANDO O DESVIO PADRÃO DO RUÍDO DO SENSOR
std_dev_noise_sensor = 2.0  # Novo desvio padrão do ruído em metros (aumentado de 0.5 para 2.0)
noise_sensor = std_dev_noise_sensor * np.random.randn(len(z_m_ideal))

# Aplicar o ruído à altitude simulada
z_m_coletado = z_m_ideal + noise_sensor

# Garantir que a altitude não seja negativa
z_m_coletado[z_m_coletado < 0] = 0

# --- 7. Gerar e Salvar o CSV ---
dados_voo = pd.DataFrame({
    'thrOut_cmd': thrOut_cmd,
    'z_m': z_m_coletado
})

filename = 'dados_voo_drone_pwm_suave_mais_ruido.csv'
dados_voo.to_csv(filename, index=False)

print(f"✅ Arquivo CSV '{filename}' gerado com sucesso!")
print(f"Total de amostras: {len(dados_voo)}")
print("Primeiras 5 linhas dos dados:")
print(dados_voo.head())

# --- 8. Visualização ---
plt.figure(figsize=(12, 8))

plt.subplot(2, 1, 1)
plt.plot(t, thrOut_cmd, 'g-', linewidth=1.5) # Agora é uma linha contínua
plt.title('Comando de Acelerador (thrOut\_cmd) - Variação Suave e Contínua')
plt.xlabel('Tempo (s)')
plt.ylabel('PWM (150-235)')
plt.grid(True)
plt.ylim(min_pwm - 10, max_pwm + 10) # Para mostrar a faixa completa

plt.subplot(2, 1, 2)
plt.plot(t, z_m_ideal, 'b--', label='Altitude Ideal', linewidth=1.5) # Linha pontilhada para ideal
plt.plot(t, z_m_coletado, 'r.', label='Altitude Coletada (com Muito Ruído)', markersize=3, alpha=0.7) # Pontos menores, mais transparência
plt.title('Altitude (z\_m) - Simulação com Mais Ruído')
plt.xlabel('Tempo (s)')
plt.ylabel('z\_m (m)')
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.show()