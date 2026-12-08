"""
Mo phong tung buoc thuat toan ppg_nlms_step() tren STM32 (dsp_nlms.c)
va ve 5 subplot giai thich truc quan de thuyet trinh.

Cach chay:
  python python/visualize_pipeline_step_by_step.py
  python python/visualize_pipeline_step_by_step.py --csv data/mine/KhiemHungMinh/ppg_manh_lan2_Hung.csv
  python python/visualize_pipeline_step_by_step.py --csv data/mine/KhiemHungMinh/ppg_dungyen_lan2_Hung_clean.csv --start 15 --duration 18
"""

import argparse
from pathlib import Path

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ============================================================================
# Hang so khop 100% voi firmware/ppg_f407/Core/Inc/dsp_nlms.h & Src/dsp_nlms.c
# ============================================================================
NLMS_FS = 100.0
NLMS_TAPS = 32
NLMS_K = 3
NLMS_W_LEN = NLMS_TAPS * NLMS_K
NLMS_MU = 0.02
NLMS_EPS_REL = 1.0
NLMS_ACC_VAR_FLOOR = 0.005
NLMS_PW_FLOOR = 1.0
NLMS_LEAK = 0.9995
EMA_ALPHA = 0.005

# He so butter(2, [0.5, 5.0], btype='bandpass', fs=100.0, output='sos')
BIQUAD_B = (
    (0.01658193, 0.03316386, 0.01658193),
    (1.00000000, -2.00000000, 1.00000000),
)
BIQUAD_A = (
    (-1.62885077, 0.69946348),
    (-1.95738904, 0.95853169),
)


class BiquadBP:
    """Mo phong chinh xac struct BiquadBP va ham biquad_bp_step() trong dsp_nlms.c."""

    def __init__(self):
        self.z1 = [0.0, 0.0]
        self.z2 = [0.0, 0.0]

    def step(self, x: float) -> float:
        y = float(x)
        for s in range(2):
            b0, b1, b2 = BIQUAD_B[s]
            a1, a2 = BIQUAD_A[s]
            w = y - a1 * self.z1[s] - a2 * self.z2[s]
            y = b0 * w + b1 * self.z1[s] + b2 * self.z2[s]
            self.z2[s] = self.z1[s]
            self.z1[s] = w
        return y


