# ============================================
# FirstCrack.py
# FIXED VERSION - No Unicode emojis, uses simple text
# ============================================

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from datetime import datetime
import time
import os

# 设置matplotlib使用支持基本字符的字体
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

print("=" * 70)
print("      COFFEE ROASTING LOGGER WITH 1ST CRACK PREDICTION")
print("       Real-time prediction with full information display")
print("=" * 70)

class FirstCrackLogger:
    def __init__(self, bean_name="Unnamed", record_interval=15, target_fc_temp=200):
        self.bean_name = bean_name
        self.record_interval = record_interval
        self.target_fc_temp = target_fc_temp
        self.start_time = None
        self.times = []
        self.temps = []
        self.events = []
        self.ror_values = []

        # Prediction related
        self.fc_predicted_time = None
        self.fc_prediction_history = []
        self.last_prediction_update = 0
        self.prediction_enabled = True

        # Chart elements
        self.fc_target_line = None
        self.prediction_info_text = None
        self.fc_time_texts = []

        self.setup_chart()

        print(f"Initialized: {bean_name}")
        print(f"Recording interval: {record_interval} seconds")
        print(f"Target 1st Crack Temperature: {target_fc_temp}C")
        print("-" * 50)

    def setup_chart(self):
        self.fig, (self.ax1, self.ax3) = plt.subplots(2, 1, figsize=(16, 11),
                                                      height_ratios=[8, 1.5])
        self.fig.suptitle(f'Roasting Profile: {self.bean_name} | Target 1st Crack: {self.target_fc_temp}C',
                         fontsize=16, fontweight='bold')

        # Temperature axis
        self.ax1.set_xlabel('Time (minutes:seconds)', fontsize=12)
        self.ax1.set_ylabel('Temperature (C)', color='blue', fontsize=12)
        self.ax1.set_ylim(100, 250)
        self.ax1.grid(True, alpha=0.2, linestyle='--')

        # Temperature curve
        self.temp_line, = self.ax1.plot([], [], 'b-', linewidth=3, label='Bean Temperature')
        self.temp_dots, = self.ax1.plot([], [], 'bo', markersize=6, alpha=0.6)

        # RoR axis
        self.ax2 = self.ax1.twinx()
        self.ax2.set_ylabel('Rate of Rise (RoR) C/min', color='red', fontsize=12)
        self.ax2.set_ylim(0, 35)

        # RoR curve
        self.ror_line, = self.ax2.plot([], [], 'r--', linewidth=2.5, label='Rate of Rise (RoR)')
        self.ax2.axhline(y=0, color='gray', linestyle=':', alpha=0.5)

        # 1st Crack target temperature line
        self.fc_target_line = self.ax1.axhline(y=self.target_fc_temp, color='darkorange',
                                               linestyle='--', linewidth=3, alpha=0.8,
                                               label=f'Target 1st Crack: {self.target_fc_temp}C')

        # Main prediction text box (top-right)
        self.main_prediction_text = self.ax1.text(0.98, 0.96, '', transform=self.ax1.transAxes,
                                                 fontsize=13, verticalalignment='top',
                                                 horizontalalignment='right',
                                                 bbox=dict(boxstyle='round,pad=0.8', facecolor='yellow',
                                                          alpha=0.95, edgecolor='black', linewidth=2))
        self.main_prediction_text.set_visible(False)

        # Detailed prediction box (left side)
        self.detailed_prediction_text = self.ax1.text(0.02, 0.96, '', transform=self.ax1.transAxes,
                                                     fontsize=11, verticalalignment='top',
                                                     horizontalalignment='left',
                                                     bbox=dict(boxstyle='round,pad=0.6', facecolor='lightblue',
                                                              alpha=0.9, edgecolor='blue', linewidth=1.5))
        self.detailed_prediction_text.set_visible(False)

        # Bottom information area
        self.ax3.axis('off')
        self.prediction_info_text = self.ax3.text(0.5, 0.7, 'PREDICTION: Waiting for temperature >150C...',
                                                 transform=self.ax3.transAxes,
                                                 fontsize=12, ha='center', va='center', fontweight='bold',
                                                 bbox=dict(boxstyle='round,pad=1.0', facecolor='lightgray',
                                                          alpha=0.9, edgecolor='gray', linewidth=2))

        # Legend
        lines1, labels1 = self.ax1.get_legend_handles_labels()
        lines2, labels2 = self.ax2.get_legend_handles_labels()
        self.ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=10)

        plt.tight_layout()
        plt.ion()
        plt.show(block=False)

    def start_roast(self):
        """Start roasting log"""
        self.start_time = time.time()
        print(f"\nSTARTING ROAST: {self.bean_name}")
        print("=" * 80)
        print("Time    Temp(C)   RoR      ΔTemp/min  To Target  Est.Time  Confidence  Predicted Time")
        print("-" * 80)

    def predict_fc_time_simple(self):
        """Simple but reliable prediction method"""
        if len(self.temps) < 3:
            return None, 0.0

        current_temp = self.temps[-1]
        if current_temp >= self.target_fc_temp - 1:
            return None, 0.0

        # Calculate recent average RoR
        window_size = min(4, len(self.temps) - 1)
        total_temp_change = 0
        total_time_change = 0

        for i in range(1, window_size + 1):
            temp_change = self.temps[-i] - self.temps[-i-1]
            time_change = self.times[-i] - self.times[-i-1]
            total_temp_change += temp_change
            total_time_change += time_change

        if total_time_change == 0:
            return None, 0.0

        avg_ror = (total_temp_change / total_time_change) * 60
        if avg_ror <= 0:
            return None, 0.0

        # Calculate remaining temperature difference
        temp_to_go = self.target_fc_temp - current_temp

        # Calculate estimated time
        estimated_time = (temp_to_go / avg_ror) * 60

        # Calculate confidence
        confidence = self.calculate_confidence_simple(avg_ror)

        predicted_time = self.times[-1] + estimated_time
        return predicted_time, confidence

    def calculate_confidence_simple(self, current_ror):
        """Calculate confidence - simple version"""
        if len(self.ror_values) < 3:
            return 0.5

        # Check RoR stability
        recent_rors = self.ror_values[-3:]
        ror_std = np.std(recent_rors)
        ror_mean = np.mean(recent_rors)

        if ror_mean == 0:
            return 0.5

        # Lower coefficient of variation = higher confidence
        cv = ror_std / ror_mean
        confidence = max(0.3, 1 - min(cv, 1.5))

        # Increase confidence if RoR is in reasonable range
        if 5 <= current_ror <= 20:
            confidence *= 1.2
        elif current_ror > 25 or current_ror < 2:
            confidence *= 0.7

        return min(confidence, 0.95)

    def update_prediction_display(self):
        """Update prediction display - using simple text instead of emojis"""
        if not self.prediction_enabled:
            return

        current_time = self.times[-1] if self.times else 0
        current_temp = self.temps[-1] if self.temps else 0
        current_ror = self.ror_values[-1] if self.ror_values else 0

        # Clear old prediction texts
        self.clear_prediction_texts()

        # If very close to target, stop prediction
        if current_temp >= self.target_fc_temp - 2:
            status_text = f"ALMOST AT TARGET: {current_temp:.1f}C / {self.target_fc_temp}C"
            self.main_prediction_text.set_text(status_text)
            self.main_prediction_text.set_bbox(dict(boxstyle='round,pad=0.8', facecolor='lightgreen', alpha=0.95))
            self.main_prediction_text.set_visible(True)

            self.detailed_prediction_text.set_text(f"Target temperature nearly reached\nRoR: {current_ror:.1f}C/min")
            self.detailed_prediction_text.set_visible(True)

            info_text = (f"TARGET TEMPERATURE REACHED\n"
                        f"Current: {current_temp:.1f}C | Target: {self.target_fc_temp}C | RoR: {current_ror:.1f}C/min")
            self.prediction_info_text.set_text(info_text)
            self.prediction_info_text.set_bbox(dict(boxstyle='round,pad=1.0', facecolor='lightgreen', alpha=0.9))
            return

        # Don't predict if temperature is too low
        if current_temp < 150:
            status_text = f"TOO EARLY FOR PREDICTION: {current_temp:.1f}C (need >150C)"
            self.main_prediction_text.set_text(status_text)
            self.main_prediction_text.set_bbox(dict(boxstyle='round,pad=0.8', facecolor='lightgray', alpha=0.95))
            self.main_prediction_text.set_visible(True)

            info_text = f"Waiting for bean temperature >150C...\nCurrent: {current_temp:.1f}C | Target: {self.target_fc_temp}C"
            self.prediction_info_text.set_text(info_text)
            self.prediction_info_text.set_bbox(dict(boxstyle='round,pad=1.0', facecolor='lightgray', alpha=0.9))
            return

        # Get prediction
        predicted_time, confidence = self.predict_fc_time_simple()

        if predicted_time is None:
            self.main_prediction_text.set_text("CALCULATING PREDICTION...")
            self.main_prediction_text.set_bbox(dict(boxstyle='round,pad=0.8', facecolor='yellow', alpha=0.95))
            self.main_prediction_text.set_visible(True)
            return

        # Record prediction history
        self.fc_predicted_time = predicted_time
        self.fc_prediction_history.append((current_time, predicted_time, confidence))
        self.last_prediction_update = current_time

        # Calculate time remaining
        time_to_fc = predicted_time - current_time

        if time_to_fc <= 0:
            return

        # Format times
        minutes = int(time_to_fc // 60)
        seconds = int(time_to_fc % 60)
        pred_minutes = int(predicted_time // 60)
        pred_seconds = int(predicted_time % 60)
        current_minutes = int(current_time // 60)
        current_seconds = int(current_time % 60)

        # Calculate temperature remaining
        temp_to_go = self.target_fc_temp - current_temp

        # Confidence level and styling
        if confidence > 0.7:
            conf_level = "HIGH"
            conf_symbol = "[HIGH]"  # 使用文本符号
            bg_color = "lightgreen"
            text_color = "darkgreen"
            main_box_color = "lightgreen"
        elif confidence > 0.5:
            conf_level = "MEDIUM"
            conf_symbol = "[MED]"   # 使用文本符号
            bg_color = "yellow"
            text_color = "darkgoldenrod"
            main_box_color = "yellow"
        else:
            conf_level = "LOW"
            conf_symbol = "[LOW]"   # 使用文本符号
            bg_color = "lightcoral"
            text_color = "darkred"
            main_box_color = "lightcoral"

        # ========== MAIN PREDICTION TEXT BOX (Right Top) ==========
        main_text = (f"PREDICTED 1ST CRACK\n"
                    f"====================\n"
                    f"Predicted At: {pred_minutes:02d}:{pred_seconds:02d}\n"
                    f"Time Remaining: {minutes}m {seconds:02d}s\n"
                    f"Confidence: {conf_symbol} ({confidence*100:.0f}%)\n"
                    f"Temp: {current_temp:.1f}C -> {self.target_fc_temp}C")

        self.main_prediction_text.set_text(main_text)
        self.main_prediction_text.set_bbox(dict(boxstyle='round,pad=0.8', facecolor=main_box_color,
                                               alpha=0.95, edgecolor=text_color, linewidth=2))
        self.main_prediction_text.set_visible(True)

        # ========== DETAILED PREDICTION TEXT BOX (Left Top) ==========
        detailed_text = (f"CURRENT STATUS\n"
                        f"===============\n"
                        f"Current Time: {current_minutes:02d}:{current_seconds:02d}\n"
                        f"Bean Temp: {current_temp:.1f}C\n"
                        f"RoR: {current_ror:.1f}C/min\n"
                        f"Temp to Go: {temp_to_go:.1f}C\n"
                        f"Avg RoR (last 4): {np.mean(self.ror_values[-4:] if len(self.ror_values) >= 4 else self.ror_values):.1f}C/min")

        self.detailed_prediction_text.set_text(detailed_text)
        self.detailed_prediction_text.set_visible(True)

        # ========== PREDICTION MARKER ON X-AXIS ==========
        y_min, y_max = self.ax1.get_ylim()
        marker_y = y_min + (y_max - y_min) * 0.05

        # Prediction time marker text on X-axis
        time_text = self.ax1.text(
            predicted_time,
            marker_y,
            f'Pred: {pred_minutes:02d}:{pred_seconds:02d}',
            fontsize=13,
            ha='center',
            va='bottom',
            color=text_color,
            fontweight='bold',
            bbox=dict(
                boxstyle='round,pad=0.6',
                facecolor=bg_color,
                alpha=0.95,
                edgecolor=text_color,
                linewidth=2
            ),
            zorder=10
        )
        self.fc_time_texts.append(time_text)

        # Optional: Add a subtle line connecting to target temperature
        line = self.ax1.plot([predicted_time, predicted_time], [marker_y + 5, self.target_fc_temp - 10],
                           color=text_color, linestyle=':', alpha=0.4, linewidth=1.5)[0]
        self.fc_time_texts.append(line)

        # ========== BOTTOM INFORMATION AREA ==========
        info_text = (f"1ST CRACK PREDICTION DETAILS\n"
                    f"=============================\n"
                    f"Predicted Time: {pred_minutes:02d}:{pred_seconds:02d} ({time_to_fc:.0f}s from now)\n"
                    f"Current Temperature: {current_temp:.1f}C | Remaining: {temp_to_go:.1f}C\n"
                    f"Current RoR: {current_ror:.1f}C/min | Confidence: {conf_level} ({confidence*100:.0f}%)\n"
                    f"Prediction based on last {min(4, len(self.temps)-1)} data points")

        self.prediction_info_text.set_text(info_text)
        self.prediction_info_text.set_bbox(dict(boxstyle='round,pad=1.0', facecolor=bg_color, alpha=0.9))

        return time_to_fc, confidence

    def clear_prediction_texts(self):
        """Clear all prediction text objects"""
        for text_obj in self.fc_time_texts:
            try:
                if hasattr(text_obj, 'remove'):
                    text_obj.remove()
            except:
                pass
        self.fc_time_texts = []

    def add_temperature(self, temperature, event=None):
        if self.start_time is None:
            self.start_roast()

        if not self.times:
            current_time = 0
        else:
            current_time = self.times[-1] + self.record_interval

        self.times.append(current_time)
        self.temps.append(temperature)

        if event:
            self.events.append((current_time, temperature, event))

        # Calculate RoR
        ror = self.calculate_ror()
        self.ror_values.append(ror)

        # Update prediction
        prediction_result = self.update_prediction_display()

        # Update chart
        self.update_chart()

        # Print status
        self.print_status(current_time, temperature, ror, prediction_result, event)

        return ror

    def calculate_ror(self):
        """Calculate Rate of Rise"""
        if len(self.temps) < 2:
            return 0

        current_temp = self.temps[-1]
        prev_temp = self.temps[-2]
        time_diff = self.record_interval

        instantaneous_ror = (current_temp - prev_temp) / time_diff * 60

        # Simple filtering
        if instantaneous_ror > 30:
            return 30
        elif instantaneous_ror < 0:
            return 0
        else:
            return instantaneous_ror

    def update_chart(self):
        self.temp_line.set_data(self.times, self.temps)
        self.temp_dots.set_data(self.times, self.temps)

        if len(self.ror_values) > 1:
            self.ror_line.set_data(self.times[1:], self.ror_values[1:])

        if self.times:
            max_time = max(self.times)
            self.ax1.set_xlim(-10, max(600, max_time + 50))

            if self.temps:
                min_temp = max(100, min(self.temps) - 20)
                max_temp = min(250, max(self.temps) + 20)
                self.ax1.set_ylim(min_temp, max_temp)

            if len(self.ror_values) > 1:
                ror_max = max(self.ror_values[1:]) + 5
                self.ax2.set_ylim(0, min(40, ror_max))

        self.update_events()
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()
        plt.pause(0.01)

    def update_events(self):
        if hasattr(self, 'event_markers'):
            for marker in self.event_markers:
                marker.remove()

        if hasattr(self, 'event_texts'):
            for text in self.event_texts:
                text.remove()

        self.event_markers = []
        self.event_texts = []

        for event_time, event_temp, event_name in self.events:
            # Event vertical line
            vline = self.ax1.axvline(x=event_time, color='green',
                                    linestyle='--', alpha=0.6, linewidth=1.5)
            self.event_markers.append(vline)

            # Event marker point
            marker, = self.ax1.plot(event_time, event_temp, 's',
                                   color='green', markersize=12,
                                   markeredgecolor='white', markeredgewidth=2)
            self.event_markers.append(marker)

            # Event text
            y_min, y_max = self.ax1.get_ylim()
            text_y = y_max - (y_max - event_temp) * 0.2

            # Format time for event
            event_min = int(event_time // 60)
            event_sec = int(event_time % 60)

            text = self.ax1.text(event_time, text_y, f'{event_name}\n{event_min:02d}:{event_sec:02d}',
                               fontsize=11, ha='center', va='bottom',
                               color='green', fontweight='bold',
                               bbox=dict(boxstyle="round,pad=0.5",
                                        facecolor='white',
                                        edgecolor='green',
                                        alpha=0.9))
            self.event_texts.append(text)

            # Add time on X-axis for event
            time_text = self.ax1.text(event_time, y_min + (y_max - y_min) * 0.02,
                                     f'{event_min:02d}:{event_sec:02d}',
                                     fontsize=9, ha='center', va='bottom',
                                     color='green', alpha=0.8, fontweight='bold')
            self.event_texts.append(time_text)

    def print_status(self, current_time, temperature, ror, prediction_result, event=None):
        minutes = int(current_time // 60)
        seconds = int(current_time % 60)

        # Basic information
        status = f"{minutes:02d}:{seconds:02d}  {temperature:6.1f}C  {ror:6.1f}"

        # Temperature trend
        if len(self.temps) >= 2:
            temp_change = temperature - self.temps[-2]
            change_per_min = temp_change / (self.record_interval/60)
            status += f"  {change_per_min:+7.1f}"
        else:
            status += "         "

        # Temperature to target
        temp_to_target = self.target_fc_temp - temperature
        if temp_to_target > 0:
            status += f"  {temp_to_target:7.1f}C"
        else:
            status += "        -  "

        # Prediction information
        if prediction_result:
            time_to_fc, confidence = prediction_result
            pred_min = int(time_to_fc // 60)
            pred_sec = int(time_to_fc % 60)

            # Format predicted absolute time
            pred_abs_time = current_time + time_to_fc
            pred_abs_min = int(pred_abs_time // 60)
            pred_abs_sec = int(pred_abs_time % 60)

            # Confidence indicator using text symbols
            if confidence > 0.7:
                conf_indicator = "[H]"
            elif confidence > 0.5:
                conf_indicator = "[M]"
            else:
                conf_indicator = "[L]"

            status += f"  {pred_min:02d}:{pred_sec:02d}  {conf_indicator} {confidence*100:5.0f}%"
            status += f"  -> {pred_abs_min:02d}:{pred_abs_sec:02d}"
        else:
            status += "           -               -  "

        print(status)

        # Event marker
        if event:
            print(f"  >>> EVENT: {event}")

    def add_event(self, event_name):
        if self.temps:
            self.add_temperature(self.temps[-1], event_name)

    def save_data(self):
        if len(self.times) < 2:
            print("Not enough data to save")
            return None, None

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = "".join(c for c in self.bean_name if c.isalnum() or c in (' ', '-', '_'))

        csv_file = f"roast_{safe_name}_{timestamp}.csv"
        png_file = f"roast_chart_{safe_name}_{timestamp}.png"

        data = {
            'Time_s': self.times,
            'Temp_C': self.temps,
            'RoR_C_per_min': [0] + self.ror_values[1:] if self.ror_values else [0]
        }

        events_col = [''] * len(self.times)
        for event_time, _, event_name in self.events:
            idx = min(range(len(self.times)), key=lambda i: abs(self.times[i] - event_time))
            events_col[idx] = event_name
        data['Event'] = events_col

        # Save prediction history
        if self.fc_prediction_history:
            pred_str = []
            for pred_time, pred_value, confidence in self.fc_prediction_history:
                pred_min = int(pred_time // 60)
                pred_sec = int(pred_time % 60)
                pred_val_min = int(pred_value // 60)
                pred_val_sec = int(pred_value % 60)
                pred_str.append(f"{pred_min:02d}:{pred_sec:02d}->{pred_val_min:02d}:{pred_val_sec:02d}({confidence:.2f})")
            data['Predictions'] = [','.join(pred_str)] * len(self.times)

        df = pd.DataFrame(data)
        df.to_csv(csv_file, index=False, encoding='utf-8')

        # Ensure prediction texts are visible before saving
        if self.main_prediction_text:
            self.main_prediction_text.set_visible(True)
        if self.detailed_prediction_text:
            self.detailed_prediction_text.set_visible(True)

        self.fig.savefig(png_file, dpi=150, bbox_inches='tight')

        print("\n" + "=" * 60)
        print("DATA SAVED:")
        print(f"CSV file: {csv_file}")
        print(f"Chart image: {png_file}")
        print("=" * 60)

        return csv_file, png_file

    def show_summary(self):
        if len(self.times) < 2:
            print("No roast data available")
            return

        print("\n" + "=" * 70)
        print(f"                ROAST SUMMARY: {self.bean_name}")
        print("=" * 70)

        total_time = self.times[-1]
        minutes = int(total_time // 60)
        seconds = int(total_time % 60)

        print(f"Total roast time: {minutes}m{seconds}s ({total_time:.1f}s)")
        print(f"Final temperature: {self.temps[-1]:.1f}C")
        print(f"Target 1st crack: {self.target_fc_temp}C")
        print(f"Number of data points: {len(self.temps)}")

        if self.fc_prediction_history:
            print(f"\nPREDICTION HISTORY:")
            # Find actual first crack time
            actual_fc_time = None
            for event_time, _, event_name in self.events:
                if "1st Crack" in event_name or "FC" in event_name:
                    actual_fc_time = event_time
                    break

            if actual_fc_time:
                actual_min = int(actual_fc_time // 60)
                actual_sec = int(actual_fc_time % 60)
                print(f"   Actual 1st Crack: {actual_min:02d}:{actual_sec:02d}")

            # Show last 3 predictions
            for i, (pred_time, pred_value, confidence) in enumerate(self.fc_prediction_history[-3:]):
                pred_min = int(pred_time // 60)
                pred_sec = int(pred_time % 60)
                pred_val_min = int(pred_value // 60)
                pred_val_sec = int(pred_value % 60)

                # Confidence text
                if confidence > 0.7:
                    conf_text = "HIGH"
                elif confidence > 0.5:
                    conf_text = "MED"
                else:
                    conf_text = "LOW"

                error_info = ""
                if actual_fc_time:
                    error = abs(pred_value - actual_fc_time)
                    error_min = int(error // 60)
                    error_sec = int(error % 60)
                    error_info = f", error: {error_min}m{error_sec}s"

                print(f"   [{conf_text}] At {pred_min:02d}:{pred_sec:02d}: Predicted {pred_val_min:02d}:{pred_val_sec:02d}"
                      f"{error_info}, confidence: {confidence*100:.0f}%")

        if self.events:
            print(f"\nROASTING EVENTS:")
            for event_time, event_temp, event_name in self.events:
                event_min = int(event_time // 60)
                event_sec = int(event_time % 60)
                print(f"   - {event_name:20} at {event_min:2d}:{event_sec:02d} - {event_temp:.1f}C")

        print("=" * 70)

# ============================================
# Test data (fixed - more realistic)
# ============================================

def get_test_data():
    return [
        (0, 170, "Charge"),
        (15, 145, ""),
        (30, 138, ""),
        (45, 140, ""),
        (60, 143, ""),
        (75, 147, ""),
        (90, 152, ""),
        (105, 157, ""),
        (120, 162, ""),
        (135, 167, ""),
        (150, 171, ""),
        (165, 175, ""),
        (180, 178, "Yellow"),
        (195, 182, ""),
        (210, 186, ""),
        (225, 190, ""),
        (240, 193, ""),
        (255, 196, ""),
        (270, 198, ""),
        (285, 200, ""),
        (300, 202, ""),
        (315, 204, ""),
        (330, 206, ""),
        (345, 207.5, ""),
        (360, 209, ""),
        (375, 210.5, ""),
        (390, 212, ""),
        (405, 213.5, ""),
        (420, 215, ""),
        (435, 216, ""),
        (450, 217, ""),
        (465, 218, ""),
        (480, 218.5, ""),
        (495, 219, ""),
        (510, 219.5, "1st Crack Start"),
        (525, 220, ""),
        (540, 220.5, ""),
        (555, 221, ""),
        (570, 221.5, ""),
        (585, 222, ""),
        (600, 222.5, ""),
        (615, 223, ""),
        (630, 223.5, ""),
        (645, 224, ""),
        (660, 224.5, ""),
        (675, 225, ""),
        (690, 225.3, ""),
        (705, 225.5, ""),
        (720, 225.8, "Drop"),
    ]

# ============================================
# Test mode (simplified)
# ============================================

def test_mode():
    print("\nTEST MODE WITH 1ST CRACK PREDICTION")
    print("Target 1st Crack = 200C | Recording interval = 15 seconds")
    print("-" * 70)
    print("PREDICTION DISPLAY FEATURES:")
    print("  - Top-right box: Predicted time and confidence")
    print("  - Top-left box: Current status details")
    print("  - X-axis marker: Shows predicted time")
    print("  - Bottom info: Complete prediction details")
    print("-" * 70)

    roaster = FirstCrackLogger("Ethiopia Light Roast", 15, 200.0)

    test_data = get_test_data()

    print("\nStarting simulation...")
    print("Prediction will start when temperature > 150C")
    print("-" * 70)

    for idx, (time_offset, temp, event) in enumerate(test_data):
        time.sleep(0.05)

        if event:
            roaster.add_temperature(temp, event)
            print(f"\n{'='*40}")
            print(f"EVENT at {time_offset//60:02d}:{time_offset%60:02d}: {event}")
            print(f"{'='*40}")
        else:
            roaster.add_temperature(temp)

        # Show prediction info at key checkpoints
        if time_offset in [180, 210, 240, 270, 300, 330, 360, 390, 420, 450, 480]:
            if roaster.fc_prediction_history:
                last_pred = roaster.fc_prediction_history[-1]
                pred_time, pred_value, confidence = last_pred
                pred_min = int(pred_value // 60)
                pred_sec = int(pred_value % 60)

    print("\n" + "=" * 70)
    print("SIMULATION COMPLETE")
    print("=" * 70)

    roaster.show_summary()

    # Auto-save
    print("\nAuto-saving results...")
    csv_file, png_file = roaster.save_data()

    print("\nPress Enter to view the chart...")
    input()

    plt.ioff()
    plt.show()

def interactive_mode():
    print("\nINTERACTIVE ROASTING MODE")
    print("-" * 70)

    bean_name = input("Bean name: ").strip() or "My Coffee"

    # Set target 1st crack temperature
    while True:
        fc_temp_input = input("Target 1st crack temperature (C, 195-210): ").strip()
        if not fc_temp_input:
            target_fc_temp = 200.0
            break
        try:
            target_fc_temp = float(fc_temp_input)
            if 150 <= target_fc_temp <= 250:
                break
            else:
                print("Please enter a value between 150-250C")
        except:
            print("Please enter a valid number")

    # Set recording interval
    interval_input = input("Recording interval (seconds, 5-30): ").strip()
    try:
        interval = float(interval_input) if interval_input else 15.0
        interval = max(5, min(30, interval))
    except:
        print("Using default 15 seconds")
        interval = 15.0

    roaster = FirstCrackLogger(bean_name, interval, target_fc_temp)

    print(f"\n{'='*70}")
    print(f"TARGET: {target_fc_temp}C for 1st crack")
    print(f"RECORDING INTERVAL: {interval} seconds")
    print(f"PREDICTION: Will start when temperature > 150C")
    print(f"{'='*70}")

    print("\nAVAILABLE COMMANDS:")
    print("  [temperature]  - Record temperature (e.g., '180' for 180C)")
    print("  y / yellow     - Mark yellow point")
    print("  f / fc         - Mark 1st crack start")
    print("  e / end        - Mark 1st crack end")
    print("  d / drop       - Mark drop (end of roast)")
    print("  p              - Toggle prediction display on/off")
    print("  s              - Save data to files")
    print("  q              - Quit program")
    print("  h              - Show help")
    print("-" * 70)

    print("\nStart recording! Enter first temperature reading...")

    try:
        while True:
            user_input = input("\nTemperature/Command: ").strip().lower()

            if user_input == 'q':
                print("Exiting...")
                break

            elif user_input == 's':
                roaster.save_data()
                continue

            elif user_input in ['y', 'yellow']:
                roaster.add_event('Yellow Point')
                continue

            elif user_input in ['f', 'fc']:
                roaster.add_event('1st Crack Start')
                continue

            elif user_input in ['e', 'end']:
                roaster.add_event('1st Crack End')
                continue

            elif user_input in ['d', 'drop']:
                roaster.add_event('Drop')
                continue

            elif user_input == 'p':
                roaster.prediction_enabled = not roaster.prediction_enabled
                status = "ON" if roaster.prediction_enabled else "OFF"
                print(f"Prediction display {status}")
                if not roaster.prediction_enabled:
                    roaster.main_prediction_text.set_visible(False)
                    roaster.detailed_prediction_text.set_visible(False)
                    roaster.clear_prediction_texts()
                    roaster.prediction_info_text.set_text("Prediction display disabled")
                    roaster.fig.canvas.draw()
                continue

            elif user_input == 'h':
                print("\nHELP:")
                print("  Prediction starts automatically when temperature > 150C")
                print("  Displays predicted 1st crack time in multiple locations")
                print("  Confidence levels: [H] = High (>70%), [M] = Medium (50-70%), [L] = Low (<50%)")
                continue

            try:
                temp = float(user_input)

                if temp < 0 or temp > 300:
                    print("Temperature should be between 0-300C")
                    continue

                roaster.add_temperature(temp)

            except ValueError:
                print(f"Invalid input: '{user_input}'. Enter a temperature or command.")
                continue

    except KeyboardInterrupt:
        print("\nRecording stopped by user")

    finally:
        print("\n" + "=" * 70)
        roaster.show_summary()

        if len(roaster.times) >= 2:
            save = input("\nSave roast data? (y/n): ").strip().lower()
            if save == 'y':
                roaster.save_data()

        print("\nRoast complete!")
        plt.ioff()
        plt.show()

def main():
    print("\n" + "=" * 70)
    print("        COFFEE ROASTING LOGGER - 1ST CRACK PREDICTION")
    print("=" * 70)

    print("\nSELECT OPERATION MODE:")
    print("1. Test Mode (See prediction display with sample data)")
    print("2. Interactive Mode (Record your own roast)")

    while True:
        choice = input("\nYour choice (1/2): ").strip()

        if choice == '1':
            test_mode()
            break
        elif choice == '2':
            interactive_mode()
            break
        else:
            print("Please enter 1 for Test Mode or 2 for Interactive Mode")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nError occurred: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")
