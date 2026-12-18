#!/usr/bin/env python3
"""7COM2008 Task 1 - Mininet-WiFi emulation.

Student ID / SSID / WPA2 passphrase: 25110095
Allocated UDP port: 5609

Topology: AP1 and AP2 are connected by a wired backhaul. STA1 moves from
AP1's coverage area towards AP2. The UDP station is placed near AP2.

Run inside a Mininet-WiFi installation:
    sudo python3 task1_wifi_25110095.py

The script creates the topology and opens the Mininet-WiFi CLI. The UDP
iperf3 server/client commands are printed for manual execution; results are
not generated automatically and must be captured from a real run.
"""

from mininet.log import info, setLogLevel
from mininet.node import Controller
from mininet.link import TCLink
from mn_wifi.net import Mininet_wifi
from mn_wifi.node import OVSKernelAP
from mn_wifi.cli import CLI

STUDENT_ID = "25110095"
UDP_PORT = 5609
STA1_IP = "192.168.10.1/24"
UDP_IP = "192.168.10.2/24"
STA1_POSITION = "15,50,0"
STA1_DESTINATION = "85,50,0"
UDP_POSITION = "90,20,0"


def build_network():
    net = Mininet_wifi(
        controller=Controller,
        accessPoint=OVSKernelAP,
        link=TCLink,
        autoAssociation=True,
    )

    try:
        info("*** Creating controller\n")
        c0 = net.addController("c0")

        info("*** Creating access points\n")
        ap1 = net.addAccessPoint(
            "ap1", cls=OVSKernelAP, ssid=STUDENT_ID, mode="g", channel="1",
            position="10,50,0", range=45,
            mac="02:00:00:00:00:01", encrypt="wpa2", passwd=STUDENT_ID,
            failMode="standalone",
        )
        ap2 = net.addAccessPoint(
            "ap2", cls=OVSKernelAP, ssid=STUDENT_ID, mode="g", channel="6",
            position="90,50,0", range=45,
            mac="02:00:00:00:00:02", encrypt="wpa2", passwd=STUDENT_ID,
            failMode="standalone",
        )

        info("*** Creating wireless stations\n")
        sta1 = net.addStation(
            "sta1", ip=STA1_IP, mac="02:00:00:00:00:03",
            position=STA1_POSITION,
        )
        udp = net.addStation(
            "udp", ip=UDP_IP, mac="02:00:00:00:00:04",
            position=UDP_POSITION,
        )

        info("*** Configuring wireless nodes and AP backhaul\n")
        net.configureWifiNodes()
        # Wired AP-to-AP backhaul, as specified by the supplied topology.
        net.addLink(ap1, ap2, cls=TCLink, bw=100, delay="2ms")
        net.plotGraph(max_x=100, max_y=100)

        info("*** Building and starting network\n")
        net.build()
        c0.start()
        ap1.start([c0])
        ap2.start([c0])

        info("\n*** Task 1 assigned configuration\n")
        info(f"    Student ID / SSID: {STUDENT_ID}\n")
        info(f"    UDP port: {UDP_PORT}\n")
        info(f"    STA1: {STA1_IP}; initial position {STA1_POSITION}\n")
        info(f"    UDP station: {UDP_IP}; position {UDP_POSITION}\n")
        info("    AP1 channel 1; AP2 channel 6; WPA2 enabled\n")

        # The Mininet-WiFi mobility scheduler runs while the CLI is active.
        # The station is scheduled to move from the AP1 side to the AP2 side.
        info("*** Scheduling STA1 movement from AP1 towards AP2 (10s-20s)\n")
        net.startMobility(
            time=0, model="RandomWalk", max_x=100, max_y=100,
            min_v=1, max_v=5,
        )
        net.mobility(sta1, "start", time=10, position=STA1_POSITION)
        net.mobility(sta1, "stop", time=20, position=STA1_DESTINATION)
        net.stopMobility(time=21)

        info("\n*** Commands to run in the Mininet-WiFi CLI\n")
        info("    sta1 iw dev sta1-wlan0 link\n")
        info("    sta1 ping -c 10 192.168.10.2\n")
        info("    udp ping -c 10 192.168.10.1\n")
        info("    xterm sta1 udp\n")
        info(f"    On UDP xterm: iperf3 -s -p {UDP_PORT}\n")
        info(
            f"    On STA1 xterm: iperf3 -c 192.168.10.2 -u "
            f"-b 10M -t 120 -i 1 -p {UDP_PORT}\n"
        )
        info("    Recheck association after movement: sta1 iw dev sta1-wlan0 link\n")
        info("\n*** Entering CLI. Run the tests above and record actual output.\n")
        CLI(net)
    finally:
        info("*** Stopping Task 1 network\n")
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    build_network()
