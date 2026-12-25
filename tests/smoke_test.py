"""Check the development container's basic isolation and persistence mounts."""

import os
from pathlib import Path
import tempfile
import unittest


def mount_options(target):
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        fields = line.split()
        if fields[4] == target:
            return set(fields[5].split(","))
    raise AssertionError(f"Mount not found: {target}")


class EnvironmentTests(unittest.TestCase):
    def test_non_root(self):
        self.assertNotEqual(os.getuid(), 0)

    def test_read_only_mounts(self):
        self.assertIn("ro", mount_options("/"))
        self.assertIn("ro", mount_options("/firmware"))

    def test_workspace_is_writable(self):
        self.assertIn("rw", mount_options("/workspace"))
        with tempfile.TemporaryDirectory(dir="/workspace") as directory:
            output = Path(directory) / "smoke.txt"
            output.write_text("Kurobako", encoding="utf-8")
            self.assertEqual(output.read_text(encoding="utf-8"), "Kurobako")

    def test_no_external_network_interface(self):
        # Some kernels create inactive fallback tunnel devices even
        # in a network namespace configured with --network none.
        interfaces = Path("/sys/class/net")
        names = {interface.name for interface in interfaces.iterdir()}
        self.assertIn("lo", names)
        fallback_tunnels = {"tunl0", "ip6tnl0", "sit0"}
        self.assertFalse(names - {"lo"} - fallback_tunnels,
                         f"Unexpected interfaces: {names}")

        for name in names - {"lo"}:
            flags = int((interfaces / name / "flags").read_text().strip(), 16)
            self.assertFalse(flags & 0x1, f"{name} is administratively up")

        # No routes may use a non-loopback interface.
        ipv4_routes = Path("/proc/net/route").read_text().splitlines()[1:]
        for route in ipv4_routes:
            self.assertEqual(route.split()[0], "lo", route)

        ipv6_routes = Path("/proc/net/ipv6_route")
        if ipv6_routes.exists():
            for route in ipv6_routes.read_text().splitlines():
                self.assertEqual(route.split()[-1], "lo", route)

        ipv6_addresses = Path("/proc/net/if_inet6")
        if ipv6_addresses.exists():
            for address in ipv6_addresses.read_text().splitlines():
                self.assertEqual(address.split()[-1], "lo", address)

    def test_no_docker_socket(self):
        self.assertFalse(Path("/var/run/docker.sock").exists())

    def test_privilege_restrictions(self):
        status = dict(
            line.split(":", 1)
            for line in Path("/proc/self/status").read_text().splitlines()
            if ":" in line
        )
        self.assertEqual(int(status["CapEff"].strip(), 16), 0)
        self.assertEqual(status["NoNewPrivs"].strip(), "1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
