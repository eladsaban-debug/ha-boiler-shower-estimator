import datetime as dt
from pathlib import Path
import unittest

import yaml
from jinja2 import Environment


class Estimator(unittest.TestCase):
    def setUp(self):
        p = Path(__file__).resolve().parents[1] / "packages" / "boiler_shower_estimator.yaml"
        self.package = yaml.safe_load(p.read_text())
        sensor = self.package["template"][0]["sensor"][0]
        env = Environment()
        env.filters["float"] = lambda a, default=0: self.as_float(a, default)
        self.template = env.from_string(sensor["state"])
        self.availability = env.from_string(sensor["availability"])
        self.values = {
            "bwe_cloud_cover": 0, "bwe_uv_max": 7, "bwe_heating_minutes": 0,
            "bwe_used_showers": 0, "bwe_carryover_showers": 1,
            "bwe_sunny_showers": 5, "bwe_showers_per_heat_hour": 4, "bwe_estimate_cap": 8,
            "bwe_weather_sample_available": "on", "bwe_rained_today": "off",
        }

    @staticmethod
    def as_float(x, default):
        try:
            return float(x)
        except (TypeError, ValueError):
            return default

    def context(self, hour=16, minute=0):
        def states(key):
            return str(self.values.get(key.split(".", 1)[-1], "unknown"))
        return dict(states=states, is_state=lambda key, value: states(key) == value,
                    has_value=lambda key: states(key) not in ("unknown", "unavailable"),
                    now=lambda: dt.datetime(2026, 1, 1, hour, minute))

    def estimate(self, hour=16, minute=0):
        return float(self.template.render(**self.context(hour, minute)))

    def test_sunny_day_ramp(self):
        self.assertEqual([self.estimate(h) for h in (8, 10, 13, 16, 22)], [1, 1, 3.5, 6, 6])

    def test_rain_low_uv_and_cloud(self):
        self.values.update(bwe_cloud_cover=40, bwe_uv_max=2, bwe_rained_today="on")
        self.assertEqual(self.estimate(), 1.5)

    def test_electric_heating_and_usage(self):
        self.values.update(bwe_heating_minutes=30, bwe_used_showers=1)
        self.assertEqual(self.estimate(10), 2.0)

    def test_bounds(self):
        self.values.update(bwe_heating_minutes=180)
        self.assertEqual(self.estimate(), 8)
        self.values.update(bwe_used_showers=99)
        self.assertEqual(self.estimate(), 0)

    def test_no_sample_defaults_to_half_cloud(self):
        self.values.update(bwe_weather_sample_available="off")
        self.assertEqual(self.estimate(), 3.5)

    def test_waits_for_initial_calibration_and_valid_required_inputs(self):
        self.assertEqual(self.availability.render(**self.context()), "True")
        self.values.update(bwe_heating_minutes="unavailable")
        self.assertEqual(self.availability.render(**self.context()), "False")
        self.values.update(bwe_heating_minutes=0, bwe_sunny_showers=0, bwe_showers_per_heat_hour=0)
        self.assertEqual(self.availability.render(**self.context()), "False")

    def test_package_has_no_hardware_controls(self):
        self.assertEqual(set(self.package), {"input_number", "input_boolean", "template"})


if __name__ == "__main__":
    unittest.main()
