import io
import base64

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from flask import Flask, render_template, request, jsonify

from pricing import black_scholes_call, monte_carlo_call

app = Flask(__name__)


def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return encoded


def compute_everything(S0, K, T, r, sigma, n_simulations):
    bs_price = black_scholes_call(S0, K, T, r, sigma)
    mc_price, S_T, payoffs = monte_carlo_call(S0, K, T, r, sigma, n_simulations)

    sim_counts = np.array([100, 500, 1000, 5000, 10000, 50000, 100000])
    sim_counts = sim_counts[sim_counts <= max(n_simulations, 100000)]
    mc_estimates = [monte_carlo_call(S0, K, T, r, sigma, int(n))[0] for n in sim_counts]

    fig1, ax1 = plt.subplots(figsize=(7, 4.5))
    ax1.plot(sim_counts, mc_estimates, marker="o", label="Monte Carlo estimate")
    ax1.axhline(y=bs_price, color="r", linestyle="--", label="Black-Scholes (exact)")
    ax1.set_xscale("log")
    ax1.set_xlabel("Number of simulations (log scale)")
    ax1.set_ylabel("Option price")
    ax1.set_title("Monte Carlo Convergence to Black-Scholes Price")
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    convergence_img = fig_to_base64(fig1)

    fig2, ax2 = plt.subplots(figsize=(7, 4.5))
    ax2.hist(S_T, bins=100, alpha=0.7, edgecolor="black")
    ax2.axvline(x=K, color="r", linestyle="--", label=f"Strike price (K={K})")
    ax2.set_xlabel("Simulated stock price at expiry")
    ax2.set_ylabel("Frequency")
    ax2.set_title(f"Distribution of Simulated Prices ({n_simulations:,} simulations)")
    ax2.legend()
    distribution_img = fig_to_base64(fig2)

    return {
        "bs_price": round(float(bs_price), 4),
        "mc_price": round(float(mc_price), 4),
        "difference": round(abs(float(bs_price) - float(mc_price)), 4),
        "convergence_img": convergence_img,
        "distribution_img": distribution_img,
    }


DEFAULTS = {"S0": 100.0, "K": 100.0, "T": 0.25, "r": 0.05, "sigma": 0.2, "n_simulations": 100000}


@app.route("/")
def index():
    results = compute_everything(**DEFAULTS)
    return render_template("index.html", params=DEFAULTS, results=results)


@app.route("/calculate", methods=["POST"])
def calculate():
    data = request.get_json(force=True)
    S0 = float(data["S0"])
    K = float(data["K"])
    T = float(data["T"])
    r = float(data["r"])
    sigma = float(data["sigma"])
    n_simulations = int(float(data["n_simulations"]))
    results = compute_everything(S0, K, T, r, sigma, n_simulations)
    return jsonify(results)


if __name__ == "__main__":
    app.run(debug=True)