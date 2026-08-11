import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

BENCHMARK_DIR = "benchmark"
PLOT_DIR = os.path.join(BENCHMARK_DIR, "plots")

def setup():
    if not os.path.exists(PLOT_DIR):
        os.makedirs(PLOT_DIR)
    
    # Use a professional style for academic papers
    plt.style.use('seaborn-v0_8-whitegrid')
    plt.rcParams.update({
        'font.size': 12,
        'axes.labelsize': 12,
        'axes.titlesize': 14,
        'figure.dpi': 300, # High resolution for papers
        'savefig.bbox': 'tight'
    })

def plot_encryption():
    csv_path = os.path.join(BENCHMARK_DIR, "encryption.csv")
    if not os.path.exists(csv_path): return
    
    df = pd.read_csv(csv_path)
    if df.empty: return
    
    # Create line plot
    plt.figure(figsize=(10, 5))
    plt.plot(range(len(df)), df['encryption_time_ms'], marker='o', markersize=3, linestyle='-', color='#1f77b4', linewidth=1.5)
    
    plt.title('Paillier Encryption Processing Time per Record')
    plt.xlabel('Record Index')
    plt.ylabel('Encryption Time (ms)')
    
    # Add a trendline/average line
    avg_time = df['encryption_time_ms'].mean()
    plt.axhline(y=avg_time, color='r', linestyle='--', label=f'Average ({avg_time:.2f} ms)')
    plt.legend()
    
    plt.savefig(os.path.join(PLOT_DIR, 'encryption_time.png'))
    plt.close()
    print("Generated: encryption_time.png")

def plot_decryption():
    csv_path = os.path.join(BENCHMARK_DIR, "decryption.csv")
    if not os.path.exists(csv_path): return
    
    df = pd.read_csv(csv_path)
    if df.empty: return
    
    plt.figure(figsize=(10, 5))
    plt.plot(range(len(df)), df['decryption_time_ms'], marker='s', markersize=3, linestyle='-', color='#2ca02c', linewidth=1.5)
    
    plt.title('Paillier Decryption Processing Time per Record')
    plt.xlabel('Record Index')
    plt.ylabel('Decryption Time (ms)')
    
    avg_time = df['decryption_time_ms'].mean()
    plt.axhline(y=avg_time, color='r', linestyle='--', label=f'Average ({avg_time:.2f} ms)')
    plt.legend()
    
    plt.savefig(os.path.join(PLOT_DIR, 'decryption_time.png'))
    plt.close()
    print("Generated: decryption_time.png")

def plot_processing():
    csv_path = os.path.join(BENCHMARK_DIR, "processing.csv")
    if not os.path.exists(csv_path): return
    
    df = pd.read_csv(csv_path)
    if df.empty: return
    
    # Separate HE and PLAIN
    df_he = df[df['security_mode'] == 'HE']
    df_plain = df[df['security_mode'] == 'PLAIN']
    
    if df_he.empty or df_plain.empty: return
    
    he_avg = df_he['total_processing_ms'].mean()
    plain_avg = df_plain['total_processing_ms'].mean()
    
    # Bar chart
    labels = ['Homomorphic (HE)', 'Plaintext (PLAIN)']
    values = [he_avg, plain_avg]
    
    plt.figure(figsize=(8, 6))
    bars = plt.bar(labels, values, color=['#ff7f0e', '#1f77b4'], width=0.5)
    
    # Log scale is recommended if difference is huge (e.g. 0.001 vs 2.5)
    plt.yscale('log')
    plt.title('Average Processing Time (HE vs Plaintext)\n[Logarithmic Scale]')
    plt.ylabel('Time (ms)')
    
    # Add labels on top of bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval, f'{yval:.4f} ms', ha='center', va='bottom', fontweight='bold')
    
    plt.savefig(os.path.join(PLOT_DIR, 'processing_comparison.png'))
    plt.close()
    print("Generated: processing_comparison.png")

def plot_storage():
    csv_path = os.path.join(BENCHMARK_DIR, "storage.csv")
    if not os.path.exists(csv_path): return
    
    df = pd.read_csv(csv_path)
    if df.empty: return
    
    categories = ['Speed', 'Course']
    # Averages
    plain_means = [df['speed_plain_size'].mean(), df['course_plain_size'].mean()]
    cipher_means = [df['speed_cipher_size'].mean(), df['course_cipher_size'].mean()]
    
    x = np.arange(len(categories))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(8, 6))
    rects1 = ax.bar(x - width/2, plain_means, width, label='Plaintext Size', color='#1f77b4')
    rects2 = ax.bar(x + width/2, cipher_means, width, label='Ciphertext Size', color='#d62728')
    
    ax.set_ylabel('Size (Bytes)')
    ax.set_title('Storage Overhead (Data Bloat)')
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.legend()
    
    # Add values
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{int(height)}B',
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=10)
    autolabel(rects1)
    autolabel(rects2)
    
    plt.savefig(os.path.join(PLOT_DIR, 'storage_overhead.png'))
    plt.close()
    print("Generated: storage_overhead.png")

def plot_validation():
    csv_path = os.path.join(BENCHMARK_DIR, "validation.csv")
    if not os.path.exists(csv_path): return
    
    df = pd.read_csv(csv_path)
    if df.empty: return
    
    plt.figure(figsize=(10, 3))
    plt.plot(range(len(df)), df['absolute_error'], marker='x', color='red', linestyle='None')
    
    plt.title('Precision Validation (Absolute Error between HE and Plaintext)')
    plt.xlabel('Record Index')
    plt.ylabel('Absolute Error')
    plt.ylim(-0.1, 0.1) # Highlight that it stays exactly at 0
    plt.yticks([-0.1, 0, 0.1])
    
    plt.savefig(os.path.join(PLOT_DIR, 'precision_validation.png'))
    plt.close()
    print("Generated: precision_validation.png")

if __name__ == "__main__":
    print("Starting Plot Generation for Paper...")
    setup()
    plot_encryption()
    plot_decryption()
    plot_processing()
    plot_storage()
    plot_validation()
    print(f"All plots successfully saved to: {os.path.abspath(PLOT_DIR)}")
