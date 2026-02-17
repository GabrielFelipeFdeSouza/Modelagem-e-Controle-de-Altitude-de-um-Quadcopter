import numpy as np
from scipy.io import savemat
import csv
import os

# Nome do arquivo de log
LOG_FILE_PATH = "6.log"


# ---------------------------------------------------------
# CARREGAR LOG (CTUN)
# ---------------------------------------------------------
def load_log_file(path):
    """
    Lê CTUN:
    CTUN: time, thrOut, alt, dcr
    """
    ctun = []

    with open(path, "r") as f:
        for line in f:
            parts = [p.strip() for p in line.split(",")]

            if len(parts) < 2:
                continue

            if parts[0] == "CTUN" and len(parts) >= 12:
                try:
                    ctun.append({
                        "time": float(parts[1]),
                        "thrOut": float(parts[4]),
                        "alt": float(parts[6]),
                        "dcr": float(parts[11])
                    })
                except:
                    pass

    return ctun


# ---------------------------------------------------------
# DETECTAR TRECHOS DE VOO
# ---------------------------------------------------------
def detect_flight_sections(ctun, threshold=150):
    sections = []
    flying = False
    start = 0

    for i, c in enumerate(ctun):

        if not flying and c["thrOut"] > threshold:
            flying = True
            start = i

        elif flying and c["thrOut"] <= threshold:
            flying = False
            if i - start > 3:
                sections.append((start, i))

    if flying:
        sections.append((start, len(ctun)-1))

    return sections


# ---------------------------------------------------------
# MÉDIA MÓVEL
# ---------------------------------------------------------
def moving_average(x, N=5):
    """Filtro média móvel simples"""
    return np.convolve(x, np.ones(N)/N, mode='same')


# ---------------------------------------------------------
# EXTRAÇÃO + TEMPO UNIFORME + FILTRO DA MÉDIA
# ---------------------------------------------------------
def extract_uniform_z_data(ctun, flights, dt_ms=20, filtre_N=5):

    t_out = []
    z_out = []
    vz_out = []
    thr_out = []

    for (a, b) in flights:

        # Trecho bruto
        t = np.array([c["time"] for c in ctun[a:b]])
        z = np.array([c["alt"] for c in ctun[a:b]])
        vz = np.array([c["dcr"] for c in ctun[a:b]])
        thr = np.array([c["thrOut"] for c in ctun[a:b]])

        print(f"↳ Trecho [{a}:{b}] importado. Aplicando filtro média móvel N={filtre_N}...")

        # -----------------------------------------------------
        # FILTRO DA MÉDIA
        z = moving_average(z, filtre_N)
        vz = moving_average(vz, filtre_N)
        thr = moving_average(thr, filtre_N)
        # -----------------------------------------------------

        # Normaliza tempo para zero
        t = t - t[0]

        if len(t) < 2:
            continue

        # Gera tempo uniforme
        t_uniform = np.arange(0, t[-1], dt_ms)

        # Interpola valores filtrados
        z_uniform = np.interp(t_uniform, t, z)
        vz_uniform = np.interp(t_uniform, t, vz)
        thr_uniform = np.interp(t_uniform, t, thr)

        # Salva
        t_out.extend(t_uniform)
        z_out.extend(z_uniform)
        vz_out.extend(vz_uniform)
        thr_out.extend(thr_uniform)

    return (
        np.array(t_out),
        np.array(z_out),
        np.array(vz_out),
        np.array(thr_out)
    )


# ---------------------------------------------------------
# SALVAR MATLAB
# ---------------------------------------------------------
def save_matlab(path, t, z, vz, thr):
    savemat(path, {
        "t_ms": np.round(t, 2),
        "z_m": np.round(z, 2),
        "vz_cm_s": np.round(vz, 2),
        "thrOut_cmd": np.round(thr, 2)
    })
    print("✔ MATLAB salvo em:", path)


# ---------------------------------------------------------
# SALVAR CSV
# ---------------------------------------------------------
def save_csv(path, t, z, vz, thr):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["t_ms", "z_m", "vz_cm_s", "thrOut_cmd"])

        for i in range(len(t)):
            writer.writerow([round(t[i], 2), round(z[i], 2), round(vz[i], 2), round(thr[i], 2)])

    print("✔ CSV salvo em:", path)


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------
if __name__ == "__main__":

    if not os.path.exists(LOG_FILE_PATH):
        print(f"❌ Erro: Arquivo '{LOG_FILE_PATH}' não encontrado.")
        exit()

    print("🔍 Carregando log:", LOG_FILE_PATH)
    ctun = load_log_file(LOG_FILE_PATH)
    print("✔ Linhas CTUN:", len(ctun))

    flights = detect_flight_sections(ctun)
    print("✈ Trechos de voo:", flights)

    if not flights:
        print("⚠ Nenhum voo detectado.")
        exit()

    t, z, vz, thr = extract_uniform_z_data(ctun, flights, dt_ms=20, filtre_N=7)

    save_matlab("saida_voo_z.mat", t, z, vz, thr)
    save_csv("saida_voo_z.csv", t, z, vz, thr)

    print("\n✨ Finalizado com sucesso!")
