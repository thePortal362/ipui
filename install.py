from pathlib import Path
import subprocess

KEYRING_PATH = Path("/usr/share/keyrings/kali-archive-keyring.gpg")
SOURCES_PATH = Path("/etc/apt/sources.list.d/kali.sources")
PREFS_PATH = Path("/etc/apt/preferences.d/kali.pref")

KALI_SOURCES = """\
Types: deb
URIs: http://http.kali.org/kali
Suites: kali-rolling
Components: main contrib non-free non-free-firmware
Signed-By: /usr/share/keyrings/kali-archive-keyring.gpg
"""

KALI_PREF = """\
Package: *
Pin: release a=kali-rolling
Pin-Priority: 100
"""


def run_cmd(args: list[str], input_text: str | None = None) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        args,
        input=input_text,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(args)}\n"
            f"stderr: {result.stderr.strip()}"
        )
    return result


def write_root_file(path: Path, content: str) -> None:
    run_cmd(["mkdir", "-p", str(path.parent)])
    run_cmd(["tee", str(path)], input_text=content)


def add_kali_repo(package_name: str | None = None) -> None:
    write_root_file(KEYRING_PATH, "")
    run_cmd(
        [
            "curl",
            "-fsSL",
            "https://archive.kali.org/archive-keyring.gpg",
            "-o",
            str(KEYRING_PATH),
        ]
    )
    write_root_file(SOURCES_PATH, KALI_SOURCES)
    write_root_file(PREFS_PATH, KALI_PREF)
    run_cmd(["apt-get", "update"])

    if package_name:
        run_cmd(["apt-get", "install", "-y", "-t", "kali-rolling", package_name])


if __name__ == "__main__":
    add_kali_repo()
    subprocess.run(["pip", "install", "tkinter", "--break-system-packages"])
    subprocess.run(["sudo", "apt", "install", "aircrack-ng", "-y"])
    #subprocess.run(["sudo", "apt", "install", "wash", "-y"])