def simulate_stm32_pipeline(ir_raw: np.ndarray, ax: np.ndarray, ay: np.ndarray, az: np.ndarray):
    """
    Chay mo phong chinh xac tung mau (sample-by-sample) giong ppg_nlms_step() tren STM32.
    Tra ve dict chua day du cac tin hieu trung gian cho 5 buoc.
    """
    n = len(ir_raw)

    bp_ppg = BiquadBP()
    bp_acc = [BiquadBP() for _ in range(NLMS_K)]

    ppg_dc = 0.0
    acc_var = np.full(NLMS_K, NLMS_ACC_VAR_FLOOR, dtype=np.float64)
    buf = np.zeros((NLMS_K, NLMS_TAPS), dtype=np.float64)
    w = np.zeros(NLMS_W_LEN, dtype=np.float64)
    pw_avg = NLMS_PW_FLOOR

    # Mang luu lai tin hieu trung gian qua tung mau
    out_ppg_dc = np.zeros(n, dtype=np.float64)
    out_ppg_no_dc = np.zeros(n, dtype=np.float64)
    out_d = np.zeros(n, dtype=np.float64)
    out_acc_bp = np.zeros((n, NLMS_K), dtype=np.float64)
    out_acc_bp_mag = np.zeros(n, dtype=np.float64)
    out_y = np.zeros(n, dtype=np.float64)
    out_e = np.zeros(n, dtype=np.float64)

    for i in range(n):
        ir_i = float(ir_raw[i])

        # 1. Khu DC cham bang EMA de tranh soc khi bat dau do
        if ppg_dc == 0.0:
            ppg_dc = ir_i
        ppg_dc = (1.0 - EMA_ALPHA) * ppg_dc + EMA_ALPHA * ir_i
        no_dc = ir_i - ppg_dc
        d = bp_ppg.step(no_dc)

        # 2. Loc thong dai gia toc 3 truc (loai trong luc 1g) va chuan hoa tung truc
        raw_acc = (
            float(ax[i]) / 8192.0,
            float(ay[i]) / 8192.0,
            float(az[i]) / 8192.0,
        )
        u = np.empty(NLMS_W_LEN, dtype=np.float64)
        pw = 0.0

        for k in range(NLMS_K):
            ak = bp_acc[k].step(raw_acc[k])
            out_acc_bp[i, k] = ak

            acc_var[k] = 0.995 * acc_var[k] + 0.005 * (ak * ak)
            ak_norm = ak / np.sqrt(acc_var[k] + NLMS_ACC_VAR_FLOOR)

            buf[k, 1:] = buf[k, :-1]
            buf[k, 0] = ak_norm

            start_idx = k * NLMS_TAPS
            u[start_idx : start_idx + NLMS_TAPS] = buf[k]
            pw += float(np.dot(buf[k], buf[k]))

        out_acc_bp_mag[i] = np.sqrt(
            out_acc_bp[i, 0] ** 2 + out_acc_bp[i, 1] ** 2 + out_acc_bp[i, 2] ** 2
        )

        # 3. Loc thich nghi Soft-NLMS
        pw_avg = 0.995 * pw_avg + 0.005 * pw
        y = float(np.dot(w, u))
        e = d - y

        step = NLMS_MU * e / (NLMS_EPS_REL * pw_avg + pw + NLMS_PW_FLOOR)
        w = NLMS_LEAK * w + step * u

        out_ppg_dc[i] = ppg_dc
        out_ppg_no_dc[i] = no_dc
        out_d[i] = d
        out_y[i] = y
        out_e[i] = e

    return {
        "ir_raw": ir_raw.astype(np.float64),
        "ppg_dc": out_ppg_dc,
        "ppg_no_dc": out_ppg_no_dc,
        "d": out_d,
        "acc_bp": out_acc_bp,
        "acc_bp_mag": out_acc_bp_mag,
        "y": out_y,
        "e": out_e,
    }


def choose_representative_window(res: dict, fs: float, duration_s: float = 18.0):
    """
    Tu dong chon doan duration_s giay tieu bieu (uu tien sau 10s khoi dong NLMS)
    co do troi nen DC hoac rung tay manh ro net nhat.
    """
    n = len(res["ir_raw"])
    win_len = min(int(round(duration_s * fs)), n)
    if n <= win_len:
        return 0, n

    min_start = int(10.0 * fs) if n > win_len + int(12.0 * fs) else 0
    max_start = n - win_len
    step = int(0.5 * fs)

    best_s = min_start
    best_score = -1.0

    # Chuan hoa do troi DC va bien do chuyen dong de cham diem
    dc_all = res["ppg_dc"][min_start:]
    acc_all = res["acc_bp_mag"][min_start:]
    dc_scale = np.ptp(dc_all) + 1e-6
    acc_scale = np.percentile(acc_all, 95) + 1e-6

    for s in range(min_start, max_start + 1, step):
        e_idx = s + win_len
        dc_seg = res["ppg_dc"][s:e_idx]
        acc_seg = res["acc_bp_mag"][s:e_idx]
        y_seg = res["y"][s:e_idx]
        d_seg = res["d"][s:e_idx]

        # Diem ket hop: co troi DC ro + co rung tay + NLMS hoat dong ro
        dc_score = np.ptp(dc_seg) / dc_scale
        acc_score = np.percentile(acc_seg, 90) / acc_scale
        # Uu tien doan co ca luc rung va luc tuong doi em (hoac co NLMS tru nhieu ro)
        nlms_ratio = np.sqrt(np.mean(y_seg**2)) / (np.sqrt(np.mean(d_seg**2)) + 1e-6)
        score = 0.45 * acc_score + 0.35 * dc_score + 0.20 * min(nlms_ratio, 1.5)
        if score > best_score:
            best_score = score
            best_s = s

    return best_s, best_s + win_len


