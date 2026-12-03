
from tkinter import *
import subprocess
import ipaddress
#from signal import pause
#from gpiozero import Button as GpioButton

rasp = False

def raspi_init():
    global KEY1_PIN, KEY2_PIN, KEY3_PIN
    KEY1_PIN, KEY2_PIN, KEY3_PIN = 12, 16, 18
    global btn1, btn2, btn3
    btn1 = GpioButton(KEY1_PIN, pull_up=True, bounce_time=0.05)
    btn2 = GpioButton(KEY2_PIN, pull_up=True, bounce_time=0.05)
    btn3 = GpioButton(KEY3_PIN, pull_up=True, bounce_time=0.05)

root = Tk()
root.attributes("-fullscreen", True)

monitor = False
wlanInterface = "wlan0"
selected = 0

root.configure(bg="#111111")
root.title("PiUi")
root.geometry("320x240")
root.resizable(False, False)

Output = Label(
    root,
    text="OUTPUT",
    font=("arial", 20, "bold"),
    bg="#111111",
    fg="white",
    justify=LEFT,
    wraplength=650
)

def chngeInterface():
    global wlanInterface
    if wlanInterface == "wlan0":
        wlanInterface = "wlan1"
        Output.configure(text="Interface is now: wlan1")
    elif wlanInterface == "wlan1":
        wlanInterface = "wlan0"
        Output.configure(text="Interface is now: wlan0")
    print(f"Selected interface: {wlanInterface}")

def shutdown():
    countdown(15)

def bleScan():
    Output.configure(text="Scanning...")
    subprocess.run(["bluetoothctl", "--timeout", "5", "scan", "on"], capture_output=True)
    res = subprocess.run(["bluetoothctl", "devices"], capture_output=True, text=True)

    lines = []

    for line in res.stdout.splitlines():
        parts = (line.split(" ", 2) + [""] * 3)[:3]
        _, mac, name = parts

        if mac:
            lines.append(
                f"{mac} {name or '<unknown>'}"
            )
    
    Output.configure(
        text="\n".join(lines[:7]) or "No devices found"
    )
    

def countdown(seconds):
    if seconds > 0:
        Output.configure(text=f"System will power off in {seconds}...")
        root.after(1000, lambda: countdown(seconds - 1))
    else:
        Output.configure(text="Shutdown!")
        root.after(500, lambda: subprocess.Popen(
            ["shutdown", "-h", "now"]
        ))


def tglMonitor():
    global monitor

    if not monitor:
        result = subprocess.run(
            ["sudo", "airmon-ng", "start", wlanInterface],
            capture_output=True,
            text=True
        )
        monitor = True
        Output.configure(text="monitor mode enabled")
    else:
        result = subprocess.run(
            ["sudo", "airmon-ng", "stop", wlanInterface + "mon"],
            capture_output=True,
            text=True
        )
        monitor = False
        Output.configure(text="monitor mode disabled")


def prescanWifi():
    Output.configure(text="Scanning...")
    root.update_idletasks()
    WiFiScan()

def prescanBle():
    Output.configure(text="Scanning...")
    root.update_idletasks()
    bleScan()

def prescanLocal():
    Output.configure(text="Scanning...")
    root.update_idletasks()
    LocalScan()


def WiFiScan():
    try:
        res = subprocess.run(
            [
                "nmcli", "-t",
                "-f", "IN-USE,SSID,SIGNAL,SECURITY",
                "dev", "wifi", "list"
            ],
            capture_output=True,
            text=True,
            check=True
        )

        lines = []

        for line in res.stdout.splitlines():
            parts = (line.split(":") + [""] * 4)[:4]
            in_use, ssid, signal, security = parts

            lines.append(
                f"{in_use} {ssid or '<hidden>'} "
                f"({signal}%) [{security}]"
            )

        Output.configure(
            text="\n".join(lines) or "No networks found"
        )

    except subprocess.CalledProcessError as e:
        Output.configure(text=f"WiFi scan failed:\n{e.stderr}")


def LocalScan():
    Output.configure(text="Scanning...")
    try:
        res = subprocess.run(
            ["sudo", "arp-scan", "--localnet"],
            capture_output=True,
            text=True,
            check=True
        )

        lines = []

        for line in res.stdout.splitlines():
            parts = line.split("\t")

            if len(parts) < 2:
                continue

            ip = parts[0].strip()
            mac = parts[1].strip()

            try:
                ipaddress.IPv4Address(ip)
            except ValueError:
                continue

            lines.append(f"{ip} | {mac}")

        Output.configure(
            text="\n".join(lines[:7]) or "No hosts found"
        )

    except subprocess.CalledProcessError as e:
        Output.configure(text=f"Local scan failed:\n{e.stderr}")


