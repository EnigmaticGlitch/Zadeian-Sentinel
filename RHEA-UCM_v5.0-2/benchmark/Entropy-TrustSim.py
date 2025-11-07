
# Entropy-Trust Simulation  
import numpy as np  
import matplotlib.pyplot as plt  

entropy = np.linspace(0, 1, 100)  
trust = 1.0 - (1.0 / (1 + np.exp(-10*(0.6 - entropy))))  # Sigmoid collapse  

plt.plot(entropy, trust, color='#7E3AF2', linewidth=3)  
plt.axhline(0.4, linestyle='--', color='red', label='Legal/Technical Threshold')  
plt.annotate('Failsafe Trigger', (0.72, 0.35), fontsize=10, color='red')  
plt.xlabel('Entropy (Chaos Metric)'); plt.ylabel('Trust (Stability)')  
plt.title('ZADIE-RHEA Collapse Correlation (Patented)')  
plt.legend(); plt.grid(); plt.show()  
