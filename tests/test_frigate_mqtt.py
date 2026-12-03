import unittest

from opensearchwatch.frigate_mqtt import map_message


class FrigateMqttMappingTests(unittest.TestCase):
    def test_motion_on_maps_to_generic_motion(self):
        self.assertEqual(
            map_message("frigate/front_gate/motion", b"ON"),
            {"event_type": "motion", "device_id": "front_gate"},
        )

    def test_motion_off_is_ignored(self):
        self.assertIsNone(map_message("frigate/front_gate/motion", b"OFF"))

    def test_detect_health_maps_to_device_status(self):
        self.assertEqual(
            map_message("frigate/driveway/status/detect", b"offline"),
            {"event_type": "device_offline", "device_id": "driveway"},
        )
        self.assertEqual(
            map_message("frigate/driveway/status/detect", b"online"),
            {"event_type": "device_online", "device_id": "driveway"},
        )

    def test_object_and_private_topics_are_ignored(self):
        for topic in (
            "frigate/events",
            "frigate/tracked_object_update",
            "frigate/front_gate/person",
            "frigate/front_gate/person/snapshot",
            "frigate/front_gate/face",
            "frigate/front_gate/lpr",
            "frigate/reviews",
        ):
            self.assertIsNone(map_message(topic, b'{"name":"example"}'))

    def test_invalid_camera_id_is_ignored(self):
        self.assertIsNone(map_message("frigate/../motion", b"ON"))

    def test_custom_topic_prefix(self):
        self.assertEqual(
            map_message("home_nvr/garage/motion", b"ON", "home_nvr"),
            {"event_type": "motion", "device_id": "garage"},
        )


if __name__ == "__main__":
    unittest.main()
