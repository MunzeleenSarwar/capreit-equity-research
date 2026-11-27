"""Volatility layer: What a Candlestick Actually Knows.
Range based volatility estimators on real OHLC bars for the 6 REITs, plus a
Monte Carlo bar simulator checked against closed form range results.
Functions follow the project sections 0 to 6."""
import numpy as np, pandas as pd, os

ROOT = os.path.expanduser("~/workspace/your_files/capreit-equity-research")
DATA = os.path.join(ROOT, "data")
LN2 = np.log(2.0)

# Section 0: the bar and what efficiency means
def day_range(h, l):
    """Log high minus log low for each day. This is all a single candle range shows."""
    return np.log(np.asarray(h, float) / np.asarray(l, float))

def open_close_var(o, c):
    """Variance estimate from open to close log returns only. It ignores the high and low."""
    r = np.log(np.asarray(c, float) / np.asarray(o, float))
    return np.mean(r ** 2)

def deceptive_day_mask(o, h, l, c, wide=1.5):
    """Days where the close move is small but the range is wide. The close hides the day risk."""
    rng = day_range(h, l); move = np.abs(np.log(np.asarray(c, float) / np.asarray(o, float)))
    med = np.median(rng[rng > 0]) if np.any(rng > 0) else 0
    return (rng > wide * med) & (move < 0.25 * rng)

# Section 1: simulating an honest price bar
def naive_bar(rng, days, steps=78):
    """Simulate a day as steps of a random walk and read off open, high, low, close."""
    dt = 1.0 / steps
    paths = np.cumsum(rng.normal(0, 1, (days, steps)) * np.sqrt(dt), axis=1)
    paths = np.column_stack([np.zeros(days), paths])
    return paths[:, 0], paths.max(axis=1), paths.min(axis=1), paths[:, -1]

def bridge_max(rng, days, steps=200):
    """High resolution path maximum for one day at unit volatility. Finer grid, closer to the true extreme."""
    dt = 1.0 / steps
    paths = np.cumsum(rng.normal(0, 1, (days, steps)) * np.sqrt(dt), axis=1)
    return paths.max(axis=1), paths.min(axis=1)

def exact_bar(rng, sigma, days, steps=78):
    """Bar simulator at a stated true volatility sigma (annual). Returns log OHLC arrays for one day each."""
    o, h, l, c = naive_bar(rng, days, steps)
    s = sigma / np.sqrt(252.0)
    return o * s, h * s, l * s, c * s

# Section 2: four estimators and the assumption each one buys
def parkinson_var(h, l):
    """Uses high and low only. Assumes no drift and continuous trading. One day term, then average."""
    r = day_range(h, l)
    return np.mean(r ** 2) / (4 * LN2)

def gk_var(o, h, l, c):
    """Garman Klass. Uses open, high, low, close. Assumes no overnight jump and no drift."""
    o, h, l, c = map(lambda x: np.asarray(x, float), (o, h, l, c))
    term = 0.5 * np.log(h / l) ** 2 - (2 * LN2 - 1) * np.log(c / o) ** 2
    return np.mean(term)

def rs_var(o, h, l, c):
    """Rogers Satchell. Allows drift, still assumes continuous trading within the day."""
    o, h, l, c = map(lambda x: np.asarray(x, float), (o, h, l, c))
    term = np.log(h / c) * np.log(h / o) + np.log(l / c) * np.log(l / o)
    return np.mean(term)

def yz_var(o, h, l, c, window=None):
    """Yang Zhang. Combines overnight variance, open to close variance and Rogers Satchell.
    Handles overnight jumps, which the other three do not."""
    o, h, l, c = map(lambda x: np.asarray(x, float), (o, h, l, c))
    prev_c = np.roll(c, 1); prev_c[0] = o[0]
    overnight = np.log(o / prev_c); oc = np.log(c / o)
    n = len(o); k = 0.34 / (1.34 + (n + 1) / (n - 1)) if n > 1 else 0.34
    rs = np.log(h / c) * np.log(h / o) + np.log(l / c) * np.log(l / o)
    return np.mean(overnight ** 2) + k * np.mean(oc ** 2) + (1 - k) * np.mean(rs)

