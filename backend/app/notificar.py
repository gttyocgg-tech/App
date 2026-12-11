import os, subprocess

def enviar(job_id, texto):
    if os.getenv("SEM_NOTIFICAR") == "1":
        return
    try:
        subprocess.run(["termux-notification", "--id", "7", "--title", "DarkFarm",
                        "--content", texto[:120], "--priority", "low"],
                       capture_output=True, timeout=10)
    except Exception:
        pass
