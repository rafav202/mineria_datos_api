import re
import shutil
import subprocess
import threading


class CloudflareTunnelManager:
    """Gestiona el túnel local de Cloudflare (cloudflared) hacia el puerto del servicio Python."""

    def __init__(self, puerto_local: int = 8000):
        self.puerto_local = puerto_local
        self.proceso = None
        self.url_publica = None

    def iniciar_tunel(self):
        ruta_binario = shutil.which("cloudflared")
        if not ruta_binario:
            print(
                "[Cloudflare Tunnel] AVISO: 'cloudflared' no está instalado o no está en el PATH.\n"
                "Instálalo en PowerShell con: winget install --id Cloudflare.cloudflared"
            )
            return

        comando = [
            ruta_binario,
            "tunnel",
            "--url",
            f"http://127.0.0.1:{self.puerto_local}",
        ]

        self.proceso = subprocess.Popen(
            comando,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )

        def _leer_salida():
            patron = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")
            for linea in self.proceso.stdout:
                match = patron.search(linea)
                if match and not self.url_publica:
                    self.url_publica = match.group(0)
                    print("\n" + "=" * 62)
                    print("[Cloudflare Tunnel ACTIVO] URL pública para petición GET:")
                    print(f" -> {self.url_publica}/api/graficas/prediccion")
                    print("=" * 62 + "\n")

        threading.Thread(target=_leer_salida, daemon=True).start()

    def detener_tunel(self):
        if self.proceso and self.proceso.poll() is None:
            self.proceso.terminate()