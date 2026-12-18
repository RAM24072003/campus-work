#!/usr/bin/env python3
"""7COM2008 Task 3 - Mininet cloud-services/NAT emulation.

Topology: H1 -- S1 -- S2 -- S3 -- H2, with NAT connected to S1.
Emulated subnet: 10.0.0.0/8
NAT gateway: 10.0.0.254
Cloud website: https://task3-cloud-website.onrender.com/

Run inside a Mininet installation:
    sudo python3 task3_mininet.py

The CLI opens after startup. Run the printed H1 ping/curl commands and
retain their real output as evidence. A website opening in the host browser
does not prove that H1 reached it through the emulated network.
"""

from mininet.cli import CLI
from mininet.log import info, setLogLevel
from mininet.net import Mininet
from mininet.nodelib import NAT
from mininet.node import OVSSwitch
from mininet.topo import Topo

WEBSITE_URL = "https://task3-cloud-website.onrender.com/"
H1_IP = "10.0.0.1/8"
H2_IP = "10.0.0.2/8"
NAT_IP = "10.0.0.254/8"


class CloudTopo(Topo):
    """Three-switch linear network with two hosts at its endpoints."""

    def build(self):
        s1 = self.addSwitch("s1", failMode="standalone")
        s2 = self.addSwitch("s2", failMode="standalone")
        s3 = self.addSwitch("s3", failMode="standalone")

        h1 = self.addHost(
            "h1", ip=H1_IP, defaultRoute="via 10.0.0.254",
        )
        h2 = self.addHost(
            "h2", ip=H2_IP, defaultRoute="via 10.0.0.254",
        )

        self.addLink(h1, s1)
        self.addLink(s1, s2)
        self.addLink(s2, s3)
        self.addLink(s3, h2)


def run():
    net = Mininet(
        topo=CloudTopo(), switch=OVSSwitch,
        controller=None, autoSetMacs=True,
    )

    try:
        info("*** Adding NAT gateway connected to the first switch\n")
        nat = net.addNAT(
            name="nat0", ip=NAT_IP, connect=True, inNamespace=False,
        )

        info("*** Starting Task 3 cloud-services emulation\n")
        net.start()
        nat.configDefault()

        info("*** Network inventory\n")
        info(f"    H1: {H1_IP}\n")
        info(f"    H2: {H2_IP}\n")
        info(f"    NAT gateway: {NAT_IP}\n")
        info("    Switches: s1, s2, s3\n")
        info(f"    Website: {WEBSITE_URL}\n")

        info("\n*** Initial H1-to-H2 connectivity test\n")
        net.ping([net.get("h1"), net.get("h2")])

        info("\n*** Commands to run in the Mininet CLI\n")
        info("    h1 ip route\n")
        info("    h1 ping -c 4 10.0.0.2\n")
        info("    h1 ping -c 4 1.1.1.1\n")
        info(f"    h1 curl -I --max-time 30 {WEBSITE_URL}\n")
        info(f"    h1 curl -L --max-time 30 {WEBSITE_URL}\n")
        info(
            "*** Capture the actual H1 terminal output. External access can "
            "depend on the host's internet connection, firewall and NAT setup.\n"
        )
        CLI(net)
    finally:
        info("*** Stopping Task 3 network\n")
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    run()