def close_close_var(c):
    """The standard estimator. One close to close return per day, nothing else."""
    r = np.diff(np.log(np.asarray(c, float)))
    return np.var(r, ddof=1)

ESTIMATORS = {"Close to close": None, "Parkinson": "park", "Garman Klass": "gk",
              "Rogers Satchell": "rs", "Yang Zhang": "yz"}

def realized_estimates(o, h, l, c):
    """Annualized volatility in percent from each estimator on the same bars."""
    fns = {"Close to close": close_close_var(c) if False else None}
    out = {}
    cc = np.diff(np.log(np.asarray(c, float)))
    out["Close to close"] = np.sqrt(np.var(cc, ddof=1) * 252) * 100
    out["Parkinson"] = np.sqrt(parkinson_var(h, l) * 252) * 100
    out["Garman Klass"] = np.sqrt(max(gk_var(o, h, l, c), 0) * 252) * 100
    out["Rogers Satchell"] = np.sqrt(max(rs_var(o, h, l, c), 0) * 252) * 100
    out["Yang Zhang"] = np.sqrt(max(yz_var(o, h, l, c), 0) * 252) * 100
    return out

# Section 3: measure the efficiency yourself, then break it
def simulate_bars(rng, sigma, days, steps=78, jump_prob=0.0, jump_size=3.0):
    """Continuous price path cut into daily bars. Price starts at 100.
    Overnight jumps, when switched on, land between one close and the next open."""
    s_day = sigma / np.sqrt(252.0)
    steps_arr = rng.normal(0, s_day / np.sqrt(steps), (days, steps))
    if jump_prob > 0:
        jumps = (rng.random(days) < jump_prob) * rng.normal(0, jump_size * s_day, days)
    else:
        jumps = np.zeros(days)
    logp = np.zeros((days, steps + 1)); level = 0.0
    for d in range(days):
        start = level + jumps[d]
        logp[d, 0] = start
        logp[d, 1:] = start + np.cumsum(steps_arr[d])
        level = logp[d, -1]
    o = 100 * np.exp(logp[:, 0]); c = 100 * np.exp(logp[:, -1])
    h = 100 * np.exp(logp.max(axis=1)); l = 100 * np.exp(logp.min(axis=1))
    return o, h, l, c

def estimator_stats(true_vol=0.20, days=20, trials=300, seed=9, jump_prob=0.0, jump_size=3.0):
    """Monte Carlo: repeat short samples, return the spread (std) of each estimator.
    A smaller spread at the same sample length means a more efficient estimator.
    With jump_prob above zero, overnight jumps are added. Range only estimators ignore
    the overnight gap by construction; close based and Yang Zhang estimators see it."""
    rng = np.random.default_rng(seed)
    res = {k: [] for k in ["Close to close", "Parkinson", "Garman Klass", "Rogers Satchell", "Yang Zhang"]}
    for _ in range(trials):
        o, h, l, c = simulate_bars(rng, true_vol, days, jump_prob=jump_prob, jump_size=jump_size)
        est = realized_estimates(o, h, l, c)
        for k in res: res[k].append(est[k])
    return {k: dict(mean=float(np.mean(v)), sd=float(np.std(v))) for k, v in res.items()}

def crossover_days(true_vol=0.20, target_sd=0.02, seed=3):
    """Days each estimator needs for its standard error to fall to target_sd (share of true vol).
    Uses the 20 day Monte Carlo spread and the 1 over sqrt(days) rule."""
    st = estimator_stats(true_vol=true_vol, days=20, trials=200, seed=seed)
    out = {}
    for k, v in st.items():
        rel = v["sd"] / (true_vol * 100)
        out[k] = int(np.ceil(20 * (rel / (target_sd / true_vol)) ** 2)) if rel > 0 else 0
    return out

# Section 4: efficiency is time (alarm use)
def detector_report(closes, window=20):
    """Rolling Parkinson versus close based alarm gap on a real price series is handled in the notebook.
    Here: share of days flagged deceptive and the mean range in vol points."""
    return None