def back(event=None):
    Output.configure(text="OUTPUT")
    return "break"

def beserk():
    Output.configure(text="Attacking random AP!")
    subprocess.Popen(["sudo", "mdk3", wlanInterface + "mon", "a"])

Header = Label(
    root,
    text="PiUi",
    font=("arial", 60, "bold"),
    bg="#111111",
    fg="#c084e3"
)

MonitorToggle = Button(
    root,
    text="MONITOR",
    font=("arial", 40, "bold"),
    command=tglMonitor,
    bg="#111111",
    fg="white",
    bd=0,
    highlightthickness=0
)

ShtdwnBtn = Button(
    root,
    text="SHUTDOWN",
    font=("arial", 40, "bold"),
    command=shutdown,
    bg="#111111",
    fg="white",
    bd=0,
    highlightthickness=0
)

ScanBtn = Button(
    root,
    text="WIFIS",
    font=("arial", 60, "bold"),
    command=prescanWifi,
    bg="#111111",
    fg="white",
    bd=0,
    highlightthickness=0
)

LocalBtn = Button(
    root,
    text="LOCAL",
    font=("arial", 60, "bold"),
    command=prescanLocal,
    bg="#111111",
    fg="white",
    bd=0,
    highlightthickness=0
)

Outputlabel = Label(
    root,
    text="OUTPUT:",
    font=("arial", 60, "bold"),
    bg="#111111",
    fg="white"
)

Beserk = Button(
    root,
    text="BESERK",
    font=("arial", 60, "bold"),
    command=beserk,
    bg="#111111",
    fg="white",
    bd=0,
    highlightthickness=0
)

Ble = Button(
    root,
    text="BLE",
    font=("arial", 60, "bold"),
    command=prescanBle,
    bg="#111111",
    fg="white",
    bd=0,
    highlightthickness=0
)

InterfaceChange = Button(
    root,
    text="INTERFACE",
    font=("arial", 40, "bold"),
    command=chngeInterface,
    bg="#111111",
    fg="white",
    bd=0,
    highlightthickness=0
)



Header.place(relx=0.025, rely=0.05, anchor=W)

ShtdwnBtn.place(relx=1, rely=0.85, anchor=E)

MonitorToggle.place(relx=1, rely=0.95, anchor=E)

ScanBtn.place(relx=0, rely=0.2, anchor=W)

LocalBtn.place(relx=0, rely=0.3, anchor=W)

Output.place(relx=0.7, rely=0.1, anchor=N)

Beserk.place(relx=0, rely=0.4, anchor=W)

Ble.place(relx=0.3, rely=0.2, anchor=W)

Outputlabel.place(relx=0.7, rely=0.05, anchor=CENTER)

InterfaceChange.place(relx=1, rely=0.75, anchor=E)


buttons = [
    ShtdwnBtn,
    MonitorToggle,
    ScanBtn,
    LocalBtn,
    Beserk,
    Ble,
    InterfaceChange
]


def update_selection():
    for index, button in enumerate(buttons):

        if index == selected:
            button.configure(
                bg="#c084e3",
                fg="#111111",
                activebackground="#c084e3",
                activeforeground="#111111",
                relief=SOLID,
                bd=4,
                highlightthickness=2,
                highlightbackground="white"
            )

        else:
            button.configure(
                bg="#111111",
                fg="white",
                activebackground="#333333",
                activeforeground="white",
                relief=FLAT,
                bd=0,
                highlightthickness=0
            )


def move_down(event=None):
    global selected

    selected = (selected + 1) % len(buttons)

    update_selection()

    return "break"


def move_up(event=None):
    global selected

    selected = (selected - 1) % len(buttons)

    update_selection()

    return "break"


def select_button(event=None):
    buttons[selected].invoke()

    return "break"



root.bind_all("<Down>", move_down)
root.bind_all("<Up>", move_up)
root.bind_all("<Return>", select_button)
root.bind_all("<Escape>", back)

#btn1.when_pressed = lambda: root.after(0, move_down)
#btn2.when_pressed = lambda: root.after(0, move_up)
#btn3.when_pressed = lambda: root.after(0, select_button)

if rasp == True:
    raspi_init()

update_selection()

root.mainloop()
