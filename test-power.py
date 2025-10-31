import ctypes
import requests
import os
from datetime import datetime, timezone, timedelta


# ================== CONFIGURACIÓN ==================
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8253793542:AAG2_qMYFUDTfMKXHtGiZ99XfRjJQSv1QPQ")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "5921392454")  # Ej: 123456789
MSG_ON_AC = "Electricidad detectada"
MSG_ON_BAT = "Se corto la looooooz"
# ===================================================


class SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", ctypes.c_ubyte),
        ("BatteryFlag", ctypes.c_ubyte),
        ("BatteryLifePercent", ctypes.c_ubyte),
        ("Reserved1", ctypes.c_ubyte),
        ("BatteryLifeTime", ctypes.c_ulong),
        ("BatteryFullLifeTime", ctypes.c_ulong),
    ]


def is_on_ac_power() -> bool:
    """
    Devuelve True si la notebook está conectada a la corriente (AC).
    """
    status = SYSTEM_POWER_STATUS()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)):
        raise OSError("No se pudo leer el estado de energía del sistema.")
    return status.ACLineStatus == 1  # 1 = AC conectado, 0 = batería


def send_telegram_message(token: str, chat_id: str, text: str) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    r = requests.post(url, json=payload, timeout=10)
    if not r.ok:
        raise RuntimeError(f"Error de Telegram: {r.status_code} - {r.text}")


def main():
    if TELEGRAM_BOT_TOKEN.startswith("PON_AQUI") or CHAT_ID.startswith("PON_AQUI"):
        raise ValueError("Configura TELEGRAM_BOT_TOKEN y CHAT_ID antes de ejecutar.")

    try:
        # Obtener hora local GMT-3
        tz_arg = timezone(timedelta(hours=-3))
        fecha_hora = datetime.now(tz_arg).strftime("%d/%m/%Y %H:%M:%S")

        on_ac = is_on_ac_power()
        estado = MSG_ON_AC if on_ac else MSG_ON_BAT
        mensaje = f"🕒 Comprobación realizada: {fecha_hora}\n{estado}"

        send_telegram_message(TELEGRAM_BOT_TOKEN, CHAT_ID, mensaje)
        print("Mensaje enviado:", mensaje)

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()

