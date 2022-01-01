# Spread lab · Kalman pairs

Synthetic pairs research with Python, NumPy, statsmodels and Streamlit. No connection to a trading service, leverage or profitability claim. Include an optional session-only CSV of positive aligned prices.

## Scope and acceptance

1. Seed a panel with two cointegrated pairs and independent decoys. Screen all unordered pairs on each trailing 252-observation training window with one fixed regression orientation per pair. Use Engle–Granger with an intercept and a fixed lag, then Benjamini–Hochberg over the full family. Display raw and adjusted p values and known labels for synthetic data. Select the strongest eligible pair only from the training period. Remain flat if none passes.
2. Estimate a static intercept and slope on training log levels, initialize a two-state Kalman filter, then use prior hedge ratios for each out-of-sample innovation. Update only after seeing the new pair. Fit discrete AR(1) mean reversion to the training residuals and derive OU equilibrium mean, stationary standard deviation and half-life. Reject unstable or degenerate fits. Record trade entry and exit bands and a time stop. This approximation assumes discrete training equilibrium carries over to the adaptive residual.
3. Walk forward in disjoint 63-day evaluation windows. A signal formed at a close takes exposure only to the next return. Normalize gross absolute weights to one, track drift before rebalancing, charge both legs including liquidation, and never carry positions across a selection boundary. Compare gross and net paths. Include flat windows and rejected pairs. Test future perturbations, ties, filter covariance, costs and planted and decoy panels. Explain selection bias and model limitations.
4. Local CSV processing rejects non-finite prices, duplicate names, missing dates, inconsistent rows and bad order. Do not persist uploads. Save only synthetic controls in revisioned SQLite. Reject unsafe stores, check concurrent writes, abrupt exits, keyboard save, launcher restart, mobile width and light/dark screenshots. Expose diagnostics and downloadable out-of-sample series.
5. Retain a populated benchmark with raw timings, hardware and percentiles. Hash-lock runtime and wheels, record dependency scans, licenses and accurate platform support, verify clean Windows installations and deterministic ZIP. Fast limit 60 s. macOS remains unverified until run.

## Self-review

A full-sample screen leaks future observations. Each refit must freeze the candidate family and training length before choosing the next pair. Within-window BH adjustment cannot correct repeated strategy experimentation or multiple overlapping windows. Report false positives and losses without implying investability.
