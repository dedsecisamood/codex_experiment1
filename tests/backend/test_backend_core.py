import math
import unittest

from services.telemetry.mavlink_parser import parse_mavlink_message
from services.telemetry.mission_engine import MissionEngine, MissionValidationError
from services.telemetry.models import default_aircraft_state, now_ms
from services.telemetry.safety_monitor import SafetyMonitor


class FakeMessage:
    def __init__(self, msg_type, **values):
        self._msg_type = msg_type
        for key, value in values.items():
            setattr(self, key, value)

    def get_type(self):
        return self._msg_type


class ParserTests(unittest.TestCase):
    def test_attitude_and_position_are_normalized(self):
        state = default_aircraft_state()
        parse_mavlink_message(FakeMessage("ATTITUDE", roll=math.pi / 2, pitch=0.1, yaw=0.2), state)
        parse_mavlink_message(
            FakeMessage("GLOBAL_POSITION_INT", lat=227010000, lon=903535000, relative_alt=123000, hdg=9123),
            state,
        )

        self.assertAlmostEqual(state["attitude"]["rollDeg"], 90.0, places=2)
        self.assertAlmostEqual(state["position"]["lat"], 22.701, places=4)
        self.assertAlmostEqual(state["position"]["lon"], 90.3535, places=4)
        self.assertAlmostEqual(state["position"]["relativeAltM"], 123.0, places=2)
        self.assertAlmostEqual(state["position"]["headingDeg"], 91.23, places=2)

    def test_dual_gps_messages_update_separate_slots(self):
        state = default_aircraft_state()
        parse_mavlink_message(FakeMessage("GPS_RAW_INT", fix_type=4, satellites_visible=14, eph=80), state)
        parse_mavlink_message(FakeMessage("GPS2_RAW", fix_type=3, satellites_visible=10, eph=140), state)

        self.assertEqual(state["gps"]["primaryFix"], 4)
        self.assertEqual(state["gps"]["secondaryFix"], 3)
        self.assertEqual(state["gps"]["secondarySatellites"], 10)


class SafetyMonitorTests(unittest.TestCase):
    def test_low_battery_and_bad_gps_raise_alerts(self):
        state = default_aircraft_state()
        state["connected"] = True
        state["links"]["lastHeartbeatMs"] = now_ms()
        state["power"]["remainingPct"] = 14
        state["gps"]["primaryFix"] = 1
        state["gps"]["primarySatellites"] = 4

        alerts = SafetyMonitor().evaluate(state)
        ids = {alert["id"] for alert in alerts}

        self.assertIn("battery-critical", ids)
        self.assertIn("gps-fix", ids)
        self.assertIn("gps-satellites", ids)

    def test_stale_heartbeat_is_critical(self):
        state = default_aircraft_state()
        state["connected"] = True
        state["links"]["lastHeartbeatMs"] = now_ms() - 10000

        alerts = SafetyMonitor().evaluate(state)

        self.assertIn("telemetry-stale", {alert["id"] for alert in alerts})


class MissionEngineTests(unittest.TestCase):
    def test_mission_accepts_safe_waypoints(self):
        mission = [
            {"id": "1", "seq": 0, "command": "TAKEOFF", "lat": 22.701, "lon": 90.3535, "altM": 80},
            {"id": "2", "seq": 1, "command": "WAYPOINT", "lat": 22.702, "lon": 90.3545, "altM": 120},
        ]

        result = MissionEngine().upload(mission, home=(22.701, 90.3535))

        self.assertTrue(result["accepted"])
        self.assertEqual(result["count"], 2)

    def test_payload_requires_safe_altitude(self):
        mission = [
            {
                "id": "p1",
                "seq": 0,
                "command": "PAYLOAD",
                "lat": 22.701,
                "lon": 90.3535,
                "altM": 20,
                "payloadAction": "RELEASE_PAYLOAD",
            }
        ]

        with self.assertRaises(MissionValidationError):
            MissionEngine().upload(mission, home=(22.701, 90.3535))


if __name__ == "__main__":
    unittest.main()

