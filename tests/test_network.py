import json
import unittest

from xboxnetbridge.network import NetworkProfile, validate_dns_servers


class NetworkTests(unittest.TestCase):
    def test_dhcp_profile_is_portable_json(self):
        payload = json.loads(NetworkProfile().to_json())
        self.assertEqual(payload["mode"], "dhcp")

    def test_dns_validation(self):
        results = validate_dns_servers(["1.1.1.1", "not-an-ip"])
        self.assertTrue(results[0][1])
        self.assertFalse(results[1][1])


if __name__ == "__main__":
    unittest.main()

