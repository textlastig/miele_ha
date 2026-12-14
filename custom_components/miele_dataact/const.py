"""Constants for the Miele Data Act integration."""

from datetime import timedelta

DOMAIN = "miele_dataact"

OAUTH2_AUTHORIZE = (
    "https://auth.domestic.miele-iot.com/partner/realms/mcs/protocol/openid-connect/auth"
)
OAUTH2_TOKEN = (
    "https://auth.domestic.miele-iot.com/partner/realms/mcs/protocol/openid-connect/token"
)
OAUTH2_SCOPES = "openid mcs_dataact"

API_BASE = "https://api.mcs3.miele.com/dataact"
USER_AGENT = "Home Assistant miele_dataact"

UPDATE_INTERVAL = timedelta(minutes=15)
