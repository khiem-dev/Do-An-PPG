"""
Minh hoa truc quan cach bo loc thich nghi Soft-NLMS (3 truc x 32 taps = 96 trong so,
mu = 0.02, eps_rel = 1.0) tu hoc trong so de diet nhieu chuyen dong ("tim ao")
ma khong xoa mat nhip tim that.

Xuat 2 anh PNG (200 DPI) vao thu muc report/:
  1) report/nlms_1weight_intuition.png     : Mo phong truc giac 1 trong so w: 0 -> 100
  2) report/nlms_96weights_real_data.png   : Mo xe 96 trong so tren du lieu that (dsp_nlms.c)

Cach chay:
  python python/visualize_nlms_96_weights.py
  python python/visualize_nlms_96_weights.py --csv data/mine/KhiemHungMinh/ppg_manh_lan2_Hung.csv
"""

import argparse
from pathlib import Path

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ppg_utils import hr_fft

# ============================================================================
# Hang so khop 100% voi firmware/ppg_f407/Core/Inc/dsp_nlms.h & Src/dsp_nlms.c
# ============================================================================
NLMS_FS = 100.0
NLMS_TAPS = 32
NLMS_K = 3
NLMS_W_LEN = NLMS_TAPS * NLMS_K
NLMS_MU = 0.02
NLMS_EPS_REL = 1.0
EMA_ALPHA = 0.005

BIQUAD_B = (
    (0.01658193, 0.03316386, 0.01658193),
    (1.00000000, -2.00000000, 1.00000000),
)
BIQUAD_A = (
    (-1.62885077, 0.69946348),
    (-1.95738904, 0.95853169),
)


class BiquadBP:
    """Mo phong chinh xac struct BiquadBP va biquad_bp_step() trong dsp_nlms.c."""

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


def setup_vietnamese_fonts():
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False


