import os
import pathlib
import subprocess
import time
import xml.etree.ElementTree as ET
import re

output = pathlib.Path(os.environ["RUNNER_TEMP"]) / "campus-screens"
output.mkdir(exist_ok=True)
package = "ca.boreal.zakaria.campus"

def adb(*args):
    return subprocess.check_output(["adb", *args])

def locate(label, by_class=False):
    deadline = time.monotonic() + 55
    while time.monotonic() < deadline:
        adb("shell", "uiautomator", "dump", "/sdcard/campus.xml")
        try:
            root = ET.fromstring(adb("shell", "cat", "/sdcard/campus.xml"))
        except (ET.ParseError, subprocess.CalledProcessError):
            time.sleep(1)
            continue
        for node in root.iter("node"):
            attrs = node.attrib
            fields = ["class"] if by_class else ["text", "content-desc"]
            if any(attrs.get(field, "").strip().casefold() == label.casefold() for field in fields):
                return attrs
        time.sleep(0.5)
    print(adb("shell", "dumpsys", "activity", "activities").decode(errors="replace")[:4000], flush=True)
    print(adb("logcat", "-d", "-s", "AndroidRuntime:E", "JS:V", "TNS.Native:E").decode(errors="replace")[-18000:], flush=True)
    if "root" in locals():
        print(ET.tostring(root, encoding="unicode")[:14000], flush=True)
    raise RuntimeError(f"Élément introuvable : {label}")

def tap(label, by_class=False):
    x1, y1, x2, y2 = map(int, re.findall(r"\d+", locate(label, by_class)["bounds"]))
    adb("shell", "input", "tap", str((x1+x2)//2), str((y1+y2)//2))

def capture(name):
    (output / name).write_bytes(adb("exec-out", "screencap", "-p"))

def launch():
    adb("shell", "monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1")

launch()
locate("Mes cours")
capture("01-cours.png")
tap("Ajouter")
locate("Choisis le cours")
capture("02-ajouter.png")
tap("Que veux-tu réviser ?")
adb("shell", "input", "text", "Revoir%sles%sroutes%sAngular")
adb("shell", "input", "keyevent", "111")
locate("Revoir les routes Angular")
capture("02-ajouter.png")
tap("Enregistrer")
locate("Révision enregistrée.")
tap("Cours")
locate("Révisions à faire : 1")
capture("01-cours.png")
tap("Révisions")
locate("Revoir les routes Angular")
capture("03-revisions.png")
tap("Marquer comme terminée")
locate("Terminée · rouvrir")
adb("shell", "am", "force-stop", package)
launch()
locate("Révisions à faire : 0")
tap("Révisions")
tap("Terminée · rouvrir")
tap("Cours")
locate("Révisions à faire : 1")


