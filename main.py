from tkinter import *
import subprocess
import re
import time
import ipaddress

root = Tk()

monitor = False

wlanInterface = "wlan0"

def shutdown():
    i = 15
    while not i == 0:
        Output.configure(text=f"System will power off in {i}...")
        Output.update_idletasks()
        time.sleep(1)
        i -= 1
    Output.configure(text="SHUTDOWN!")
    Output.update_idletasks()
    time.sleep(0.5)
    subprocess.Popen(["shutdown", "-h", "now"])

def tglMonitor():
    global wlanInterface
    global monitor
    if not monitor:
        subprocess.Popen(["sudo", "airmon-ng", "start", wlanInterface])
        monitor = True
    elif monitor:
        subprocess.Popen(["sudo", "airmon-ng", "stop", wlanInterface + "mon"])
        monitor = False

def prescan():
    Output.configure(text="SCANNING...")
    Output.update_idletasks()
    WiFiScan()

def WiFiScan():
    res = subprocess.run(
        ["nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "dev", "wifi", "list"],
        capture_output=True,
        text=True,
        check=True,
    )
    lines = []
    for line in res.stdout.splitlines():
        in_use, ssid, signal, security = (line.split(":") + [""] * 4)[:4]
        lines.append(f"{in_use} {ssid or '<hidden>'} ({signal}%) [{security}]")

    output_str = "\n".join(lines)
    Output.configure(text=output_str)

def LocalScan():
    res = subprocess.run(
        ["sudo", "arp-scan", "--localnet"],
        capture_output=True,
        text=True,
        check=True,
    )
    lines = []
    for line in res.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        ip = parts[0].strip()
        mac = parts[1].strip()
        vendor = parts[2].strip() if len(parts) > 2 else "Unknown"
        try:
            ipaddress.IPv4Address(ip)
        except ValueError:
            continue
        lines.append(f"{ip} | {mac}")

    output_str = "\n".join(lines[:7]) or "No hosts found"
    Output.configure(text=output_str)


Header = Label(root, text="PiUi", font=("arial", 60, "bold"))
ShtdwnBtn = Button(root, text="SHUTDOWN", font=("arial", 60, "bold"), command=shutdown, bg="#111111", fg="white", bd=0, highlightthickness=0)
MonitorToggle = Button(root, text="MONITOR", font=("arial", 40, "bold"), command=tglMonitor, bg="#111111", fg="white", bd=0, highlightthickness=0)
ScanBtn = Button(root, text="WIFIS", font=("arial", 60, "bold"), command=prescan, bg="#111111", fg="white", bd=0, highlightthickness=0)
Output = Label(root, text="OUTPUT", font=("arial", 20, "bold"))
Outputlabel = Label(root, text="OUTPUT:", font=("arial", 60, "bold"))
LocalBtn = Button(root, text="LOCAL", font=("arial", 60, "bold"), command=LocalScan, bg="#111111", fg="white", bd=0, highlightthickness=0)

Header = Label(root, text="PiUi", font=("arial", 60, "bold"))
ShtdwnBtn = Button(root, text="SHUTDOWN", font=("arial", 60, "bold"), command=shutdown, bg="#111111", fg="white", bd=0, highlightthickness=0)
MonitorToggle = Button(root, text="MONITOR", font=("arial", 40, "bold"), command=tglMonitor, bg="#111111", fg="white", bd=0, highlightthickness=0)
ScanBtn = Button(root, text="WIFIS", font=("arial", 60, "bold"), command=WiFiScan, bg="#111111", fg="white", bd=0, highlightthickness=0)
Output = Label(root, text="OUTPUT", font=("arial", 40, "bold"))

root.configure(bg="#111111")
Header.configure(bg="#111111", fg="#c084e3")
Output.configure(bg="#111111", fg="white")
Outputlabel.configure(bg="#111111", fg="white")

Header.place(relx=0, rely=0.05, anchor=W)
ShtdwnBtn.place(relx=0, rely=0.85, anchor=W)
MonitorToggle.place(relx=1, rely=0.85, anchor=E)
ScanBtn.place(relx=0, rely=0.2, anchor=W)
LocalBtn.place(relx=0, rely=0.3, anchor=W)
Output.place(relx=0.7, rely=0.1, anchor=N)
Outputlabel.place(relx=0.7, rely=0.05, anchor=CENTER)

root.title("PiUi")
root.geometry("1920x1080")
root.resizable(False, False)
root.mainloop()
