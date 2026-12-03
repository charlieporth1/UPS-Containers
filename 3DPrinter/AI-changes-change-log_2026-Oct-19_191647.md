# AI Changes Log: Apple Thunderbolt Ethernet Troubleshooting

- **Timestamp**: `2026-Oct-19_191647`
- **System**: MacBook Pro (Retina, 15-inch, Mid 2015, `MacBookPro11,4`)
- **OS**: macOS Monterey 12.7.6 (Build 21H1320, Darwin Kernel 21.6.0)
- **Bootloader**: OpenCore v1.0.5 (Updated via OpenCore Legacy Patcher 3.0.0 on `/dev/disk0s1`)
- **Target Device**: Apple Thunderbolt to Gigabit Ethernet Adapter (Device ID `0x8003`, Vendor ID `0x1`, Firmware 5.5)

---

## 1. Diagnostic Findings

1. **Thunderbolt Bus Recognition**:
   - The Thunderbolt controller recognizes the adapter physically connected (tested in both Receptacle 1 and Receptacle 2).
   - The Ethernet RJ-45 link is physically active and blinking on the switch (confirming the physical Broadcom PHY is powered and linked at Layer 1/2).

2. **PCIe Tunnel Failure in IORegistry**:
   - The adapter's internal Thunderbolt controller (Intel Port Ridge DSL2210) enumerates its upstream bridge (`UPS0@0`) and downstream bridge (`pci-bridge@0`, bus `194:0:0`).
   - The downstream slot confirms presence (`IOPCIExpressSlotStatus = 0x40` / Presence Detect State active).
   - However, the PCIe link register reports `IOPCIExpressLinkStatus = 0x1011` (x1, 2.5 GT/s, but **Data Link Layer Link Active (DL_Active / bit 13) = 0**).
   - Because the PCIe Data Link layer never enters DL_Active, the internal Broadcom BCM57762 chip (`pci14e4,1682` / `ethernet@0`) on secondary bus 195 fails PCIe link training and is never instantiated.
   - The native macOS driver `AppleBCM5701Ethernet.kext` (which matches `pci14e4,1682` with `IOPCITunnelCompatible=1`) cannot bind because the underlying `IOPCIDevice` is absent at the hardware layer.

3. **macOS Network Configuration State**:
   - Orphaned service `Thunderbolt Ethernet` on stale interface `en8` was successfully deactivated via `networksetup`.
   - Bootloader was cleanly updated to OpenCore v1.0.5 with latest kext set.

---

## 2. Changes Applied

1. **2026-Oct-19 19:21:31**:
   - Disabled the stale orphaned `Thunderbolt Ethernet` service in macOS Network Preferences via `networksetup`:
     ```bash
     networksetup -setnetworkserviceenabled "Thunderbolt Ethernet" off
     ```
   - Status: Verified disabled (`(*) Thunderbolt Ethernet`).

2. **2026-Oct-19 19:22:27 - 19:33:00**:
   - User upgraded OpenCore-Patcher to version 3.0.0.
   - Rebuilt OpenCore v1.0.5 RELEASE for `MacBookPro11,4` and installed to `/dev/disk0s1` EFI partition.
   - Performed clean system reboot.

---

## 3. Post-Reboot Verification & Hardware Root Cause

1. **Bootloader Verification**:
   - OpenCore v1.0.5 EFI verified on disk.
2. **Thunderbolt & PCIe Verification**:
   - The adapter was re-inspected under clean boot conditions on Thunderbolt Port 2.
   - `system_profiler SPThunderboltDataType` reports the adapter connected and operational at 10 Gb/s.
   - IORegistry confirms `UPS0@0` and `pci-bridge@0` (`194:0:0(195:195)`).
   - **Crucial Hardware Diagnostic**: Inside the adapter, the PCIe link between the Intel Port Ridge controller and the Broadcom BCM57762 silicon fails to train (`DL_Active = 0`).
   - **Conclusion**: The Apple Thunderbolt to Gigabit Ethernet Adapter has an internal hardware failure on its PCIe transceiver / reference clock line connecting the two internal ICs. While the Broadcom PHY receives power (explaining the switch port activity), the chip is dead or disconnected at the internal PCIe interface.
