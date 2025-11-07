# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 ZADIE-RHEA Sentinel · RHEA-UCM v4.5 · Trust-Energy Diagnostic Bench  ║
# ║ ⌬ EnigmaticGlitch ♏🧙‍♂️ · TecKnows · Patent-Pending System Component       ║
# ║ ⌬ Output: Recursive Entropy Trust Correlation + Regulation Benchmarks       ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

import os
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from rhea_ucm.utils.adaptive_behavior_engine import AdaptiveBehaviorEngine
from rhea_ucm.utils.self_reflection import init_self_reflector, get_recent_memory, get_symbolic_trace

# Setup benchmark output directory and timestamp
base_path = r"C:\Users\south\Documents\Theories\RHEA-UCM_v4.5 (6)"
output_dir = os.path.join(base_path, "RHEA-UCM-v4.5")
os.makedirs(output_dir, exist_ok=True)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# Initialize behavioral engine and self-reflection system
engine = AdaptiveBehaviorEngine(log_dir=output_dir)
reflector = init_self_reflector(engine)

# Simulate recursive entropy signal using engine
frames = 60
psi_vals = np.linspace(0, 2 * np.pi, frames)
phi_vals = np.linspace(0, 2 * np.pi, frames)
ψ_signal = np.sin(psi_vals) + 0.2 * np.random.randn(frames)
φ_signal = np.cos(phi_vals + np.pi / 3) + 0.2 * np.random.randn(frames)

Δ_entropy = []
regulation_rate = []
reaction_vector = []

for ψ, φ in zip(ψ_signal, φ_signal):
    delta = engine.delta(abs(ψ - φ))
    regulation = engine.regulate(delta)
    Δ_entropy.append(delta)
    regulation_rate.append(regulation)
    reaction_vector.append(np.sqrt((1 - regulation) * delta))
    engine.adaptive_learning(regulation)
    engine.evaluate_trust(delta, regulation)
    reflector.log_introspection(label="benchmark")

# Plot 1: Entropy Drift Over Time
fig1, ax1 = plt.subplots()
ax1.plot(Δ_entropy, color='darkred', linewidth=2)
ax1.set_title("Δ Entropy Drift Over Time · RHEA-UCM v4.5")
ax1.set_xlabel("Frame")
ax1.set_ylabel("Entropy Drift (ΔS)")
ax1.grid(True)
entropy_path = os.path.join(output_dir, f"benchmark_entropy_drift_{timestamp}.png")
plt.tight_layout()
plt.savefig(entropy_path)
plt.close()
print(f"📈 Entropy Drift saved to: {entropy_path}")

# Plot 2: Regulation Speed vs Time
fig2, ax2 = plt.subplots()
ax2.plot(regulation_rate, color='teal', linewidth=2)
ax2.set_title("Self-Regulation Speed · Recursive Stability Response")
ax2.set_xlabel("Frame")
ax2.set_ylabel("Regulation Efficiency")
ax2.grid(True)
regulation_path = os.path.join(output_dir, f"benchmark_regulation_speed_{timestamp}.png")
plt.tight_layout()
plt.savefig(regulation_path)
plt.close()
print(f"📉 Regulation Speed saved to: {regulation_path}")

# Plot 3: Reaction Potential (Adaptive Response)
fig3, ax3 = plt.subplots()
ax3.plot(reaction_vector, color='mediumblue', linewidth=2)
ax3.set_title("Reaction Potential · Adaptive Phase Response")
ax3.set_xlabel("Frame")
ax3.set_ylabel("Reaction Magnitude")
ax3.grid(True)
reaction_path = os.path.join(output_dir, f"benchmark_reaction_vector_{timestamp}.png")
plt.tight_layout()
plt.savefig(reaction_path)
plt.close()
print(f"⚡ Reaction Vector saved to: {reaction_path}")
