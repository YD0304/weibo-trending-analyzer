import pytest
from unittest.mock import MagicMock, patch
import pandas as pd
from datetime import datetime, timezone


async def test_run_forecast_returns_list():
    mock_model = MagicMock()
    future_df = pd.DataFrame({"ds": [datetime(2026, 12, 13, 1, tzinfo=timezone.utc)]})
    forecast_df = pd.DataFrame({
        "ds": future_df["ds"],
        "yhat": [1_200_000.0],
        "yhat_lower": [1_000_000.0],
        "yhat_upper": [1_400_000.0],
    })
    mock_model.make_future_dataframe.return_value = future_df
    mock_model.predict.return_value = forecast_df

    with patch("app.ml.forecast.Prophet", return_value=mock_model):
        from app.ml.forecast import run_forecast
        history = [
            (datetime(2026, 12, 13, h, tzinfo=timezone.utc), 1_000_000 + h * 10_000)
            for h in range(10)
        ]
        result = await run_forecast(history, periods=1)

    assert isinstance(result, list)
    assert len(result) == 1
    assert "ds" in result[0]
    assert "yhat" in result[0]
