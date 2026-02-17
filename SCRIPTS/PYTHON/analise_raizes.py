# ------------------------------------------------------------------------------------------------
#| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
#| Professor Orientador: Prof. Dr. Willian Nunes                                                |
#| Data:       23/11/2025                  Última modificação: 03/12/2025                       |
#| Versão:     1.0                                                                              |
#| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
# ------------------------------------------------------------------------------------------------
# Script para cálculo e análise dos polos de uma função de transferência no plano-s, incluindo
# verificação de estabilidade e plotagem do mapa dos polos.
# ------------------------------------------------------------------------------------------------


# ------------------------------------------------------------------------------------------------
# 1) Definição dos Coeficientes do Denominador (polos)
# ------------------------------------------------------------------------------------------------
import numpy as np
import matplotlib.pyplot as plt
import math

den = [1.0, 0.4112, 0.5021, 0.189, 0.0195]  # Coeficientes do denominador


# ------------------------------------------------------------------------------------------------
# 2) Cálculo dos Polos da Função de Transferência
# ------------------------------------------------------------------------------------------------
poles = np.roots(den)

print("\n====================================================")
print("      ANÁLISE DOS POLOS DA FUNÇÃO DE TRANSFERÊNCIA  ")
print("====================================================\n")

for i, p in enumerate(poles, start=1):
    real = p.real
    imag = p.imag
    wn = np.sqrt(real**2 + imag**2)
    zeta = -real / wn if wn != 0 else 0

    # Classificação do polo
    if real < 0:
        status = "ESTÁVEL"
    elif real > 0:
        status = "INSTÁVEL"
    else:
        status = "NEUTRO (Eixo Imaginário)"

    print(f"Polo {i}: {p: .8f}")
    print(f"  Parte real       = {real:.8f}")
    print(f"  Parte imaginária = {imag:.8f}")
    print(f"  Frequência wn    = {wn:.6f} rad/s")
    print(f"  Amortecimento ζ  = {zeta:.6f}")
    print(f"  Classificação    = {status}\n")

# Verificação de estabilidade global
all_stable = all(p.real < 0 for p in poles)

print("=============== RESUMO FINAL ===============")
if all_stable:
    print("Todos os polos têm parte real negativa → SISTEMA ESTÁVEL.\n")
else:
    print("Alguns polos têm parte real positiva ou nula → SISTEMA NÃO ESTÁVEL.\n")


# ------------------------------------------------------------------------------------------------
# 3) Gráfico dos Polos — Escala Simétrica
# ------------------------------------------------------------------------------------------------
real_vals = poles.real
imag_vals = poles.imag

# Determina a maior amplitude para escalar o gráfico simetricamente
max_range = max(max(abs(real_vals)), max(abs(imag_vals))) + 0.1

plt.figure(figsize=(7, 7))

plt.axhline(0, color='black', linewidth=1)
plt.axvline(0, color='black', linewidth=1)

plt.scatter(real_vals, imag_vals, marker='x', s=140)

# Limites simétricos
plt.xlim(-max_range, max_range)
plt.ylim(-max_range, max_range)

# Escala 1:1
plt.gca().set_aspect('equal', adjustable='box')

plt.title('Mapa dos Polos', fontsize=14)
plt.xlabel('Parte Real de s', fontsize=12)
plt.ylabel('Parte Imaginária de s', fontsize=12)
plt.grid(True, linestyle='--', linewidth=0.6)

plt.show()