def find_annotation_points_subplot1(t_seg: np.ndarray, ir_seg: np.ndarray, dc_seg: np.ndarray):
    """
    Tim 2 vi tri dep de dat mui ten chu thich tren Subplot 1:
    1) 'Rang cua nhip tim': mot dinh nho (local peak) tren ir_raw trong vung it nhieu nhat.
    2) 'Nen DC troi cham': mot diem nam tren duong ppg_dc o vung co do doc ro.
    """
    n = len(t_seg)
    diff = ir_seg - dc_seg

    # Tim dinh rang cua nhip tim o nua dau cua cua so (20% -> 45%)
    i1_lo, i1_hi = int(0.15 * n), int(0.45 * n)
    idx_pulse = i1_lo + int(np.argmax(diff[i1_lo:i1_hi]))

    # Tim diem tren duong DC o nua sau (55% -> 82%) de 2 mui ten khong chong cheo
    i2_lo, i2_hi = int(0.55 * n), int(0.82 * n)
    dc_grad = np.abs(np.gradient(dc_seg[i2_lo:i2_hi]))
    idx_dc = i2_lo + int(np.argmax(dc_grad))

    return idx_pulse, idx_dc


def plot_pipeline_figure(
    t: np.ndarray,
    res: dict,
    start_idx: int,
    end_idx: int,
    csv_name: str,
    out_path: Path,
    dpi: int = 200,
    show: bool = False,
):
    sl = slice(start_idx, end_idx)
    ts = t[sl]
    ir_s = res["ir_raw"][sl]
    dc_s = res["ppg_dc"][sl]
    nodc_s = res["ppg_no_dc"][sl]
    d_s = res["d"][sl]
    acc_mag_s = res["acc_bp_mag"][sl]
    y_s = res["y"][sl]
    e_s = res["e"][sl]

    # Tinh mot so chi so thong ke tren doan zoom de hien thi them
    rms_d = float(np.sqrt(np.mean(d_s**2)))
    rms_e = float(np.sqrt(np.mean(e_s**2)))
    rms_y = float(np.sqrt(np.mean(y_s**2)))
    energy_ratio = (np.sum(e_s**2) / (np.sum(d_s**2) + 1e-12)) * 100.0
    max_acc_g = float(np.max(acc_mag_s))

    # Cau hinh font ho tro tieng Viet tot tren Windows (DejaVu Sans / Arial / Segoe UI)
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    fig = plt.figure(figsize=(16.5, 13.5), facecolor="white")
    gs = gridspec.GridSpec(
        5,
        2,
        width_ratios=[3.65, 1.35],
        height_ratios=[1, 1, 1.08, 1, 1],
        hspace=0.45,
        wspace=0.18,
        left=0.065,
        right=0.985,
        top=0.915,
        bottom=0.055,
    )

    axes = [fig.add_subplot(gs[i, 0]) for i in range(5)]
    note_axes = [fig.add_subplot(gs[i, 1]) for i in range(5)]

    # Chia se truc X giua 5 subplot
    for i in range(4):
        axes[i].sharex(axes[4])
        plt.setp(axes[i].get_xticklabels(), visible=False)

    # Bang mau nhat quan
    c_blue = "#1f77b4"
    c_red = "#d62728"
    c_purple = "#6a3d9a"
    c_orange = "#e66101"
    c_teal = "#008080"
    c_green = "#1b9e77"
    c_gray = "#7f7f7f"

    # ------------------------------------------------------------------------
    # SUBPLOT 1: ir_raw vs ppg_dc (EMA)
    # ------------------------------------------------------------------------
    ax = axes[0]
    ax.plot(ts, ir_s, color=c_blue, lw=1.15, label="ir_raw (tín hiệu hồng ngoại thô)")
    ax.plot(ts, dc_s, color=c_red, lw=1.9, ls="--", label="st->ppg_dc (nền DC từ EMA, α = 0.005)")
    ax.set_title(
        "Bước 1: Ước lượng nền DC trôi chậm bằng EMA  |  Biến: ir_raw, st->ppg_dc",
        fontsize=11,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("ADC (counts)", fontsize=9.5)
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="upper right", fontsize=8.5, framealpha=0.92)

    # Mui ten chu thich: Rang cua nhip tim & Nen DC troi cham (luon nam gon trong khung)
    idx_pulse, idx_dc = find_annotation_points_subplot1(ts, ir_s, dc_s)
    y_min1, y_max1 = float(np.min(ir_s)), float(np.max(ir_s))
    y_span1 = max(y_max1 - y_min1, 1.0)
    ylim1_lo = y_min1 - 0.18 * y_span1
    ylim1_hi = y_max1 + 0.36 * y_span1
    ax.set_ylim(ylim1_lo, ylim1_hi)

    t_span = ts[-1] - ts[0]
    pulse_text_x = min(ts[idx_pulse] + 0.06 * t_span, ts[0] + 0.48 * t_span)
    pulse_text_y = y_max1 + 0.14 * y_span1
    ax.annotate(
        "Răng cưa nhịp tim\n(sóng AC biên độ nhỏ)",
        xy=(ts[idx_pulse], ir_s[idx_pulse]),
        xytext=(pulse_text_x, pulse_text_y),
        fontsize=8.6,
        fontweight="bold",
        color="#0b4f8a",
        va="center",
        bbox=dict(boxstyle="round,pad=0.3", fc="#eef6fc", ec=c_blue, lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#0b4f8a", lw=1.4, connectionstyle="arc3,rad=-0.12"),
    )

    dc_text_x = max(ts[idx_dc] - 0.22 * t_span, ts[0] + 0.42 * t_span)
    dc_text_y = (
        ylim1_lo + 0.14 * (ylim1_hi - ylim1_lo)
        if dc_s[idx_dc] > (y_min1 + 0.45 * y_span1)
        else y_max1 + 0.10 * y_span1
    )
    ax.annotate(
        "Nền DC trôi chậm\n(EMA bám theo độ dốc)",
        xy=(ts[idx_dc], dc_s[idx_dc]),
        xytext=(dc_text_x, dc_text_y),
        fontsize=8.6,
        fontweight="bold",
        color="#9e1b1b",
        va="center",
        bbox=dict(boxstyle="round,pad=0.3", fc="#fdeeee", ec=c_red, lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#9e1b1b", lw=1.4, connectionstyle="arc3,rad=0.14"),
    )

    # ------------------------------------------------------------------------
    # SUBPLOT 2: ir_raw - ppg_dc
    # ------------------------------------------------------------------------
    ax = axes[1]
    ax.axhline(0.0, color="#444444", lw=0.9, ls="--", alpha=0.6)
    ax.plot(ts, nodc_s, color=c_purple, lw=1.15, label="ir_raw - st->ppg_dc")
    ax.set_title(
        "Bước 2: Lột bỏ con dốc DC về quanh mức 0  |  Biểu thức: ir_raw - st->ppg_dc",
        fontsize=11,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("Biên độ AC thô", fontsize=9.5)
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="upper right", fontsize=8.5, framealpha=0.92)

    # ------------------------------------------------------------------------
    # SUBPLOT 3: d[n] sau Biquad 0.5-5 Hz + Gia toc sau Biquad (loai 1g)
    # ------------------------------------------------------------------------
    ax = axes[2]
    ax.axhline(0.0, color="#444444", lw=0.8, ls="--", alpha=0.5)
    l1 = ax.plot(ts, d_s, color=c_blue, lw=1.2, label="d[n] = biquad_bp_step(&st->bp_ppg, ...)  [0.5–5 Hz]")
    ax.set_title(
        "Bước 3: Lọc thông dải Biquad SOS (0.5–5.0 Hz) cho PPG & Gia tốc  |  Biến: d, ak (bp_acc[0..2])",
        fontsize=11,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("PPG d[n]", fontsize=9.5, color=c_blue)
    ax.tick_params(axis="y", labelcolor=c_blue)
    ax.grid(True, alpha=0.3, ls=":")

    # Truc phu ben phai: do lon gia toc sau loc thong dai (da loai trong luc 1g)
    ax_acc = ax.twinx()
    l2 = ax_acc.fill_between(
        ts,
        0.0,
        acc_mag_s,
        color=c_orange,
        alpha=0.22,
        label="‖a_bp[n]‖ (gia tốc 3 trục sau Biquad, đã loại 1g)",
    )
    ax_acc.plot(ts, acc_mag_s, color=c_orange, lw=0.95, alpha=0.85)
    ax_acc.set_ylabel("Gia tốc ‖a_bp‖ (g)", fontsize=9.5, color=c_orange)
    ax_acc.tick_params(axis="y", labelcolor=c_orange)
    ax_acc.set_ylim(0.0, max(max_acc_g * 1.45, 0.25))

    # Ghep legend cua 2 truc
    handles = [l1[0], l2]
    labels = [h.get_label() for h in handles]
    ax.legend(handles, labels, loc="upper right", fontsize=8.3, framealpha=0.92)

    # Chu thich tren Subplot 3 chi ro song tim + nhieu chuyen dong (nam gon trong khung)
    idx_peak_acc = int(np.argmax(acc_mag_s))
    y_min3, y_max3 = float(np.min(d_s)), float(np.max(d_s))
    y_span3 = max(y_max3 - y_min3, 1.0)
    ylim3_lo = y_min3 - 0.16 * y_span3
    ylim3_hi = y_max3 + 0.36 * y_span3
    ax.set_ylim(ylim3_lo, ylim3_hi)
    acc_text_x = (
        max(ts[idx_peak_acc] - 0.25 * t_span, ts[0] + 0.04 * t_span)
        if idx_peak_acc > len(ts) * 0.45
        else min(ts[idx_peak_acc] + 0.06 * t_span, ts[0] + 0.50 * t_span)
    )
    ax.annotate(
        f"Sóng tim + nhiễu chuyển động\n(đỉnh rung tay ≈ {acc_mag_s[idx_peak_acc]:.2f} g)",
        xy=(ts[idx_peak_acc], d_s[idx_peak_acc]),
        xytext=(acc_text_x, y_max3 + 0.15 * y_span3),
        fontsize=8.5,
        fontweight="bold",
        color="#a63603",
        va="center",
        bbox=dict(boxstyle="round,pad=0.28", fc="#fff4eb", ec=c_orange, lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#a63603", lw=1.3, connectionstyle="arc3,rad=0.12"),
    )

    # ------------------------------------------------------------------------
    # SUBPLOT 4: Ban sao nhieu y[n] = w^T * u[n]
    # ------------------------------------------------------------------------
    ax = axes[3]
    ax.axhline(0.0, color="#444444", lw=0.8, ls="--", alpha=0.5)
    ax.plot(ts, y_s, color=c_teal, lw=1.2, label="y[n] = Σ w[i] · u[i]  (3 trục × 32 taps = 96 trọng số)")
    ax.fill_between(ts, 0.0, y_s, color=c_teal, alpha=0.14)
    ax.set_title(
        "Bước 4: Ước lượng bản sao nhiễu chuyển động (Soft-NLMS)  |  Biến: y = st->w · u",
        fontsize=11,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("Nhiễu ước lượng y[n]", fontsize=9.5)
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="upper right", fontsize=8.5, framealpha=0.92)

    # ------------------------------------------------------------------------
    # SUBPLOT 5: Tin hieu dau ra sach e[n] = d[n] - y[n] so sanh mo voi d[n]
    # ------------------------------------------------------------------------
    ax = axes[4]
    ax.axhline(0.0, color="#444444", lw=0.8, ls="--", alpha=0.5)
    ax.plot(ts, d_s, color=c_gray, lw=1.0, alpha=0.38, label="d[n] trước lọc NLMS (mờ để đối chiếu)")
    ax.plot(ts, e_s, color=c_green, lw=1.35, label="e[n] = d[n] - y[n] (tín hiệu PPG sạch đầu ra)")
    ax.set_title(
        "Bước 5: Trừ nhiễu thích nghi để thu tín hiệu PPG sạch  |  Biến: e = d - y",
        fontsize=11,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("PPG sạch e[n]", fontsize=9.5)
    ax.set_xlabel("Thời gian (giây)", fontsize=10, fontweight="bold")
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="upper right", fontsize=8.5, framealpha=0.92)
    ax.set_xlim(ts[0], ts[-1])

    # ------------------------------------------------------------------------
    # COT BEN PHAI: 5 Hop text tom tat y nghia vat ly bang tieng Viet
    # ------------------------------------------------------------------------
    explanations = [
        (
            "Ý nghĩa vật lý — Bước 1",
            c_blue,
            "#f0f6fb",
            "• Tín hiệu quang IR gốc gồm nền DC rất lớn\n"
            "  (~10⁵) do mô, xương, máu tĩnh mạch hấp thụ,\n"
            "  cộng thêm sóng mạch tim AC rất nhỏ.\n"
            "• Bộ lọc EMA (α = 0.005) bám theo độ trôi\n"
            "  chậm của nền DC (do hô hấp, lực ép tay)\n"
            "  mà không bị sốc khởi động.",
        ),
        (
            "Ý nghĩa vật lý — Bước 2",
            c_purple,
            "#f6f2fa",
            "• Phép trừ (ir_raw - ppg_dc) lột bỏ hoàn toàn\n"
            "  con dốc DC, kéo tín hiệu về dao động quanh 0.\n"
            "• Giúp tránh tràn/lệch biên độ khi đưa vào\n"
            "  bộ lọc IIR Biquad kế tiếp.\n"
            "• Lúc này tín hiệu vẫn còn nhiễu cao tần và\n"
            "  nhiễu chuyển động tần số thấp.",
        ),
        (
            "Ý nghĩa vật lý — Bước 3",
            c_orange,
            "#fff6ef",
            "• Biquad SOS (0.5–5.0 Hz ≡ 30–300 bpm):\n"
            "  giữ lại dải tần sinh lý của nhịp tim, cắt bỏ\n"
            "  trôi nền <0.5 Hz và nhiễu điện/cao tần >5 Hz.\n"
            "• Cùng bộ lọc đó áp cho gia tốc 3 trục giúp\n"
            "  loại bỏ trọng lực 1g tĩnh, chỉ giữ lại\n"
            "  thành phần rung động (cùng băng tần tim).",
        ),
        (
            "Ý nghĩa vật lý — Bước 4",
            c_teal,
            "#eef9f9",
            "• Bộ lọc thích nghi Soft-NLMS (32 taps/trục,\n"
            "  μ = 0.02, ε_rel = 1.0) học hàm truyền giữa\n"
            "  gia tốc u[n] và nhiễu quang học trên PPG.\n"
            "• Kết quả y[n] = wᵀ·u[n] là 'bản sao' phần\n"
            "  nhiễu do chuyển động tay gây ra.\n"
            f"• RMS(y) = {rms_y:.1f}  |  Đỉnh rung = {max_acc_g:.2f} g.",
        ),
        (
            "Ý nghĩa vật lý — Bước 5",
            c_green,
            "#eefaf5",
            "• Lấy d[n] - y[n] để triệt tiêu phần nhiễu\n"
            "  tương quan với gia tốc, giữ lại sóng mạch\n"
            "  tim không tương quan với chuyển động tay.\n"
            "• Chuẩn hóa mềm (ε_rel·pw_avg) giúp hệ số\n"
            "  không bị vọt khi tay đang đứng yên.\n"
            f"• Năng lượng e²/d² = {energy_ratio:.1f}%  (RMS: {rms_d:.1f} → {rms_e:.1f}).",
        ),
    ]

    for ax_n, (header, border_col, bg_col, body) in zip(note_axes, explanations):
        ax_n.axis("off")
        ax_n.text(
            0.0,
            0.5,
            f"{header}\n{body}",
            transform=ax_n.transAxes,
            va="center",
            ha="left",
            fontsize=8.7,
            linespacing=1.38,
            color="#1f2933",
            bbox=dict(
                boxstyle="round,pad=0.65,rounding_size=0.06",
                facecolor=bg_col,
                edgecolor=border_col,
                linewidth=1.4,
            ),
        )

    fig.suptitle(
        f"Mô phỏng từng bước pipeline xử lý PPG-NLMS trên STM32 (dsp_nlms.c)\n"
        f"Dữ liệu: {csv_name}  |  Đoạn: {ts[0]:.1f}–{ts[-1]:.1f} s  |  "
        f"fs = 100 Hz, EMA α = 0.005, Biquad 0.5–5.0 Hz, Soft-NLMS (32 taps, μ = 0.02, ε_rel = 1.0)",
        fontsize=12.5,
        fontweight="bold",
        color="#102030",
        y=0.975,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi)
    print(f"Da luu hinh (DPI={dpi}): {out_path}")
    if show:
        plt.show()
    plt.close(fig)


def resolve_default_csv(repo_root: Path) -> Path:
    candidates = [
        repo_root / "data" / "mine" / "KhiemHungMinh" / "ppg_manh_lan2_Hung.csv",
        repo_root / "data" / "mine" / "KhiemHungMinh" / "ppg_dungyen_lan2_Hung_clean.csv",
    ]
    for p in candidates:
        if p.exists():
            return p
    # Fallback: tim bat ky file csv nao trong data/mine
    found = sorted((repo_root / "data" / "mine").rglob("*.csv"))
    if found:
        return found[0]
    raise FileNotFoundError("Khong tim thay file CSV nao trong data/mine/")


def main():
    repo_root = Path(__file__).resolve().parent.parent

    ap = argparse.ArgumentParser(
        description="Mo phong tung buoc ppg_nlms_step() cua STM32 va xuat do thi 5 subplot."
    )
    ap.add_argument(
        "--csv",
        type=str,
        default=None,
        help="Duong dan file CSV trong data/mine/ (mac dinh: ppg_manh_lan2_Hung.csv)",
    )
    ap.add_argument(
        "--start",
        type=float,
        default=None,
        help="Thoi diem bat dau doan zoom (giay). Bo trong de tu dong chon doan tieu bieu.",
    )
    ap.add_argument(
        "--duration",
        type=float,
        default=18.0,
        help="Do dai doan zoom (giay, mac dinh 18.0 s, nam trong khoang 15-20 s).",
    )
    ap.add_argument(
        "--out",
        type=str,
        default=None,
        help="Duong dan file PNG xuat ra (mac dinh: report/pipeline_step_by_step_<ten_file>.png).",
    )
    ap.add_argument("--dpi", type=int, default=200, help="Do phan giai PNG (mac dinh: 200 DPI).")
    ap.add_argument("--show", action="store_true", help="Hien thi cua so Matplotlib sau khi luu.")
    args = ap.parse_args()

    if args.csv is None:
        csv_path = resolve_default_csv(repo_root)
    else:
        csv_path = Path(args.csv)
        if not csv_path.is_absolute() and not csv_path.exists():
            alt = repo_root / args.csv
            if alt.exists():
                csv_path = alt

    if not csv_path.exists():
        raise SystemExit(f"Khong tim thay file CSV: {csv_path}")

    df = pd.read_csv(csv_path)
    required_cols = {"ir", "ax", "ay", "az"}
    if not required_cols <= set(df.columns):
        raise SystemExit(f"File CSV thieu cot bat buoc {required_cols}. Cac cot hien co: {list(df.columns)}")

    ir_raw = df["ir"].to_numpy(dtype=np.float64)
    ax = df["ax"].to_numpy(dtype=np.float64)
    ay = df["ay"].to_numpy(dtype=np.float64)
    az = df["az"].to_numpy(dtype=np.float64)
    t = df["t_s"].to_numpy(dtype=np.float64) if "t_s" in df.columns else np.arange(len(ir_raw)) / NLMS_FS

    print(f"Dang mo phong STM32 ppg_nlms_step() tren {csv_path.name} ({len(ir_raw)} mau, {len(ir_raw)/NLMS_FS:.1f} s)...")
    res = simulate_stm32_pipeline(ir_raw, ax, ay, az)

    if args.start is not None:
        start_idx = max(0, int(round(args.start * NLMS_FS)))
        end_idx = min(len(ir_raw), start_idx + int(round(args.duration * NLMS_FS)))
    else:
        start_idx, end_idx = choose_representative_window(res, NLMS_FS, args.duration)

    print(f"Doan hien thi: {t[start_idx]:.2f} s -> {t[end_idx - 1]:.2f} s ({(end_idx - start_idx)/NLMS_FS:.1f} s)")

    if args.out is not None:
        out_path = Path(args.out)
        if not out_path.is_absolute():
            out_path = repo_root / out_path
    else:
        out_path = repo_root / "report" / f"pipeline_step_by_step_{csv_path.stem}.png"

    plot_pipeline_figure(
        t=t,
        res=res,
        start_idx=start_idx,
        end_idx=end_idx,
        csv_name=csv_path.name,
        out_path=out_path,
        dpi=args.dpi,
        show=args.show,
    )


if __name__ == "__main__":
    main()
