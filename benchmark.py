import time
import os
import csv
import json
import platform
import sys
import datetime
from phe import paillier
import streamlit as st

# Configuration Flag
BENCHMARK_ENABLED = True

# Helper to maintain state across Streamlit reruns
def get_benchmark_state():
    if 'benchmark_data' not in st.session_state:
        st.session_state['benchmark_data'] = {
            'encryption': [],
            'processing': [],
            'decryption': [],
            'storage': [],
            'validation': []
        }
    return st.session_state['benchmark_data']

def is_enabled():
    return BENCHMARK_ENABLED

def _get_size(obj):
    """Fallback size calculation. Sys.getsizeof is not deep for dicts, but good enough for numbers."""
    if isinstance(obj, paillier.EncryptedNumber):
        # Approximate ciphertext size for Paillier based on exponent and ciphertext BigInt length
        # Using string representation as it reflects serialized size (which matters for SQLite storage overhead)
        return len(str(obj.ciphertext())) + sys.getsizeof(obj.exponent)
    return sys.getsizeof(obj)

# ---------------------------------------------------------
# Timing Hooks
# ---------------------------------------------------------

class Timer:
    def __init__(self):
        self.start_time = None
        self.duration_ms = 0.0

    def __enter__(self):
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        end_time = time.perf_counter()
        self.duration_ms = (end_time - self.start_time) * 1000.0

def measure_time(func):
    """Decorator to measure execution time of a function."""
    def wrapper(*args, **kwargs):
        if not BENCHMARK_ENABLED:
            return func(*args, **kwargs)
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        return result, (end - start) * 1000.0
    return wrapper

# ---------------------------------------------------------
# Recording Functions
# ---------------------------------------------------------

def record_encryption(record_id, timestamp, mode, duration_ms, pt_size, ct_size, pub_key=None):
    if not BENCHMARK_ENABLED: return
    state = get_benchmark_state()
    key_size = pub_key.n.bit_length() if pub_key else 0
    state['encryption'].append({
        'record_id': record_id,
        'timestamp': timestamp,
        'security_mode': mode,
        'encryption_time_ms': duration_ms,
        'plaintext_size_bytes': pt_size,
        'ciphertext_size_bytes': ct_size,
        'algorithm': 'Paillier' if mode == 'HE' else 'None',
        'key_size': key_size
    })

def record_processing(record_id, timestamp, mode, delta_ms, rot_ms, risk_ms, total_ms):
    if not BENCHMARK_ENABLED: return
    state = get_benchmark_state()
    state['processing'].append({
        'record_id': record_id,
        'timestamp': timestamp,
        'security_mode': mode,
        'delta_speed_processing_ms': delta_ms,
        'rot_processing_ms': rot_ms,
        'risk_score_processing_ms': risk_ms,
        'total_processing_ms': total_ms
    })

def record_decryption(record_id, timestamp, duration_ms):
    if not BENCHMARK_ENABLED: return
    state = get_benchmark_state()
    state['decryption'].append({
        'record_id': record_id,
        'timestamp': timestamp,
        'decryption_time_ms': duration_ms
    })

def record_validation(record_id, timestamp, pt_risk, dec_risk):
    if not BENCHMARK_ENABLED: return
    state = get_benchmark_state()
    pt_risk = float(pt_risk)
    dec_risk = float(dec_risk)
    abs_err = abs(pt_risk - dec_risk)
    rel_err = (abs_err / abs(pt_risk)) if pt_risk != 0 else 0
    state['validation'].append({
        'record_id': record_id,
        'timestamp': timestamp,
        'plaintext_risk_score': pt_risk,
        'decrypted_risk_score': dec_risk,
        'absolute_error': abs_err,
        'relative_error': rel_err
    })

