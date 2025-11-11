from starlette.datastructures import Headers

from app.models import Device
from app.types import DeviceType, DevicePlatform, BrowserType


class DeviceService:
    def __init__(self, db):
        self.db = db

    def register_device(self, headers: Headers) -> Device:
        device_id = headers.get("X-Device-ID")

        # Convert string values to enums with validation
        device_type_str = headers.get("X-Device-Type", "unknown")
        try:
            device_type = DeviceType(device_type_str.lower())
        except ValueError:
            device_type = DeviceType.UNKNOWN

        platform_str = headers.get("X-Device-Platform", "unknown")
        try:
            platform = DevicePlatform(platform_str.lower())
        except ValueError:
            platform = DevicePlatform.UNKNOWN

        browser_str = headers.get("X-Browser")
        browser = None
        if browser_str:
            try:
                browser = BrowserType(browser_str.lower())
            except ValueError:
                browser = BrowserType.UNKNOWN

        user_agent = headers.get("X-User-Agent")
        screen_resolution = headers.get("X-Screen-Resolution")
        timezone = headers.get("X-Timezone")
        language = headers.get("X-Language")
        fingerprint = headers.get("X-Fingerprint")
        app_version = headers.get("X-App-Version")
        os_version = headers.get("X-OS-Version")
        ip_address = headers.get("X-IP-Address")  # You might want to add this header

        device = self.db.query(Device).filter(Device.id == device_id).first()
        if device:
            return device

        device = Device(
            id=device_id,
            device_type=device_type,
            platform=platform,
            browser=browser,
            user_agent=user_agent,
            ip_address=ip_address,
            screen_resolution=screen_resolution,
            timezone=timezone,
            language=language,
            fingerprint=fingerprint,
            os_version=os_version,
            app_version=app_version
        )

        self.db.add(device)
        self.db.commit()
        self.db.refresh(device)

        return device