# ============================================================================
# ANH 1: MO PHONG TRUC GIAC 1 TRONG SO w: 0 -> 100
# ============================================================================
def generate_figure1_1weight(out_path: Path, dpi: int = 200, show: bool = False):
    fs = 100.0
    dur = 15.0
    n = int(fs * dur)
    t = np.arange(n) / fs

    # Tin hieu gia lap theo dung thong so
    f_hr = 1.2       # 72 bpm
    f_acc = 2.1      # 126 bpm ("tim ao")
    w_true = 100.0

    s = 50.0 * np.sin(2.0 * np.pi * f_hr * t)
    u = 2.0 * np.sin(2.0 * np.pi * f_acc * t)
    v = w_true * u
    d = s + v

    # Chay Soft-NLMS 1 trong so khoi tao w = 0
    mu = NLMS_MU
    eps_rel = NLMS_EPS_REL
    w_val = 0.0
    pw_avg = 1.0

    w_hist = np.zeros(n)
    y_hist = np.zeros(n)
    e_hist = np.zeros(n)

    for i in range(n):
        ui = u[i]
        pw = ui * ui
        pw_avg = 0.995 * pw_avg + 0.005 * pw
        yi = w_val * ui
        ei = d[i] - yi
        step = mu * ei / (eps_rel * pw_avg + pw + 1e-6)
        w_val += step * ui

        w_hist[i] = w_val
        y_hist[i] = yi
        e_hist[i] = ei

    setup_vietnamese_fonts()
    fig = plt.figure(figsize=(16.5, 10.6), facecolor="white")
    gs = gridspec.GridSpec(
        3,
        2,
        width_ratios=[3.65, 1.38],
        hspace=0.38,
        wspace=0.14,
        left=0.065,
        right=0.985,
        top=0.895,
        bottom=0.065,
    )

    axes = [fig.add_subplot(gs[i, 0]) for i in range(3)]
    note_axes = [fig.add_subplot(gs[i, 1]) for i in range(3)]
    for i in range(2):
        axes[i].sharex(axes[2])
        plt.setp(axes[i].get_xticklabels(), visible=False)

    c_blue = "#1f77b4"
    c_red = "#d62728"
    c_orange = "#e66101"
    c_green = "#1b9e77"
    c_gray = "#7f7f7f"

    # --- Subplot 1: Qua trinh tu hoc w[n] ---
    ax = axes[0]
    ax.axhline(w_true, color=c_red, lw=1.7, ls="--", label="Hệ số bí mật w_true = 100")
    ax.plot(t, w_hist, color=c_blue, lw=2.0, label="Trọng số tự học w[n] (khởi tạo w[0] = 0)")
    ax.set_title(
        "1. Quá trình tự học của trọng số w[n]: leo từ 0 → tiệm cận w_true = 100",
        fontsize=11.2,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("Giá trị trọng số w[n]", fontsize=9.8)
    ax.set_ylim(-8, 132)
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="lower right", fontsize=8.8, framealpha=0.94)

    ax.annotate(
        "Giai đoạn tự học nhanh (0–4 s):\nSai số e[n] còn nhiều nhiễu 2.1 Hz\n→ bước cập nhật đẩy w tăng dần",
        xy=(1.4, w_hist[140]),
        xytext=(2.6, 28),
        fontsize=8.5,
        fontweight="bold",
        color="#0b4f8a",
        bbox=dict(boxstyle="round,pad=0.32", fc="#eef6fc", ec=c_blue, lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#0b4f8a", lw=1.35, connectionstyle="arc3,rad=-0.15"),
    )

    ax.annotate(
        "Dừng quanh 100, KHÔNG xóa nhịp tim:\nSóng tim 1.2 Hz lệch tần số với u[n] (2.1 Hz)\n→ trung bình tích s[n]·u[n] = 0 (không tương quan)",
        xy=(9.5, w_hist[950]),
        xytext=(5.8, 114),
        fontsize=8.5,
        fontweight="bold",
        color="#9e1b1b",
        va="center",
        bbox=dict(boxstyle="round,pad=0.32", fc="#fdeeee", ec=c_red, lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#9e1b1b", lw=1.35, connectionstyle="arc3,rad=0.12"),
    )

    # --- Subplot 2: Ban sao nhieu y[n] bam theo v[n] ---
    ax = axes[1]
    ax.axhline(0.0, color="#444444", lw=0.8, ls="--", alpha=0.5)
    ax.plot(t, v, color=c_gray, lw=1.4, alpha=0.45, label="Nhiễu chuyển động thật v[n] = 100·u[n] (biên độ 200)")
    ax.plot(t, y_hist, color=c_orange, lw=1.35, label="Bản sao nhiễu y[n] = w[n]·u[n] do NLMS ước lượng")
    ax.set_title(
        "2. Bản sao nhiễu y[n] = w[n]·u[n] bám sát theo nhiễu chuyển động thật v[n]",
        fontsize=11.2,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("Biên độ nhiễu", fontsize=9.8)
    ax.set_ylim(-255, 295)
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="upper right", fontsize=8.8, framealpha=0.94)

    ax.annotate(
        "Sau ~4 s, y[n] khớp gần như\nhoàn toàn với nhiễu thật v[n]",
        xy=(6.3, y_hist[630]),
        xytext=(6.9, 232),
        fontsize=8.5,
        fontweight="bold",
        color="#a63603",
        va="center",
        bbox=dict(boxstyle="round,pad=0.3", fc="#fff4eb", ec=c_orange, lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#a63603", lw=1.3, connectionstyle="arc3,rad=-0.12"),
    )

    # --- Subplot 3: Dau vao d[n] vs dau ra e[n] ---
    ax = axes[2]
    ax.axhline(0.0, color="#444444", lw=0.8, ls="--", alpha=0.5)
    ax.plot(t, d, color=c_gray, lw=1.1, alpha=0.38, label="Đầu vào d[n] = s[n] + v[n] (sóng tim bị nhiễu che lấp)")
    ax.plot(t, s, color="#1f77b4", lw=1.1, ls=":", alpha=0.75, label="Sóng tim thật s[n] (1.2 Hz = 72 bpm, biên độ 50)")
    ax.plot(t, e_hist, color=c_green, lw=1.55, label="Đầu ra sạch e[n] = d[n] - y[n]")
    ax.set_title(
        "3. Đầu vào d[n] (bị nhiễu che lấp) so với đầu ra e[n] = d[n] - y[n] (lộ dần sóng tim sạch)",
        fontsize=11.2,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("Biên độ PPG", fontsize=9.8)
    ax.set_xlabel("Thời gian (giây)", fontsize=10, fontweight="bold")
    ax.set_ylim(-285, 315)
    ax.set_xlim(0, dur)
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="upper right", fontsize=8.5, framealpha=0.94)

    ax.annotate(
        "Sóng tim sạch biên độ 50\nlộ rõ sau ~4 s hội tụ!",
        xy=(10.2, e_hist[1020]),
        xytext=(10.7, -205),
        fontsize=8.6,
        fontweight="bold",
        color="#0f6b4f",
        va="center",
        bbox=dict(boxstyle="round,pad=0.3", fc="#eefaf5", ec=c_green, lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#0f6b4f", lw=1.35, connectionstyle="arc3,rad=0.15"),
    )

    # --- Cot ben phai: 3 hop giai thich tieng Viet ---
    notes = [
        (
            "Trực giác toán học — Vì sao dừng ở 100?",
            c_blue,
            "#f0f6fb",
            "• Quy tắc cập nhật: Δw tỷ lệ với e[n]·u[n].\n"
            "• Khi w < 100: trong e[n] còn phần dư\n"
            "  (100 - w)·u[n] cùng pha với u[n] nên\n"
            "  e[n]·u[n] > 0 → đẩy w tăng lên 100.\n"
            "• Khi w ≈ 100: chỉ còn s[n]·u[n]. Vì tim\n"
            "  (1.2 Hz) và tay (2.1 Hz) khác tần số,\n"
            "  tích trung bình = 0 → w chỉ rung nhẹ\n"
            "  quanh 100, KHÔNG phá sóng tim thật.",
        ),
        (
            "Ý nghĩa của bản sao nhiễu y[n]",
            c_orange,
            "#fff6ef",
            "• Bộ lọc không cần biết trước hệ số 100;\n"
            "  nó tự dò biên độ nhiễu dựa trên tín hiệu\n"
            "  tham chiếu gia tốc u[n].\n"
            "• Khi w[n] hội tụ, y[n] = w[n]·u[n] trở\n"
            "  thành bản sao gần như y hệt nhiễu thật\n"
            "  v[n] về cả biên độ lẫn pha.",
        ),
        (
            "Kết quả tách sóng tim sạch e[n]",
            c_green,
            "#eefaf5",
            "• Ban đầu (0–2 s): nhiễu ±200 lớn gấp 4\n"
            "  lần sóng tim (±50), mắt thường không\n"
            "  nhìn thấy nhịp 72 bpm trong d[n].\n"
            "• Sau ~4 s: phép trừ e[n] = d[n] - y[n]\n"
            "  triệt tiêu gần hết 'tim ảo' 2.1 Hz,\n"
            "  trả lại sóng tim thật 1.2 Hz (72 bpm)\n"
            "  trùng khớp đường chấm xanh dương.",
        ),
    ]

    for ax_n, (header, border_col, bg_col, body) in zip(note_axes, notes):
        ax_n.axis("off")
        ax_n.text(
            0.0,
            0.5,
            f"{header}\n{body}",
            transform=ax_n.transAxes,
            va="center",
            ha="left",
            fontsize=8.9,
            linespacing=1.42,
            color="#1f2933",
            bbox=dict(
                boxstyle="round,pad=0.68,rounding_size=0.06",
                facecolor=bg_col,
                edgecolor=border_col,
                linewidth=1.4,
            ),
        )

    fig.suptitle(
        "Trực giác hoạt động của NLMS 1 trọng số (w: 0 → 100) — Diệt nhiễu chuyển động mà giữ nguyên nhịp tim thật\n"
        "Giả lập 100 Hz (15 s): Sóng tim thật s[n] = 50·sin(2π·1.2t) [72 bpm]  |  Gia tốc u[n] = 2·sin(2π·2.1t)  |  "
        "Nhiễu v[n] = 100·u[n]  |  μ = 0.02, ε_rel = 1.0",
        fontsize=12.0,
        fontweight="bold",
        color="#102030",
        y=0.965,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi)
    print(f"Da luu Anh 1 (DPI={dpi}): {out_path}")
    if show:
        plt.show()
    plt.close(fig)


# ============================================================================
# ANH 2: MO XE 96 TRONG SO TREN DU LIEU THAT (dsp_nlms.c)
# ============================================================================
def run_stm32_nlms(
    ir_raw: np.ndarray,
    ax_raw: np.ndarray,
    ay_raw: np.ndarray,
    az_raw: np.ndarray,
    eps_rel: float = NLMS_EPS_REL,
):
    """Chay chinh xac ppg_nlms_step() tu dsp_nlms.c voi tham so eps_rel tuy chon."""
    n = len(ir_raw)

    bp_ppg = BiquadBP()
    bp_acc = [BiquadBP() for _ in range(NLMS_K)]

    ppg_dc = 0.0
    acc_var = np.ones(NLMS_K, dtype=np.float64)
    buf = np.zeros((NLMS_K, NLMS_TAPS), dtype=np.float64)
    w = np.zeros(NLMS_W_LEN, dtype=np.float64)
    pw_avg = 1.0

    out_d = np.zeros(n)
    out_y = np.zeros(n)
    out_e = np.zeros(n)
    out_acc_bp = np.zeros((n, NLMS_K))
    out_acc_norm = np.zeros((n, NLMS_K))
    out_w_norm = np.zeros(n)
    out_w_hist = np.zeros((n, NLMS_W_LEN))

    for i in range(n):
        ir_i = float(ir_raw[i])

        # 1. EMA DC + Biquad PPG
        if ppg_dc == 0.0:
            ppg_dc = ir_i
        ppg_dc = (1.0 - EMA_ALPHA) * ppg_dc + EMA_ALPHA * ir_i
        d = bp_ppg.step(ir_i - ppg_dc)

        # 2. Biquad gia toc 3 truc + chuan hoa online
        raw_acc = (
            float(ax_raw[i]) / 8192.0,
            float(ay_raw[i]) / 8192.0,
            float(az_raw[i]) / 8192.0,
        )
        u = np.empty(NLMS_W_LEN, dtype=np.float64)
        pw = 0.0
        for k in range(NLMS_K):
            ak = bp_acc[k].step(raw_acc[k])
            out_acc_bp[i, k] = ak
            acc_var[k] = 0.995 * acc_var[k] + 0.005 * (ak * ak)
            ak_norm = ak / np.sqrt(acc_var[k] + 1e-6)
            out_acc_norm[i, k] = ak_norm

            buf[k, 1:] = buf[k, :-1]
            buf[k, 0] = ak_norm

            s0 = k * NLMS_TAPS
            u[s0 : s0 + NLMS_TAPS] = buf[k]
            pw += float(np.dot(buf[k], buf[k]))

        # 3. NLMS / Soft-NLMS
        pw_avg = 0.995 * pw_avg + 0.005 * pw
        y = float(np.dot(w, u))
        e = d - y

        step = NLMS_MU * e / (eps_rel * pw_avg + pw + 1e-6)
        w += step * u

        out_d[i] = d
        out_y[i] = y
        out_e[i] = e
        out_w_norm[i] = float(np.linalg.norm(w))
        out_w_hist[i] = w

    return {
        "d": out_d,
        "y": out_y,
        "e": out_e,
        "acc_bp": out_acc_bp,
        "acc_norm": out_acc_norm,
        "acc_bp_mag": np.linalg.norm(out_acc_bp, axis=1),
        "w_norm": out_w_norm,
        "w_hist": out_w_hist,
    }


def pick_mixed_motion_window(res_soft: dict, res_pure: dict, fs: float, duration_s: float = 20.0):
    """
    Tu dong chon doan ~20s (sau 5s khoi dong) co CA luc dung yen LAN luc vung tay manh,
    NLMS diet nhieu ro net (e^2/d^2 nho) va thay ro Soft-NLMS on dinh hon NLMS thuan.
    """
    n = len(res_soft["d"])
    win_len = min(int(round(duration_s * fs)), n)
    if n <= win_len:
        return 0, n

    min_start = int(5.0 * fs) if n > win_len + int(8.0 * fs) else 0
    max_start = n - win_len
    step = int(0.5 * fs)

    acc_mag = res_soft["acc_bp_mag"]
    w_diff = np.maximum(0.0, res_pure["w_norm"] - res_soft["w_norm"])
    acc_p95 = np.percentile(acc_mag[min_start:], 95) + 1e-6
    diff_p95 = np.percentile(w_diff[min_start:], 95) + 1e-6

    best_s = min_start
    best_score = -1.0
    for s in range(min_start, max_start + 1, step):
        e_idx = s + win_len
        seg_acc = acc_mag[s:e_idx]
        seg_diff = w_diff[s:e_idx]
        seg_d = res_soft["d"][s:e_idx]
        seg_e = res_soft["e"][s:e_idx]

        # 1) Do tuong phan giua luc em va luc vung tay manh
        calm_contrast = max(0.0, (np.percentile(seg_acc, 95) - np.percentile(seg_acc, 10)) / acc_p95)
        has_calm = 1.0 if np.percentile(seg_acc, 10) < 0.08 * acc_p95 else 0.3
        # 2) Hieu qua diet nhieu cua NLMS (giam nang luong nhieu)
        cancel_gain = max(0.0, 1.0 - np.sum(seg_e**2) / (np.sum(seg_d**2) + 1e-12))
        # 3) Loi the on dinh cua Soft-NLMS so voi NLMS thuan
        soft_advantage = np.percentile(seg_diff, 95) / diff_p95

        score = 0.25 * calm_contrast * has_calm + 0.45 * cancel_gain + 0.30 * soft_advantage
        if score > best_score:
            best_score = score
            best_s = s

    return best_s, best_s + win_len


def generate_figure2_96weights(
    csv_path: Path,
    out_path: Path,
    start_s: float | None = None,
    duration_s: float = 20.0,
    dpi: int = 200,
    show: bool = False,
):
    df = pd.read_csv(csv_path)
    required = {"ir", "ax", "ay", "az"}
    if not required <= set(df.columns):
        raise SystemExit(f"File CSV thieu cot {required}: {csv_path}")

    ir_raw = df["ir"].to_numpy(dtype=np.float64)
    ax_raw = df["ax"].to_numpy(dtype=np.float64)
    ay_raw = df["ay"].to_numpy(dtype=np.float64)
    az_raw = df["az"].to_numpy(dtype=np.float64)
    t = df["t_s"].to_numpy(dtype=np.float64) if "t_s" in df.columns else np.arange(len(ir_raw)) / NLMS_FS

    print(f"Dang chay STM32 ppg_nlms_step() (Soft-NLMS vs NLMS thuan) tren {csv_path.name}...")
    res_soft = run_stm32_nlms(ir_raw, ax_raw, ay_raw, az_raw, eps_rel=1.0)
    res_pure = run_stm32_nlms(ir_raw, ax_raw, ay_raw, az_raw, eps_rel=0.0)

    if start_s is not None:
        s_idx = max(0, int(round(start_s * NLMS_FS)))
        e_idx = min(len(ir_raw), s_idx + int(round(duration_s * NLMS_FS)))
    else:
        s_idx, e_idx = pick_mixed_motion_window(res_soft, res_pure, NLMS_FS, duration_s)

    sl = slice(s_idx, e_idx)
    ts = t[sl]
    acc_norm_s = res_soft["acc_norm"][sl]
    acc_mag_s = res_soft["acc_bp_mag"][sl]
    w_norm_soft_s = res_soft["w_norm"][sl]
    w_norm_pure_s = res_pure["w_norm"][sl]
    d_s = res_soft["d"][sl]
    y_s = res_soft["y"][sl]
    e_s = res_soft["e"][sl]

    # Chon thoi diem chup 96 trong so: tai luc dang cu dong manh trong doan zoom
    # (uu tien trong khoang 20%..85% cua cua so va co nang luong gia toc cao)
    win_n = len(ts)
    smooth_acc = pd.Series(acc_mag_s).rolling(int(1.0 * NLMS_FS), center=True, min_periods=1).mean().to_numpy()
    snap_lo, snap_hi = int(0.15 * win_n), int(0.88 * win_n)
    snap_rel = snap_lo + int(np.argmax(smooth_acc[snap_lo:snap_hi]))
    snap_abs = s_idx + snap_rel
    t_snap = t[snap_abs]
    w_snap = res_soft["w_hist"][snap_abs]

    # Tim dinh trong so lon nhat trong 96 trong so
    idx_wmax = int(np.argmax(np.abs(w_snap)))
    axis_names = ["Trục X", "Trục Y", "Trục Z"]
    wmax_axis = axis_names[idx_wmax // NLMS_TAPS]
    wmax_tap = idx_wmax % NLMS_TAPS
    wmax_delay_ms = wmax_tap * int(1000.0 / NLMS_FS)
    wmax_val = float(w_snap[idx_wmax])

    # Tinh HR truoc/sau NLMS tren doan dang hien thi
    hr_before = float(hr_fft(d_s, NLMS_FS))
    hr_after = float(hr_fft(e_s, NLMS_FS))
    energy_ratio = (np.sum(e_s**2) / (np.sum(d_s**2) + 1e-12)) * 100.0

    print(
        f"Doan zoom: {ts[0]:.1f}–{ts[-1]:.1f} s | Chup w[0..95] tai t = {t_snap:.2f} s "
        f"| Max |w|: {wmax_axis}, tap {wmax_tap} ({wmax_delay_ms} ms), w = {wmax_val:.1f}"
    )
    print(f"HR truoc NLMS: {hr_before:.1f} bpm -> sau NLMS: {hr_after:.1f} bpm")

    setup_vietnamese_fonts()
    fig = plt.figure(figsize=(17.0, 13.4), facecolor="white")
    gs = gridspec.GridSpec(
        4,
        2,
        width_ratios=[3.65, 1.38],
        height_ratios=[1.0, 1.12, 1.0, 1.05],
        hspace=0.46,
        wspace=0.14,
        left=0.065,
        right=0.985,
        top=0.91,
        bottom=0.055,
    )

    axes = [fig.add_subplot(gs[i, 0]) for i in range(4)]
    note_axes = [fig.add_subplot(gs[i, 1]) for i in range(4)]

    c_x = "#1f77b4"
    c_y = "#e66101"
    c_z = "#2ca02c"
    c_red = "#d62728"
    c_teal = "#008080"
    c_green = "#1b9e77"
    c_gray = "#7f7f7f"

    # ------------------------------------------------------------------------
    # SUBPLOT 1: Dau vao gia toc 3 truc sau Biquad & chuan hoa
    # ------------------------------------------------------------------------
    ax = axes[0]
    ax.axhline(0.0, color="#444444", lw=0.8, ls="--", alpha=0.5)
    ax.plot(ts, acc_norm_s[:, 0], color=c_x, lw=1.05, alpha=0.9, label="ax chuẩn hóa (ak_norm[0])")
    ax.plot(ts, acc_norm_s[:, 1], color=c_y, lw=1.05, alpha=0.85, label="ay chuẩn hóa (ak_norm[1])")
    ax.plot(ts, acc_norm_s[:, 2], color=c_z, lw=1.05, alpha=0.8, label="az chuẩn hóa (ak_norm[2])")
    ax.axvline(t_snap, color="#222222", lw=1.3, ls="--", label=f"Thời điểm chụp 96 trọng số (t = {t_snap:.1f} s)")
    ax.set_title(
        "1. Đầu vào gia tốc 3 trục sau Biquad (0.5–5 Hz) & chuẩn hóa  |  Biến: ak_norm (ax, ay, az)",
        fontsize=11.0,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("Gia tốc chuẩn hóa (σ)", fontsize=9.5)
    ax.set_xlabel("Thời gian (giây)", fontsize=9.2)
    ax.set_xlim(ts[0], ts[-1])
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="upper right", ncol=2, fontsize=8.1, framealpha=0.93)

    # ------------------------------------------------------------------------
    # SUBPLOT 2: Bieu do cot 96 trong so w[0..95] chia 3 mau + do tre ms
    # ------------------------------------------------------------------------
    ax = axes[1]
    idx = np.arange(NLMS_W_LEN)
    ax.axhline(0.0, color="#333333", lw=0.9)
    ax.bar(idx[0:32], w_snap[0:32], width=0.8, color=c_x, alpha=0.88, label="Trục X: w[0..31] (0–310 ms)")
    ax.bar(idx[32:64], w_snap[32:64], width=0.8, color=c_y, alpha=0.88, label="Trục Y: w[32..63] (0–310 ms)")
    ax.bar(idx[64:96], w_snap[64:96], width=0.8, color=c_z, alpha=0.88, label="Trục Z: w[64..95] (0–310 ms)")

    ax.axvline(31.5, color="#555555", lw=1.1, ls=":")
    ax.axvline(63.5, color="#555555", lw=1.1, ls=":")

    w_min, w_max = float(np.min(w_snap)), float(np.max(w_snap))
    w_span = max(w_max - w_min, 1.0)
    ax.set_ylim(w_min - 0.30 * w_span, w_max + 0.36 * w_span)
    ax.set_xlim(-1.2, 96.2)

    # Nhan 3 nhom truc X, Y, Z o mep tren
    top_y = w_max + 0.25 * w_span
    ax.text(15.5, top_y, "Trục X  (w[0..31])", ha="center", va="center", fontsize=9.0, fontweight="bold", color=c_x)
    ax.text(47.5, top_y, "Trục Y  (w[32..63])", ha="center", va="center", fontsize=9.0, fontweight="bold", color=c_y)
    ax.text(79.5, top_y, "Trục Z  (w[64..95])", ha="center", va="center", fontsize=9.0, fontweight="bold", color=c_z)

    # Truc hoanh hien thi do tre ms tu 0 ms -> 310 ms cho moi truc (tranh chong nhan tai ranh gioi)
    tick_pos = [0, 10, 20, 32, 42, 52, 64, 74, 84, 95]
    tick_lbl = ["0ms", "100", "200", "0ms", "100", "200", "0ms", "100", "200", "310ms"]
    ax.set_xticks(tick_pos)
    ax.set_xticklabels(tick_lbl, fontsize=8.3)
    ax.set_xlabel("Độ trễ từng tap trên mỗi trục (0 ms → 310 ms, mỗi tap = 10 ms @ 100 Hz)  |  Chỉ số w[0..95]", fontsize=9.2)
    ax.set_ylabel("Giá trị trọng số w[i]", fontsize=9.5)
    ax.set_title(
        f"2. Mổ xẻ 96 trọng số w[0..95] chụp lúc đang cử động mạnh (t = {t_snap:.1f} s)  |  Biến: st->w[96]",
        fontsize=11.0,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.grid(True, axis="y", alpha=0.3, ls=":")

    # Danh dau mui ten vao dinh trong so lon nhat
    ax.bar([idx_wmax], [wmax_val], width=0.85, color="#c00000", edgecolor="black", lw=0.8, zorder=5)
    ann_x = idx_wmax + 8 if idx_wmax < 62 else idx_wmax - 26
    ann_y = wmax_val + 0.14 * w_span if wmax_val >= 0 else wmax_val - 0.14 * w_span
    ann_y = float(np.clip(ann_y, w_min - 0.14 * w_span, w_max + 0.12 * w_span))
    ax.annotate(
        f"Đỉnh lớn nhất: {wmax_axis}\nTap {wmax_tap} (trễ {wmax_delay_ms} ms) | w = {wmax_val:+.1f}",
        xy=(idx_wmax, wmax_val),
        xytext=(ann_x, ann_y),
        fontsize=8.6,
        fontweight="bold",
        color="#9e1b1b",
        va="center",
        bbox=dict(boxstyle="round,pad=0.3", fc="#fdeeee", ec="#c00000", lw=1.0),
        arrowprops=dict(arrowstyle="->", color="#c00000", lw=1.4, connectionstyle="arc3,rad=0.12"),
    )

    # ------------------------------------------------------------------------
    # SUBPLOT 3: So sanh ||w[n]|| Soft-NLMS (eps_rel=1.0) vs NLMS thuan (eps_rel=0.0)
    # ------------------------------------------------------------------------
    ax = axes[2]
    ax.plot(ts, w_norm_pure_s, color=c_red, lw=1.45, alpha=0.88, label="NLMS thuần (ε_rel = 0.0): dễ phình to / phun gai khi ít rung")
    ax.plot(ts, w_norm_soft_s, color=c_teal, lw=1.85, label="Soft-NLMS trên STM32 (ε_rel = 1.0): ổn định mượt mà")
    ax.axvline(t_snap, color="#222222", lw=1.1, ls="--", alpha=0.6)
    ax.set_title(
        "3. So sánh độ ổn định trọng số ||w[n]||₂: Soft-NLMS (ε_rel = 1.0) vs NLMS thuần (ε_rel = 0.0)",
        fontsize=11.0,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("Chuẩn ||w[n]||₂", fontsize=9.5)
    ax.set_xlabel("Thời gian (giây)", fontsize=9.2)
    ax.set_xlim(ts[0], ts[-1])
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="upper right", fontsize=8.4, framealpha=0.93)

    # Tim diem chenh lech lon nhat de chu thich (tranh sat mep trai/phai qua)
    diff_arr = w_norm_pure_s - w_norm_soft_s
    idx_spike = int(np.argmax(diff_arr))
    wn_max = float(max(np.max(w_norm_pure_s), np.max(w_norm_soft_s)))
    ax.set_ylim(0, wn_max * 1.28)
    if diff_arr[idx_spike] > 0.08 * wn_max:
        t_sp = ts[idx_spike]
        t_span = ts[-1] - ts[0]
        tx_sp = t_sp - 0.28 * t_span if idx_spike > win_n * 0.45 else t_sp + 0.08 * t_span
        tx_sp = float(np.clip(tx_sp, ts[0] + 0.03 * t_span, ts[-1] - 0.34 * t_span))
        ax.annotate(
            f"ε_rel = 0.0 làm ||w|| phình to\n(vọt lên {w_norm_pure_s[idx_spike]:.0f} vs {w_norm_soft_s[idx_spike]:.0f})",
            xy=(t_sp, w_norm_pure_s[idx_spike]),
            xytext=(tx_sp, wn_max * 1.04),
            fontsize=8.4,
            fontweight="bold",
            color="#9e1b1b",
            va="center",
            bbox=dict(boxstyle="round,pad=0.28", fc="#fdeeee", ec=c_red, lw=0.9),
            arrowprops=dict(arrowstyle="->", color="#9e1b1b", lw=1.3, connectionstyle="arc3,rad=0.12"),
        )

    # ------------------------------------------------------------------------
    # SUBPLOT 4: Ket qua diet "tim ao" d[n], y[n], e[n] + HR truoc/sau
    # ------------------------------------------------------------------------
    ax = axes[3]
    ax.axhline(0.0, color="#444444", lw=0.8, ls="--", alpha=0.5)
    ax.plot(ts, d_s, color=c_gray, lw=1.1, alpha=0.42, label="d[n] trước NLMS (sóng tim + 'tim ảo')")
    ax.plot(ts, y_s, color=c_y, lw=1.15, alpha=0.82, label="y[n] = wᵀ·u (bản sao nhiễu chuyển động)")
    ax.plot(ts, e_s, color=c_green, lw=1.45, label="e[n] = d[n] - y[n] (PPG sạch sau diệt nhiễu)")
    ax.axvline(t_snap, color="#222222", lw=1.1, ls="--", alpha=0.6)
    ax.set_title(
        f'4. Kết quả diệt "tim ảo"  |  HR trước NLMS: {hr_before:.1f} bpm  →  HR sau NLMS: {hr_after:.1f} bpm',
        fontsize=11.0,
        fontweight="bold",
        loc="left",
        color="#1a2a3a",
        pad=6,
    )
    ax.set_ylabel("Biên độ PPG", fontsize=9.5)
    ax.set_xlabel("Thời gian (giây)", fontsize=10, fontweight="bold")
    ax.set_xlim(ts[0], ts[-1])
    ax.grid(True, alpha=0.3, ls=":")
    ax.legend(loc="upper right", ncol=3, fontsize=8.0, framealpha=0.94)

    # ------------------------------------------------------------------------
    # COT BEN PHAI: 4 hop text giai thich tieng Viet
    # ------------------------------------------------------------------------
    notes = [
        (
            "Ý nghĩa — Đầu vào tham chiếu 3 trục",
            c_x,
            "#f0f6fb",
            "• Cảm biến gia tốc đo chuyển động tay\n"
            "  theo cả 3 phương X, Y, Z cùng lúc.\n"
            "• Sau khi lọc Biquad 0.5–5 Hz (loại 1g)\n"
            "  và chuẩn hóa theo phương sai trượt,\n"
            "  cả 3 trục có cùng thang đo (~1σ) để\n"
            "  NLMS học công bằng, không thiên vị.",
        ),
        (
            "Ý nghĩa — 96 trọng số = Bộ nhớ 310 ms",
            c_y,
            "#fff6ef",
            "• Mỗi trục giữ 32 mẫu quá khứ (0→310 ms)\n"
            "  để bắt kịp độ trễ cơ-quang giữa cú lắc\n"
            "  tay và biến dạng mạch máu dưới cảm biến.\n"
            "• Cột cao nhất cho biết trục và độ trễ\n"
            "  gây nhiễu mạnh nhất (ở đây là\n"
            f"  {wmax_axis}, trễ {wmax_delay_ms} ms, w = {wmax_val:+.1f}).",
        ),
        (
            "Ý nghĩa — Vai trò của chuẩn hóa mềm",
            c_red,
            "#fdeeee",
            "• Mẫu số bước học: ε_rel·pw_avg + pw.\n"
            "• Khi tay ít rung (pw → 0): NLMS thuần\n"
            "  (ε_rel = 0) chia cho số rất nhỏ khiến\n"
            "  trọng số bị thổi phồng / phun gai.\n"
            "• Soft-NLMS (ε_rel = 1.0) đệm thêm\n"
            "  pw_avg nên ||w|| giữ mượt và an toàn.",
        ),
        (
            'Ý nghĩa — Diệt "tim ảo", cứu nhịp tim',
            c_green,
            "#eefaf5",
            "• Đường cam y[n] tái tạo đúng phần\n"
            "  dao động do vung tay trong d[n].\n"
            "• Phép trừ e[n] = d[n] - y[n] làm xẹp\n"
            "  nhiễu lớn, khôi phục sóng tim thật.\n"
            f"• Năng lượng e²/d² = {energy_ratio:.1f}%.\n"
            f"• HR (đỉnh phổ): {hr_before:.1f} → {hr_after:.1f} bpm.",
        ),
    ]

    for ax_n, (header, border_col, bg_col, body) in zip(note_axes, notes):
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
        f"Mổ xẻ 96 trọng số Soft-NLMS (3 trục × 32 taps) trên dữ liệu thật STM32 (dsp_nlms.c)\n"
        f"Dữ liệu: {csv_path.name}  |  Đoạn: {ts[0]:.1f}–{ts[-1]:.1f} s  |  "
        f"fs = 100 Hz, μ = 0.02, ε_rel = 1.0 (Soft-NLMS) vs ε_rel = 0.0 (NLMS thuần)",
        fontsize=12.2,
        fontweight="bold",
        color="#102030",
        y=0.972,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi)
    print(f"Da luu Anh 2 (DPI={dpi}): {out_path}")
    if show:
        plt.show()
    plt.close(fig)


def resolve_default_csv(repo_root: Path) -> Path:
    candidates = [
        repo_root / "data" / "mine" / "KhiemHungMinh" / "ppg_manh_lan2_Hung.csv",
        repo_root / "data" / "mine" / "KhiemHungMinh" / "ppg_manh_lan1_Hung.csv",
    ]
    for p in candidates:
        if p.exists():
            return p
    found = sorted((repo_root / "data" / "mine").rglob("*manh*.csv"))
    if found:
        return found[0]
    found_any = sorted((repo_root / "data" / "mine").rglob("*.csv"))
    if found_any:
        return found_any[0]
    raise FileNotFoundError("Khong tim thay file CSV nao trong data/mine/")


def main():
    repo_root = Path(__file__).resolve().parent.parent

    ap = argparse.ArgumentParser(
        description="Ve 2 anh minh hoa truc quan Soft-NLMS (1 trong so gia lap & 96 trong so du lieu that)."
    )
    ap.add_argument(
        "--csv",
        type=str,
        default=None,
        help="Duong dan file CSV cu dong manh trong data/mine/ (mac dinh: ppg_manh_lan2_Hung.csv)",
    )
    ap.add_argument(
        "--start",
        type=float,
        default=None,
        help="Thoi diem bat dau doan zoom cho Anh 2 (giay). Bo trong de tu dong chon doan tieu bieu.",
    )
    ap.add_argument(
        "--duration",
        type=float,
        default=20.0,
        help="Do dai doan zoom cho Anh 2 (giay, mac dinh 20.0 s).",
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

    out1 = repo_root / "report" / "nlms_1weight_intuition.png"
    out2 = repo_root / "report" / "nlms_96weights_real_data.png"

    generate_figure1_1weight(out1, dpi=args.dpi, show=args.show)
    generate_figure2_96weights(
        csv_path=csv_path,
        out_path=out2,
        start_s=args.start,
        duration_s=args.duration,
        dpi=args.dpi,
        show=args.show,
    )


if __name__ == "__main__":
    main()
