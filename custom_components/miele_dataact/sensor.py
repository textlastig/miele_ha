"""Sensors for the Miele Data Act integration.

Values come from the statistics of an appliance (GET /Appliances/{id}/Statistics):
currentValues and cumulatedValues, each a list of {"id", "dataFormat", "value"}.
Only values that the appliance actually reports become entities.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfEnergy, UnitOfTime, UnitOfVolume
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import MieleDataActConfigEntry
from .const import DOMAIN
from .coordinator import MieleDataActCoordinator


@dataclass(frozen=True, kw_only=True)
class MieleStatisticDescription(SensorEntityDescription):
    """A value of the statistics, by group and id."""

    group: str
    value_id: int
    convert: Callable[[Any], Any] = lambda v: v


SENSORS: tuple[MieleStatisticDescription, ...] = (
    MieleStatisticDescription(
        key="hygiene_counter",
        translation_key="hygiene_counter",
        group="cumulatedValues",
        value_id=19903,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    MieleStatisticDescription(
        key="hygiene_limit",
        translation_key="hygiene_limit",
        group="currentValues",
        value_id=19904,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    MieleStatisticDescription(
        key="operating_hours",
        translation_key="operating_hours",
        group="cumulatedValues",
        value_id=19,
        native_unit_of_measurement=UnitOfTime.HOURS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    MieleStatisticDescription(
        key="energy_total",
        translation_key="energy_total",
        group="currentValues",
        value_id=1,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=1,
        convert=lambda v: round(v / 1000, 3),  # Wh -> kWh
    ),
    MieleStatisticDescription(
        key="water_total",
        translation_key="water_total",
        group="currentValues",
        value_id=2,
        native_unit_of_measurement=UnitOfVolume.LITERS,
        device_class=SensorDeviceClass.WATER,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=0,
        convert=lambda v: round(v / 1000, 3),  # ml -> l
    ),
    MieleStatisticDescription(
        key="energy_previous_run",
        translation_key="energy_previous_run",
        group="currentValues",
        value_id=3,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        convert=lambda v: round(v / 1000, 3),  # Wh -> kWh
    ),
    MieleStatisticDescription(
        key="water_previous_run",
        translation_key="water_previous_run",
        group="currentValues",
        value_id=4,
        native_unit_of_measurement=UnitOfVolume.LITERS,
        device_class=SensorDeviceClass.WATER,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        convert=lambda v: round(v / 1000, 3),  # ml -> l
    ),
    MieleStatisticDescription(
        key="value_6",
        translation_key="value_6",
        group="currentValues",
        value_id=6,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_visible_default=False,
    ),
    MieleStatisticDescription(
        key="value_28",
        translation_key="value_28",
        group="cumulatedValues",
        value_id=28,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_visible_default=False,
    ),
)


def _find(statistics: dict[str, Any], group: str, value_id: int) -> dict[str, Any] | None:
    """Return the statistics entry with this id, or None."""
    for item in statistics.get(group) or []:
        if item.get("id") == value_id:
            return item
    return None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MieleDataActConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create sensors for every value an appliance reports."""
    coordinator = entry.runtime_data
    entities = [
        MieleStatisticSensor(coordinator, appliance_id, description)
        for appliance_id, data in coordinator.data.items()
        for description in SENSORS
        if _find(data["statistics"], description.group, description.value_id)
    ]
    async_add_entities(entities)


class MieleStatisticSensor(CoordinatorEntity[MieleDataActCoordinator], SensorEntity):
    """One statistics value of one appliance."""

    _attr_has_entity_name = True
    entity_description: MieleStatisticDescription

    def __init__(
        self,
        coordinator: MieleDataActCoordinator,
        appliance_id: str,
        description: MieleStatisticDescription,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self.entity_description = description
        self._appliance_id = appliance_id
        ident = coordinator.data[appliance_id]["appliance"].get("ident") or {}
        serial = ident.get("serialNo") or appliance_id
        self._attr_unique_id = f"{serial}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, serial)},
            manufacturer="Miele",
            model=ident.get("techType"),
            name=ident.get("applianceName") or ident.get("localizedType") or "Miele",
            serial_number=ident.get("serialNo"),
        )

    @property
    def _item(self) -> dict[str, Any] | None:
        data = (self.coordinator.data or {}).get(self._appliance_id)
        if not data:
            return None
        return _find(
            data["statistics"],
            self.entity_description.group,
            self.entity_description.value_id,
        )

    @property
    def available(self) -> bool:
        """Available while the value is reported."""
        item = self._item
        return super().available and item is not None and item.get("value") is not None

    @property
    def native_value(self) -> Any:
        """Return the converted value."""
        item = self._item
        if item is None or item.get("value") is None:
            return None
        return self.entity_description.convert(item["value"])
