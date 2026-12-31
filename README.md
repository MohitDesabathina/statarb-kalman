# StatArb · Kalman Pairs Trading

Explore pairs trading with a cointegration screen and a changing hedge ratio estimated by a Kalman filter. Follow individual trades from signal to exit and compare gross returns with the result after fees.

[Implementation](engine.py) · [Tests](tests/test_trades.py) · [Specification](SPEC.md) · [Screenshot](docs/light.png) · [CI runs](https://github.com/MohitDesabathina/statarb-kalman/actions/workflows/ci.yml)

[Regression test](https://github.com/MohitDesabathina/statarb-kalman/blob/403a17b595fbef7e74bc141a3b8c758928840278/tests/test_trades.py#L17) · Inspect how fees and positions still open at the end affect the trade report.

> **Project history.** Published on GitHub in December 2026. The commit history includes reconstructed milestones. [Development notes](STATUS.md) explain the dates and the scope of the tests.

The Closed trades view shows entry, exit, reason, holding sessions, compounded gross and net return,
fee drag and the worst return relative to initial capital. The opening close incurs costs
but earns no earlier return. The closing observation includes both the last holding return
and the closing fee. The simulation assumes executable closes and omits borrow availability,
financing and market impact. Filtering past trades does not constitute a new backtest.

## Local installation

On Windows x64 run setup.bat online then run.bat. Open http://127.0.0.1:8814/ and stop with Ctrl+C. Run verify.bat fast or verify.bat full. For macOS use sh setup.sh online, sh run.sh and sh verify.sh full. Both macOS targets are unverified and depend on compatible wheels. Full checks require Chrome and Node 24.22.3 on PATH for the DevTools pipe. No Node package installation is needed.

For offline setup copy .tools/cache/runtime and .tools/cache/wheels from a verified installation on the same platform into matching paths in a fresh extraction and pass offline to setup. Setup verifies the archive before extraction, builds a virtual environment and installs from a hash-locked wheel cache. Run the PowerShell 7 release script from the project directory with -Online for clean source checks. It retains fresh installations, stage logs and hashes under .runtime.

Only save synthetic settings. Settings live in .runtime/scenario.db. Keep the loopback server private. Anyone with local access can modify settings. If a save conflicts, reload before retrying. Preserve a damaged settings file and use a fresh directory for recovery.

## Experiment

Set entry in tenths of a stationary standard deviation. Compare net and gross indices after changing cost per leg. Turnover is summed absolute change from drifted weights. Charge costs against post-return wealth. The target weight approximation ignores the small adjustment to traded volume from fees. The final 0–62 rows are omitted if there is no complete test window. Daily diagnostics include next side, prior hedge, innovation score, turnover and returns. No leverage above unit gross at rebalance, financing, borrow constraints, dividends or slippage model beyond the flat fee.

For local CSV use UTF-8, date first (YYYY-MM-DD), then 2–8 unique ASCII identifiers beginning with a letter (up to 15 characters), aligned prices between 1e-6 and 1e9. Use 315–1260 strictly ordered records under 500 KB. Missing sessions are treated as consecutive observations. Nothing is saved from the file.
