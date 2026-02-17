import csv
import numpy as np
from scipy.io import savemat
from typing import List, Tuple, Dict, Any

# --- CONFIGURAÇÃO ---
INPUT_CSV = "saida_voo_z.csv"
OUTPUT_CSV = "saida_voo_z_ajustado_40pontos.csv"
OUTPUT_MAT = "saida_voo_z_ajustado_40pontos.mat"

# Offset aplicado na altitude (Soma Global)
OFFSET = 1.21

# --- CONFIGURAÇÕES DE AJUSTE MANUAL ---
ADJUSTMENT_START_INDEX = 0     # Início da região de ajuste (-0.1m)
ADJUSTMENT_END_INDEX = 35      # Fim da região de ajuste (índices 0 a 39)
ALTITUDE_ADJUSTMENT = -0.20     # Ajuste de altitude (m) nos primeiros 40 pontos
MAX_RECORDS = 902              # Número exato de registros finais desejado


# --- FUNÇÕES DE FILTRAGEM E CORREÇÃO ---

def clean_time(t: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Corrige inconsistências de tempo garantindo a monotonicidade e reconstrói
    o vetor de tempo com um delta-t mediano.

    Args:
        t (np.ndarray): Vetor de tempo original (t_ms).

    Returns:
        Tuple[np.ndarray, np.ndarray]:
            - np.ndarray: Vetor de tempo corrigido e linearizado (em ms).
            - np.ndarray: Máscara booleana dos pontos válidos no vetor original.
    """
    if t.size < 3:
        print("Aviso: Poucos pontos para corrigir o tempo. Usando sequência simples.")
        return np.arange(t.size), np.ones(t.size, dtype=bool)

    dt_diff = np.diff(t)
    valid = np.insert(dt_diff >= 0, 0, True)

    if valid.sum() < t.size * 0.1:
        print("Aviso: Filtragem de tempo muito agressiva. Aplicando filtro mesmo assim.")

    t_filtered = t[valid]

    if t_filtered.size < 2:
        print("Aviso: Após filtro, tempo insuficiente. Retornando array vazio.")
        return np.array([]), np.ones(t.size, dtype=bool)

    dt_median = np.median(np.diff(t_filtered))
    t_fixed = np.arange(t_filtered.size) * dt_median

    return t_fixed, valid

def remove_outliers(z: np.ndarray, vz: np.ndarray, thr: np.ndarray) -> np.ndarray:
    """
    Aplica filtros robustos de limites físicos e detecção de spikes na altitude.

    Args:
        z (np.ndarray): Altitude (m).
        vz (np.ndarray): Velocidade vertical (cm/s).
        thr (np.ndarray): Comando de aceleração (thrOut_cmd).

    Returns:
        np.ndarray: Máscara booleana dos pontos válidos.
    """
    valid = np.ones_like(z, dtype=bool)

    # 1. Limites físicos amplos
    valid &= (z > -5.0) & (z < 1000.0)
    valid &= (vz > -2000.0) & (vz < 2000.0)
    valid &= (thr >= 800.0) & (thr <= 2200.0)

    # 2. Detecção de Spikes na Altitude (mudança brusca entre amostras)
    dz = np.abs(np.diff(z, prepend=z[0]))
    valid &= (dz < 5.0) # Máximo 5m de mudança entre amostras

    if valid.sum() < z.size * 0.05:
        print("Aviso: Filtro de dados muito agressivo. Revertendo e mantendo todos os dados.")
        return np.ones_like(z, dtype=bool)

    return valid


# --- PROCESSAMENTO PRINCIPAL ---

def process_flight_data(in_path: str, out_csv: str, out_mat: str, offset: float) -> None:
    """
    Função principal para ler dados de voo, aplicar filtros (manual e robusto),
    aplicar offset de altitude e salvar os resultados em CSV e MAT.

    Args:
        in_path (str): Caminho para o arquivo CSV de entrada.
        out_csv (str): Caminho para o arquivo CSV de saída corrigido.
        out_mat (str): Caminho para o arquivo MAT de saída corrigido.
        offset (float): Valor de offset (m) a ser somado à altitude (z).
    """
    # -----------------------------
    # 1. LEITURA DO CSV ORIGINAL
    # -----------------------------
    print(f"Iniciando leitura do CSV: {in_path}")

    data_lists: Dict[str, List[float]] = {
        "t_ms": [], "z_m": [], "vz_cm_s": [], "thrOut_cmd": []
    }

    try:
        with open(in_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or set(data_lists.keys()) != set(reader.fieldnames):
                raise ValueError("Cabeçalhos do CSV incompatíveis.")

            for row in reader:
                for key in data_lists:
                    data_lists[key].append(float(row[key]))

    except FileNotFoundError:
        print(f"Erro: Arquivo '{in_path}' não encontrado.")
        return
    except (KeyError, ValueError) as e:
        print(f"Erro ao processar dados CSV: {e}. Verifique o formato do arquivo.")
        return

    # Converte listas para arrays NumPy
    t = np.array(data_lists["t_ms"])
    z = np.array(data_lists["z_m"])
    vz = np.array(data_lists["vz_cm_s"])
    thr = np.array(data_lists["thrOut_cmd"])

    N_initial = len(t)
    print(f"Dados lidos: {N_initial} linhas.")

    # -----------------------------
    # 2. APLICAR FILTRO MANUAL (Exclusão para 900 registros)
    # -----------------------------
    # Limita o dataset ao máximo de 900 registros
    if N_initial > MAX_RECORDS:
        t = t[:MAX_RECORDS]
        z = z[:MAX_RECORDS]
        vz = vz[:MAX_RECORDS]
        thr = thr[:MAX_RECORDS]
        print(f"Filtro Manual: Dataset limitado a exatos {MAX_RECORDS} registros.")
    elif N_initial < MAX_RECORDS:
        print(f"Aviso: O arquivo original tem apenas {N_initial} registros, menos que o desejado ({MAX_RECORDS}).")

    # -----------------------------
    # 3. APLICAR AJUSTE MANUAL (-0.1m nos primeiros 40)
    # -----------------------------
    N_current = len(t)
    if N_current >= ADJUSTMENT_END_INDEX:
        adjustment_slice = slice(ADJUSTMENT_START_INDEX, ADJUSTMENT_END_INDEX)
        z[adjustment_slice] = z[adjustment_slice] + ALTITUDE_ADJUSTMENT
        print(f"Ajuste Manual: Subtraído {ALTITUDE_ADJUSTMENT}m na altitude (z) nos índices {ADJUSTMENT_START_INDEX} a {ADJUSTMENT_END_INDEX - 1}.")
    elif N_current > ADJUSTMENT_START_INDEX:
        # Aplica o ajuste em todos os pontos disponíveis até o final do array.
        adjustment_slice = slice(ADJUSTMENT_START_INDEX, N_current)
        z[adjustment_slice] = z[adjustment_slice] + ALTITUDE_ADJUSTMENT
        print(f"Aviso: Ajuste manual aplicado em z nos índices {ADJUSTMENT_START_INDEX} a {N_current - 1} (limite do arquivo).")
    else:
        print("Aviso: Dados insuficientes para aplicar o ajuste manual.")

    # -----------------------------
    # 4. APLICAR FILTRO ROBUSTO DE OUTLIERS (Dados)
    # -----------------------------
    print("Aplicando filtro robusto de outliers nos dados (z, vz, thr)...")
    valid_data_mask = remove_outliers(z, vz, thr)

    t = t[valid_data_mask]
    z = z[valid_data_mask]
    vz = vz[valid_data_mask]
    thr = thr[valid_data_mask]

    print(f"Amostras válidas após filtro de dados robusto: {len(t)}")

    # -----------------------------
    # 5. APLICAR FILTRO E CORREÇÃO DE TEMPO
    # -----------------------------
    print("Ajustando tempo (garantindo monotonicidade e linearização)...")
    t_fixed, valid_time_mask = clean_time(t)

    # O filtro de tempo se aplica aos dados restantes
    z = z[valid_time_mask]
    vz = vz[valid_time_mask]
    thr = thr[valid_time_mask]

    N_final = len(t_fixed)
    print(f"Pontos finais válidos após todos os filtros: {N_final}")

    if N_final == 0:
        print("Processamento abortado: Nenhum dado válido restou após a filtragem.")
        return

    # -----------------------------
    # 6. APLICAR SOMA GLOBAL (OFFSET)
    # -----------------------------
    print(f"Aplicando soma global (offset de {offset} m) na altitude (z)...")
    z = z + offset

    # -----------------------------
    # 7. SALVAR RESULTADOS
    # -----------------------------

    # Preparação dos dados para salvar (arredondamento)
    data_output: Dict[str, np.ndarray] = {
        "t_ms": np.round(t_fixed, 2),
        "z_m": np.round(z, 2),
        "vz_cm_s": np.round(vz, 2),
        "thrOut_cmd": np.round(thr, 2)
    }

    # Salvar CSV
    print(f"Salvando CSV corrigido e filtrado em: {out_csv}")
    header = list(data_output.keys())
    with open(out_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)

        rows = np.column_stack(list(data_output.values()))
        for row in rows:
            writer.writerow(row)

    # Salvar MAT
    print(f"Salvando .MAT corrigido e filtrado em: {out_mat}")
    savemat(out_mat, data_output)

    print("Pós-processamento concluído com sucesso.")


# --- EXECUÇÃO ---
if __name__ == "__main__":
    process_flight_data(INPUT_CSV, OUTPUT_CSV, OUTPUT_MAT, OFFSET)