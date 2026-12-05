import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution


def vaccination_rate(t, u_max=0.02, k=0.1, t_mid=30.0):
    """Tốc độ tiêm vắc-xin theo thời gian dạng logistic."""
    return u_max / (1.0 + np.exp(-k * (t - t_mid)))


def seirv_rhs(t, y, N, beta, sigma, gamma, u_max, k, t_mid):
    """Vế phải hệ phương trình vi phân thường (ODE) mô hình SEIRV 5 ngăn."""
    S, E, I, R, V = y
    u_t = vaccination_rate(t, u_max, k, t_mid)
    infection = beta * S * I / N
    vacc = u_t * S

    dS = -infection - vacc
    dE = infection - sigma * E
    dI = sigma * E - gamma * I
    dR = gamma * I
    dV = vacc
    return np.array([dS, dE, dI, dR, dV], dtype=float)


def rk4_step(f, t, y, dt, *args):
    """Một bước tính Runge-Kutta bậc 4 (RK4)."""
    k1 = f(t, y, *args)
    k2 = f(t + 0.5 * dt, y + 0.5 * dt * k1, *args)
    k3 = f(t + 0.5 * dt, y + 0.5 * dt * k2, *args)
    k4 = f(t + dt, y + dt * k3, *args)
    return y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def make_y0(N, I0, V0, E0):
    """Khởi tạo vector trạng thái ban đầu [S0, E0, I0, R0, V0] bảo toàn tổng dân số N."""
    E0_clamped = min(max(float(E0), 0.0), max(0.0, float(N) - float(I0) - float(V0)))
    S0 = max(0.0, float(N) - E0_clamped - float(I0) - float(V0))
    return np.array([S0, E0_clamped, float(I0), 0.0, float(V0)], dtype=float)


def simulate_seirv(t_eval, y0, N, params, fixed_params, dt=0.25):
    """Mô phỏng mô hình SEIRV tại các mốc thời gian t_eval bằng RK4."""
    beta, u_max, k, t_mid = params
    sigma, gamma = fixed_params

    y_curr = np.array(y0, dtype=float)
    results = np.zeros((len(t_eval), 5), dtype=float)
    results[0] = y_curr

    t_curr = float(t_eval[0])
    for idx in range(1, len(t_eval)):
        target_t = float(t_eval[idx])
        while t_curr < target_t - 1e-12:
            h = min(dt, target_t - t_curr)
            y_curr = rk4_step(
                seirv_rhs, t_curr, y_curr, h, N, beta, sigma, gamma, u_max, k, t_mid
            )
            y_curr = np.maximum(y_curr, 0.0)
            t_curr += h
        results[idx] = y_curr

    return results


def compute_metrics(y_true, y_pred):
    """Tính RMSE và hệ số xác định R^2."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else np.nan
    return rmse, r2


def fit_parameters_global(t_train, obs_I_train, obs_V_train, N, fixed_params):
    """Khớp đồng thời tham số [beta, u_max, k, t_mid, E0] bằng differential_evolution."""
    bounds = [
        (0.05, 2.5),                                # beta
        (0.005, 0.8),                               # u_max
        (0.01, 1.0),                                # k
        (float(t_train[0]), float(t_train[-1])),    # t_mid
        (0.0, 10000.0),                             # E0
    ]

    scale_I = max(float(np.max(obs_I_train)), 1.0)
    scale_V = max(float(np.max(obs_V_train)), 1.0)
    I0 = float(obs_I_train[0])
    V0 = float(obs_V_train[0])

    def loss(theta):
        p = theta[:4]
        y0 = make_y0(N, I0, V0, theta[4])
        sim = simulate_seirv(t_train, y0, N, p, fixed_params, dt=0.5)
        err_I = (sim[:, 2] - obs_I_train) / scale_I
        err_V = (sim[:, 4] - obs_V_train) / scale_V
        return float(np.mean(err_I ** 2) + 2.0 * np.mean(err_V ** 2))

    res = differential_evolution(
        loss, bounds=bounds, seed=42, maxiter=100, popsize=12, polish=True
    )
    return res.x[:4], float(res.x[4])


def sensitivity_analysis(t_eval, y0, N, est_params, fixed_params, delta=0.1):
    """Phân tích độ nhạy một tham số (OAT): biến thiên +-delta quanh giá trị khớp."""
    base_sim = simulate_seirv(t_eval, y0, N, est_params, fixed_params, dt=0.25)[:, 2]
    param_names = ["beta", "u_max", "k", "t_mid"]
    summary = []

    for idx, name in enumerate(param_names):
        low_p = est_params.copy()
        high_p = est_params.copy()
        low_p[idx] *= 1.0 - delta
        high_p[idx] *= 1.0 + delta

        sim_low = simulate_seirv(t_eval, y0, N, low_p, fixed_params, dt=0.25)[:, 2]
        sim_high = simulate_seirv(t_eval, y0, N, high_p, fixed_params, dt=0.25)[:, 2]

        max_rel_change = max(
            float(np.max(np.abs(sim_low - base_sim) / np.maximum(base_sim, 1.0))),
            float(np.max(np.abs(sim_high - base_sim) / np.maximum(base_sim, 1.0))),
        )
        summary.append(
            (name, max_rel_change * 100.0, float(np.max(sim_high)), float(np.max(sim_low)))
        )

    return summary


def forecast_future(last_t, last_state, N, est_params, fixed_params, extra_days=30):
    """Mô phỏng tiếp extra_days ngày kể từ trạng thái cuối last_state tại mốc last_t."""
    start_t = float(last_t)
    t_future = start_t + np.arange(0.0, float(extra_days) + 1.0, 1.0, dtype=float)
    sim_future = simulate_seirv(t_future, last_state, N, est_params, fixed_params, dt=0.25)
    return t_future, sim_future


def save_comparison_chart(t_all, obs_I, obs_V, sim_all, split=45, filename="results_seirv.png"):
    """Lưu biểu đồ so sánh ra file ảnh PNG bằng backend Agg (tránh lỗi tkinter)."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("Chưa cài matplotlib -> chạy: python -m pip install matplotlib")
        return

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), dpi=200)

    axes[0].scatter(t_all[:split], obs_I[:split], s=18, label="Train (0-44d)")
    axes[0].scatter(t_all[split:], obs_I[split:], s=18, marker="x", label="Test (45-59d)")
    axes[0].plot(t_all, sim_all[:, 2], linewidth=2, label="SEIRV I(t)")
    axes[0].axvline(t_all[split], linestyle="--", linewidth=1, label="Train/Test split")
    axes[0].set_title("Active Infected I(t)")
    axes[0].set_xlabel("Day")
    axes[0].set_ylabel("Individuals")
    axes[0].legend()

    axes[1].scatter(t_all[:split], obs_V[:split], s=18, label="Observed V(t)")
    axes[1].plot(t_all, sim_all[:, 4], linewidth=2, label="SEIRV V(t)")
    axes[1].set_title("Cumulative Vaccinated V(t)")
    axes[1].set_xlabel("Day")
    axes[1].set_ylabel("Individuals")
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(filename, dpi=200)
    plt.close(fig)
    print(f"Đã lưu biểu đồ tại: {filename}")