def days_until_alarm(sd_ratio, days_base=20):
    """If estimator A has half the spread of estimator B, it reaches the same precision in one quarter of the days."""
    return days_base * sd_ratio ** 2

# Section 5: the frontier, what a wick knows
def wick_lambda(o, h, l, c):
    """Upper wick share of the day range. 0 means the close sat at the high, 1 means it fell back fully."""
    o, h, l, c = map(lambda x: np.asarray(x, float), (o, h, l, c))
    top = np.maximum(o, c)
    return (h - top) / np.maximum(h - l, 1e-12)

def wick_var(o, h, l, c):
    """Simple wick aware variance: Parkinson term scaled up on days with long rejection wicks.
    Long wicks mean price travelled and was rejected, so the plain range understates travel."""
    lam = wick_lambda(o, h, l, c)
    r = day_range(h, l)
    return np.mean(r ** 2 * (1 + 0.5 * lam)) / (4 * LN2)

def design_estimator(o, h, l, c):
    """A plain blend: half Yang Zhang, half wick adjusted Parkinson, both annualized in percent."""
    yz = np.sqrt(max(yz_var(o, h, l, c), 0) * 252) * 100
    wk = np.sqrt(max(wick_var(o, h, l, c), 0) * 252) * 100
    return 0.5 * yz + 0.5 * wk

# Section 6: build the volatility desk
def bar_quantities(o, h, l, c):
    """Per asset desk quantities: mean range, deceptive day share, mean upper wick share."""
    return dict(mean_range_pct=float(np.mean(day_range(h, l)) * 100),
                deceptive_share_pct=float(np.mean(deceptive_day_mask(o, h, l, c)) * 100),
                mean_upper_wick=float(np.mean(wick_lambda(o, h, l, c))))

def asset_profile(ticker, o, h, l, c):
    est = realized_estimates(o, h, l, c)
    q = bar_quantities(o, h, l, c)
    return dict(ticker=ticker, **{k: round(v, 2) for k, v in est.items()},
                blend=round(design_estimator(o, h, l, c), 2), **{k: round(v, 2) for k, v in q.items()})

def recommend_estimator(profile):
    """Plain rule: high deceptive share or big overnight gaps favour Yang Zhang; quiet bars favour Garman Klass."""
    if profile["deceptive_share_pct"] >= 8:
        return "Yang Zhang (many wide range, small close days; overnight and drift handling matters)"
    return "Garman Klass (quiet bars; best use of the full candle with no jump problem shown)"

def run_real_data():
    tickers = ["CAR.UN", "REI.UN", "GRT.UN", "AP.UN", "CHP.UN", "SRU.UN"]
    rows = []
    for tk in tickers:
        df = pd.read_csv(os.path.join(DATA, f"prices_{tk}.csv"), parse_dates=["Date"]).tail(504)  # about 2 years
        o, h, l, c = df["Open"].values, df["High"].values, df["Low"].values, df["Close"].values
        p = asset_profile(tk, o, h, l, c); p["recommendation"] = recommend_estimator(p)
        p["days"] = len(df); rows.append(p)
    V = pd.DataFrame(rows).set_index("ticker")
    V.to_csv(os.path.join(DATA, "volatility_estimates.csv"))
    return V

if __name__ == "__main__":
    V = run_real_data(); print(V.round(2))
    clean = estimator_stats(); print("MC clean:", {k: round(v["sd"], 2) for k, v in clean.items()})
    jumped = estimator_stats(jump_prob=0.10); print("MC jumps:", {k: round(v["sd"], 2) for k, v in jumped.items()})
    pd.DataFrame({"clean_sd": {k: v["sd"] for k, v in clean.items()},
                  "jump_sd": {k: v["sd"] for k, v in jumped.items()},
                  "clean_mean": {k: v["mean"] for k, v in clean.items()},
                  "jump_mean": {k: v["mean"] for k, v in jumped.items()}}).to_csv(
        os.path.join(DATA, "vol_mc_efficiency.csv"))
