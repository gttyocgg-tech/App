# Libera http:// (usesCleartextTraffic) no AndroidManifest antes do Gradle montar o APK.
import os


def before_apk_assemble(toolchain):
    path = os.path.join(os.getcwd(), "src", "main", "AndroidManifest.xml")
    with open(path, encoding="utf-8") as f:
        xml = f.read()
    if "usesCleartextTraffic" not in xml:
        xml = xml.replace("<application ", '<application android:usesCleartextTraffic="true" ', 1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(xml)
