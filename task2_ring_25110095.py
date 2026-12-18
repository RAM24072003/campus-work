#!/usr/bin/env python3
"""7COM2008 Task 2 - Seven-switch university ring with ONOS.

Student ID: 25110095
TCP client: H2
TCP server: Server2 (172.16.0.8)
Allocated TCP port: 1153

Run ONOS first, ensure its OpenFlow port is reachable, then run:
    sudo ONOS_IP=<ONOS_IP_ADDRESS> python3 task2_ring_25110095.py

If ONOS is on this same machine, the default controller address is
127.0.0.1:6653. The ONOS forwarding application/rules must be active for
end-to-end host connectivity. The script does not fabricate test results.
"""

import os

from mininet.cli import CLI
from mininet.link import TCLink
from mininet.log import info, setLogLevel
from mininet.net import Mininet
from mininet.node import OVSKernelSwitch, RemoteController

STUDENT_ID = "25110095"
CONTROLLER_IP = os.environ.get("ONOS_IP", "127.0.0.1")
CONTROLLER_PORT = 6653
TCP_CLIENT = "H2"
TCP_SERVER = "Server2"
TCP_SERVER_IP = "172.16.0.8"
TCP_PORT = 1153
TEST_DURATION = 120

SWITCH_SPECS = [
    ("S_A", "0000000000000001"),
    ("S_B", "0000000000000002"),
    ("S_C", "0000000000000003"),
    ("S_D", "0000000000000004"),
    ("S_SERVER", "0000000000000005"),
    ("S_E", "0000000000000006"),
    ("S_F", "0000000000000007"),
]

HOST_SPECS = [
    ("H1", "172.16.0.1/16", "00:00:00:00:00:01", "S_A"),
    ("H2", "172.16.0.2/16", "00:00:00:00:00:02", "S_B"),
    ("H3", "172.16.0.3/16", "00:00:00:00:00:03", "S_C"),
    ("H4", "172.16.0.4/16", "00:00:00:00:00:04", "S_D"),
    ("H5", "172.16.0.5/16", "00:00:00:00:00:05", "S_E"),
    ("H6", "172.16.0.6/16", "00:00:00:00:00:06", "S_F"),
    ("Server1", "172.16.0.7/16", "00:00:00:00:00:07", "S_SERVER"),
    ("Server2", "172.16.0.8/16", "00:00:00:00:00:08", "S_SERVER"),
]

RING_LINKS = [
    ("S_A", "S_B"),
    ("S_B", "S_C"),
    ("S_C", "S_D"),
    ("S_D", "S_SERVER"),
    ("S_SERVER", "S_E"),
    ("S_E", "S_F"),
    ("S_F", "S_A"),
]


def build_network():
    net = Mininet(
        controller=None,
        switch=OVSKernelSwitch,
        link=TCLink,
        autoSetMacs=False,
        autoStaticArp=False,
    )

    try:
        info("*** Adding remote ONOS controller\n")
        net.addController(
            "onos", controller=RemoteController,
            ip=CONTROLLER_IP, port=CONTROLLER_PORT,
        )

        info("*** Adding seven OpenFlow 1.3 switches\n")
        switches = {}
        for name, dpid in SWITCH_SPECS:
            switches[name] = net.addSwitch(
                name, dpid=dpid, protocols="OpenFlow13", failMode="secure",
            )

        info("*** Adding six hosts and two servers\n")
        hosts = {}
        for name, ip, mac, _switch_name in HOST_SPECS:
            hosts[name] = net.addHost(name, ip=ip, mac=mac)

        info("*** Connecting hosts to their access switches\n")
        for name, _ip, _mac, switch_name in HOST_SPECS:
            net.addLink(
                hosts[name], switches[switch_name],
                cls=TCLink, bw=100, delay="1ms",
            )

        info("*** Creating seven-switch ring\n")
        for left, right in RING_LINKS:
            net.addLink(
                switches[left], switches[right],
                cls=TCLink, bw=100, delay="2ms",
            )

        info("*** Starting Mininet and connecting switches to ONOS\n")
        net.start()

        info("\n*** Assigned student configuration\n")
        info(f"    Student ID: {STUDENT_ID}\n")
        info(f"    ONOS controller: {CONTROLLER_IP}:{CONTROLLER_PORT}\n")
        info(f"    TCP client: {TCP_CLIENT}\n")
        info(f"    TCP server: {TCP_SERVER} ({TCP_SERVER_IP})\n")
        info(f"    TCP port: {TCP_PORT}; duration: {TEST_DURATION} seconds\n")

        info("\n*** Verification and test commands in the Mininet CLI\n")
        info("    nodes\n")
        info("    net\n")
        info("    pingall\n")
        info("    sh ovs-vsctl show\n")
        info("    Server2 iperf3 -s -p 1153 > /tmp/task2_iperf_server.log 2>&1 &\n")
        info("    H2 iperf3 -c 172.16.0.8 -p 1153 -t 120 -i 1\n")
        info("    Server2 cat /tmp/task2_iperf_server.log\n")
        info("\n*** ONOS GUI (if ONOS runs locally): http://127.0.0.1:8181/onos/ui\n")
        info(
            "*** Ensure ONOS has the required forwarding application/rules "
            "before interpreting pingall or throughput results.\n"
        )
        CLI(net)
    finally:
        info("*** Stopping Task 2 network\n")
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    build_network()
