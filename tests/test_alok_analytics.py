from datetime import datetime
import pytest
from pydantic import ValidationError
from src.validators import DataQualityError, SoilDataInput, WeatherDataInput, inspect_image
from src.modules.profit_analysis import CostBreakdown, ProfitAnalysisInput, analyze_profit
from tests.benchmarks.benchmark_metrics import classification_metrics, regression_metrics

def test_soil_and_weather_validation():
    SoilDataInput(ph=6.5, nitrogen_ppm=80, phosphorus_ppm=30, potassium_ppm=100, moisture_pct=40)
    with pytest.raises(ValidationError): SoilDataInput(ph=15, nitrogen_ppm=80, phosphorus_ppm=30, potassium_ppm=100, moisture_pct=40)
    with pytest.raises(ValidationError): WeatherDataInput(temperature_c=20, humidity_pct=110, rainfall_mm=1, wind_speed_kph=4, observed_at=datetime.now())

def test_image_validation_rejects_invalid_bytes():
    with pytest.raises(DataQualityError): inspect_image(b"not an image")

def test_profit_scenario_math():
    result = analyze_profit(ProfitAnalysisInput(crop_name="Wheat", area_acres=2, yield_quintals_per_acre=20, price_per_quintal_inr=2000, costs=CostBreakdown(seed=1000, fertilizer=2000, labour=3000)))
    assert result["traditional"]["revenue_inr"] == 80000
    assert result["traditional"]["cost_inr"] == 6000
    assert result["traditional"]["profit_inr"] == 74000
    assert result["ai_assisted"]["profit_inr"] > result["traditional"]["profit_inr"]

def test_benchmark_metrics():
    assert regression_metrics([1,2,3], [1,2,4])["mae"] == pytest.approx(1/3)
    assert classification_metrics([0,1,1], [0,1,0])["accuracy"] == pytest.approx(2/3)