def record_storage(record_id, timestamp, sp_pt, sp_ct, co_pt, co_ct, ri_pt, ri_ct):
    if not BENCHMARK_ENABLED: return
    state = get_benchmark_state()
    state['storage'].append({
        'record_id': record_id,
        'timestamp': timestamp,
        'speed_plain_size': _get_size(sp_pt) if sp_pt is not None else 0,
        'speed_cipher_size': _get_size(sp_ct) if sp_ct is not None else 0,
        'course_plain_size': _get_size(co_pt) if co_pt is not None else 0,
        'course_cipher_size': _get_size(co_ct) if co_ct is not None else 0,
        'risk_plain_size': _get_size(ri_pt) if ri_pt is not None else 0,
        'risk_cipher_size': _get_size(ri_ct) if ri_ct is not None else 0
    })

# ---------------------------------------------------------
# Exporter
# ---------------------------------------------------------

def _write_csv(filepath, data_list):
    if not data_list: return
    keys = data_list[0].keys()
    try:
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data_list)
    except PermissionError:
        import streamlit as st
        st.warning(f"⚠️ Gagal menyimpan {filepath} karena file sedang dibuka (mungkin di Excel). Silakan tutup file tersebut agar data bisa diperbarui.")
    except Exception as e:
        print(f"Error writing {filepath}: {e}")

def _save_environment(folder):
    env_data = {
        'timestamp': datetime.datetime.now().isoformat(),
        'os': platform.system() + " " + platform.release(),
        'cpu': platform.processor(),
        'python_version': sys.version,
        'sqlite_version': 'bundled_with_python',
        'paillier_version': 'python-paillier'
    }
    with open(os.path.join(folder, 'environment.json'), 'w') as f:
        json.dump(env_data, f, indent=4)

def _generate_summary(folder, state=None):
    summary = {}
    
    # helper to read csv
    def read_csv(filename):
        path = os.path.join(folder, filename)
        if not os.path.exists(path): return []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return list(csv.DictReader(f))
        except Exception:
            return []
            
    enc = read_csv('encryption.csv')
    proc = read_csv('processing.csv')
    dec = read_csv('decryption.csv')
    val = read_csv('validation.csv')
    
    if proc:
        summary['total_records'] = len(proc)
        summary['average_processing_time_ms'] = sum(float(x['total_processing_ms']) for x in proc) / len(proc)
    
    if enc:
        summary['average_encryption_time_ms'] = sum(float(x['encryption_time_ms']) for x in enc) / len(enc)
        summary['average_ciphertext_size_bytes'] = sum(float(x['ciphertext_size_bytes']) for x in enc) / len(enc)
        summary['average_plaintext_size_bytes'] = sum(float(x['plaintext_size_bytes']) for x in enc) / len(enc)
        
    if dec:
        summary['average_decryption_time_ms'] = sum(float(x['decryption_time_ms']) for x in dec) / len(dec)
        
    if val:
        errors = [float(x['absolute_error']) for x in val]
        if errors:
            summary['maximum_error'] = max(errors)
            summary['minimum_error'] = min(errors)
            summary['average_error'] = sum(errors) / len(errors)
        
    summary_file = os.path.join(folder, 'summary.json')
    try:
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=4)
    except PermissionError:
        import streamlit as st
        st.warning(f"⚠️ Gagal menyimpan {summary_file} karena file sedang dibuka.")
    except Exception as e:
        print(f"Error writing {summary_file}: {e}")

def export_benchmarks():
    if not BENCHMARK_ENABLED: return
    state = get_benchmark_state()
    
    out_dir = "benchmark"
    os.makedirs(out_dir, exist_ok=True)
    
    _write_csv(os.path.join(out_dir, 'encryption.csv'), state.get('encryption'))
    _write_csv(os.path.join(out_dir, 'processing.csv'), state.get('processing'))
    _write_csv(os.path.join(out_dir, 'decryption.csv'), state.get('decryption'))
    _write_csv(os.path.join(out_dir, 'validation.csv'), state.get('validation'))
    _write_csv(os.path.join(out_dir, 'storage.csv'), state.get('storage'))
    
    _save_environment(out_dir)
    _generate_summary(out_dir, state)
    
    # Reset state after export so multiple runs don't endlessly accumulate
    st.session_state['benchmark_data'] = {
        'encryption': [], 'processing': [], 'decryption': [], 'storage': [], 'validation': []
    }
