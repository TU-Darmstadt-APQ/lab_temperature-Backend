"""Tests for the settings of the lab temperature controller."""

import pytest

import controller_settings
from controller_settings import ControllerSettings, OutputSettings, PrimaryPidSettings, SensorSettings
from settings_sources import SettingsError, env_name, load_settings, read_settings

SETTINGS = (
    ControllerSettings,
    SensorSettings,
    PrimaryPidSettings,
    controller_settings.SecondaryPidSettings,
    controller_settings.PidSettings,
    OutputSettings,
)

REQUIRED = {
    "CONTROLLER_IP": "controller.example",
    "SENSOR_IP": "sensor.example",
    "SENSOR_UID": "abc",
    "PRIMARY_PID_KP": "1.5",
    "PRIMARY_PID_KI": "0.02",
    "PRIMARY_PID_KD": "3",
    "PRIMARY_PID_SETPOINT": "22.5",
    "SECONDARY_PID_KP": "2.5",
    "SECONDARY_PID_KI": "0.03",
    "SECONDARY_PID_KD": "4",
    "SECONDARY_PID_SETPOINT": "-5",
    "PID_INTERVAL": "0.5",
    "PID_TIMEOUT": "60",
}


@pytest.fixture(name="environment")
def fixture_environment(monkeypatch, tmp_path) -> pytest.MonkeyPatch:
    """No .env file and only the required settings in the environment."""
    monkeypatch.chdir(tmp_path)
    for settings_cls in SETTINGS:
        for field in settings_cls.model_fields:
            monkeypatch.delenv(env_name(settings_cls, field), raising=False)
            monkeypatch.delenv(f"{env_name(settings_cls, field)}_FILE", raising=False)
    for name, value in REQUIRED.items():
        monkeypatch.setenv(name, value)
    return monkeypatch


def test_the_settings_are_read_from_their_variables(environment):
    """Every setting is read from its variable. The optional ones have a default."""
    assert [settings.model_dump() for settings in load_settings(*SETTINGS)] == [
        {"ip": "controller.example", "port": 4223},
        {"ip": "sensor.example", "port": 4223, "uid": 30867},
        {"kp": 1.5, "ki": 0.02, "kd": 3, "setpoint": 22.5},
        {"kp": 2.5, "ki": 0.03, "kd": 4, "setpoint": -5},
        {"interval": 0.5, "timeout": 60},
        {"output_enable_gain": True, "auto_resume": True},
    ]

    for name, value in {
        "CONTROLLER_PORT": "4224",
        "SENSOR_PORT": "4225",
        "OUTPUT_ENABLE_GAIN": "false",
        "AUTO_RESUME": "no",
    }.items():
        environment.setenv(name, value)
    controller, sensor, output = load_settings(ControllerSettings, SensorSettings, OutputSettings)

    assert (controller.port, sensor.port) == (4224, 4225)
    assert (output.output_enable_gain, output.auto_resume) == (False, False)


@pytest.mark.parametrize("uid", ["30867", "abc"])
def test_the_uid_is_a_number_or_base58_encoded(environment, uid):
    """The uid of the sensor may be given as a number or as shown by the Brick Viewer."""
    environment.setenv("SENSOR_UID", uid)

    assert read_settings(SensorSettings).uid == 30867


def test_all_missing_and_invalid_settings_are_reported(environment):
    """The errors of all settings are reported at once."""
    environment.delenv("CONTROLLER_IP")
    environment.setenv("SENSOR_UID", "l0I")  # Not in the base58 alphabet
    environment.setenv("SENSOR_PORT", "65536")
    environment.setenv("PRIMARY_PID_KP", "nan")

    with pytest.raises(SettingsError) as error:
        load_settings(*SETTINGS)

    assert [name for name, _ in error.value.errors] == ["CONTROLLER_IP", "SENSOR_PORT", "SENSOR_UID", "PRIMARY_PID_KP"]
