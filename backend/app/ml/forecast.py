from __future__ import annotations
import asyncio
from datetime import datetime

try:
    from prophet import Prophet
except ImportError:
    Prophet = None  # type: ignore[assignment,misc]


async def run_forecast(
    history: list[tuple[datetime, int]],
    periods: int = 16,
) -> list[dict]:
    return await asyncio.get_event_loop().run_in_executor(None, _forecast_sync, history, periods)


def _forecast_sync(history: list[tuple[datetime, int]], periods: int) -> list[dict]:
    import pandas as pd
    import app.ml.forecast as _mod

    _Prophet = _mod.Prophet
    if _Prophet is None:
        raise ImportError("prophet is not installed; install it with: pip install prophet")

    df = pd.DataFrame({"ds": [h[0] for h in history], "y": [float(h[1]) for h in history]})
    model = _Prophet(daily_seasonality=False, weekly_seasonality=False, yearly_seasonality=False)
    model.fit(df)
    future = model.make_future_dataframe(periods=periods, freq="15min")
    forecast = model.predict(future)
    tail = forecast.tail(periods)[["ds", "yhat", "yhat_lower", "yhat_upper"]]
    return tail.to_dict(orient="records")