if __name__ == "__main__":
    df = pd.read_csv("data/sample_epidemic.csv")
    t_all = df["day"].to_numpy(dtype=float)
    obs_I = df["active_infected"].to_numpy(dtype=float)
    obs_V = df["cum_vaccinated"].to_numpy(dtype=float)

    N = 1_000_000.0
    fixed_params = (1.0 / 5.0, 1.0 / 7.0)  # sigma = 1/5, gamma = 1/7

    split = 45
    t_train, obs_I_train, obs_V_train = t_all[:split], obs_I[:split], obs_V[:split]
    t_test, obs_I_test = t_all[split:], obs_I[split:]

    est_params, est_E0 = fit_parameters_global(
        t_train, obs_I_train, obs_V_train, N, fixed_params
    )
    y0_fit = make_y0(N, obs_I[0], obs_V[0], est_E0)

    sim_all = simulate_seirv(t_all, y0_fit, N, est_params, fixed_params, dt=0.25)
    sim_train = sim_all[:split]
    sim_test = sim_all[split:]

    rmse_train, r2_train = compute_metrics(obs_I_train, sim_train[:, 2])
    rmse_test, r2_test = compute_metrics(obs_I_test, sim_test[:, 2])

    print("Tham số khớp được [beta, u_max, k, t_mid]:", np.round(est_params, 5), f"| E0={est_E0:.1f}")
    print(f"Tập khớp (45 ngày) -> RMSE: {rmse_train:.2f} | R2: {r2_train:.4f}")
    print(f"Tập kiểm tra (15 ngày) -> RMSE: {rmse_test:.2f} | R2: {r2_test:.4f}")

    print("\nPhân tích độ nhạy (+-10% quanh tham số khớp trên I(t)):")
    for name, max_pct, peak_high, peak_low in sensitivity_analysis(
        t_all, y0_fit, N, est_params, fixed_params, delta=0.1
    ):
        print(f"  - {name:6s}: biến thiên tối đa {max_pct:6.2f}% | Max I(+10%)={peak_high:.0f}, Max I(-10%)={peak_low:.0f}")

    save_comparison_chart(t_all, obs_I, obs_V, sim_all, split=split, filename="results_seirv.png")

    t_fut, sim_fut = forecast_future(t_all[-1], sim_all[-1], N, est_params, fixed_params, extra_days=30)
    peak_idx = int(np.argmax(sim_fut[:, 2]))
    print("\nDự báo 30 ngày tiếp theo (sau ngày cuối của dữ liệu):")
    print(f"  - Đỉnh ca nhiễm dự báo: {sim_fut[peak_idx, 2]:.0f} người tại ngày thứ {t_fut[peak_idx]:.0f}")
    print(f"  - Số ca nhiễm dự báo ngày {t_fut[-1]:.0f}: {sim_fut[-1, 2]:.0f} | Vắc-xin tích lũy: {sim_fut[-1, 4]:.0f}")
    for day_val, i_val, v_val in zip(t_fut[5::5], sim_fut[5::5, 2], sim_fut[5::5, 4]):
        print(f"    + Ngày {day_val:4.0f}: I(t) = {i_val:8.0f} | V(t) = {v_val:8.0f}")