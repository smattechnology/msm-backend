from enum import Enum

class DeviceType(str, Enum):
    MOBILE = "mobile"
    TABLET = "tablet"
    DESKTOP = "desktop"
    UNKNOWN = "unknown"

class DevicePlatform(str, Enum):
    WINDOWS = "windows"
    MACOS = "macos"
    LINUX = "linux"
    IOS = "ios"
    ANDROID = "android"
    UNKNOWN = "unknown"

class BrowserType(str, Enum):
    CHROME = "chrome"
    FIREFOX = "firefox"
    SAFARI = "safari"
    EDGE = "edge"
    UNKNOWN = "unknown"

class TokenType(str, Enum):
    BEARER = "bearer"
    COOKIE = "cookie"

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"

class Status(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    REJECTED = "rejected"
    REVOKED = "revoked"
    DISABLED = "disabled"
    DELETED = "deleted"

class VerificationStatus(str, Enum):
    NOT_VERIFIED = "not_verified"   # Default state, verification not done yet
    PENDING = "pending"       # Verification request sent but not yet completed
    VERIFIED = "verified"     # Successfully verified
    REJECTED = "rejected"     # Verification attempt rejected
    EXPIRED = "expired"       # Verification token/code expired
    DISABLED = "disabled"     # Verification temporarily disabled