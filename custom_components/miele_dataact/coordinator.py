"""Data update coordinator for the Miele Data Act API (read only)."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from aiohttp import ClientError

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import config_entry_oauth2_flow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import API_BASE, DOMAIN, UPDATE_INTERVAL, USER_AGENT

_LOGGER = logging.getLogger(__name__)


class MieleDataActCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Fetch the appliances and their statistics every 15 minutes."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        session: config_entry_oauth2_flow.OAuth2Session,
    ) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self._session = session
        self._http = async_get_clientsession(hass)

    async def _get(self, path: str) -> Any:
        """GET a resource of the Data Act API."""
        try:
            await self._session.async_ensure_token_valid()
        except ClientError as err:
            raise UpdateFailed(f"Token refresh failed: {err}") from err
        headers = {
            "Authorization": f"Bearer {self._session.token['access_token']}",
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
            "Accept-Language": self.hass.config.language or "en",
        }
        try:
            async with asyncio.timeout(30):
                resp = await self._http.get(f"{API_BASE}{path}", headers=headers)
        except (ClientError, TimeoutError) as err:
            raise UpdateFailed(f"{path}: {err}") from err
        if resp.status in (401, 403):
            raise ConfigEntryAuthFailed(f"{path}: HTTP {resp.status}")
        if resp.status != 200:
            raise UpdateFailed(f"{path}: HTTP {resp.status}")
        return await resp.json()

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Return {appliance id: {"appliance": ..., "statistics": ...}}."""
        appliances = await self._get("/Appliances/Wifi")
        result: dict[str, dict[str, Any]] = {}
        for appliance in appliances or []:
            appliance_id = appliance.get("id")
            if not appliance_id:
                continue
            statistics = appliance.get("statistics") or {}
            try:
                statistics = await self._get(f"/Appliances/{appliance_id}/Statistics")
            except UpdateFailed as err:
                _LOGGER.debug("Statistics for %s not available: %s", appliance_id, err)
            result[appliance_id] = {"appliance": appliance, "statistics": statistics}
        return result
