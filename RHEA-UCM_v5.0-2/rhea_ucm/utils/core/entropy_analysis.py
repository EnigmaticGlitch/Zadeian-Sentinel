# ╔══════════════════════════════════════════════════════════════════════════════════════
# ⌬ ZADEIAN-RHEA Sentinel v5.0 · Entropy Analysis & Trend Mapping
# ⌬ File: entropy_analysis.py
# ⌬ Tier: Sovereign · Glyphset: Δ🧠Φ📉
# ⌬ Description: Monitors entropy stability, detects spikes/drops, scores buffer trustworthiness
# ═══════════════════════════════════════════════════════════════════════════════════════

import os
import sys
import numpy as np
import math
import time
import logging
from collections import deque

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class EntropyAnalyzer:
    def __init__(self, window=100, threshold_k=3):
        self.entropy_window = deque(maxlen=window)
        self.slope_window = deque(maxlen=window)
        self.accel_window = deque(maxlen=window)
        self.window_size = window
        self.spike_threshold = 0.20   # configurable
        self.drop_threshold = 0.15
        self.threshold_k = threshold_k
        self.log = []
        self.last_entropy = None
        self.last_slope = None
        self.adaptive_thresh_history = []
        self.alert_history = []

    def update(self, entropy_value):
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        self.entropy_window.append(entropy_value)
        slope = None
        accel = None

        # Calculate slope and acceleration
        if len(self.entropy_window) >= 2:
            slope = self.entropy_window[-1] - self.entropy_window[-2]
            self.slope_window.append(slope)
        if len(self.entropy_window) >= 3:
            accel = self.entropy_window[-1] - 2 * self.entropy_window[-2] + self.entropy_window[-3]
            self.accel_window.append(accel)

        # Detect spike/drop (basic)
        if self.last_entropy is not None:
            delta = entropy_value - self.last_entropy
            if delta >= self.spike_threshold:
                logging.info(f"[Δ] (ENTROPY) Spike detected: +{delta:.4f}")
                self.log.append((timestamp, "spike", entropy_value, delta))
            elif delta <= -self.drop_threshold:
                logging.warning(f"[Δ] (ENTROPY) Drop detected: {delta:.4f}")
                self.log.append((timestamp, "drop", entropy_value, delta))
        self.last_entropy = entropy_value

        # Adaptive threshold/alert (volatility)
        adaptive_thresh = None
        alert = False
        if len(self.entropy_window) >= self.window_size:
            arr = np.array(self.entropy_window)
            mean = arr.mean()
            sigma = arr.std()
            adaptive_thresh = mean - self.threshold_k * sigma
            self.adaptive_thresh_history.append(adaptive_thresh)
            alert = entropy_value < adaptive_thresh
            self.alert_history.append(alert)
            if alert:
                logging.warning(f"[Δ] (ENTROPY) ALERT: Value {entropy_value:.4f} < adaptive threshold {adaptive_thresh:.4f}")
                self.log.append((timestamp, "adaptive_alert", entropy_value, adaptive_thresh))

        # Slope/accel anomaly
        if slope is not None and abs(slope) > self.spike_threshold:
            self.log.append((timestamp, "slope_anomaly", entropy_value, slope))
        if accel is not None and abs(accel) > self.spike_threshold:
            self.log.append((timestamp, "accel_anomaly", entropy_value, accel))

        self.last_slope = slope

    def get_entropy_trend(self):
        return list(self.entropy_window)[-self.window_size:]

    def get_log(self):
        return self.log

    def get_slope_trend(self):
        return list(self.slope_window)[-self.window_size:]

    def get_accel_trend(self):
        return list(self.accel_window)[-self.window_size:]

    def get_adaptive_thresh_trend(self):
        return list(self.adaptive_thresh_history)[-self.window_size:]

    def get_alert_trend(self):
        return list(self.alert_history)[-self.window_size:]

    def get_moving_average(self):
        if not self.entropy_window:
            return 0.0
        return sum(self.entropy_window) / len(self.entropy_window)

    def get_entropy_score(self):
        # 0.0 to 1.0 normalized stability trust score (lower std dev and volatility = more trust)
        if not self.entropy_window:
            return 0.0
        std_dev = np.std(self.entropy_window)
        slope_vol = np.std(self.slope_window) if self.slope_window else 0.0
        # Score penalizes both entropy volatility and fast swings
        base_score = max(0.0, 1.0 - std_dev)
        swing_penalty = min(0.5, slope_vol)
        return max(0.0, base_score - swing_penalty)