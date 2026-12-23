"""
The settings of the lab temperature controller, read from environment variables, Docker secret files (``NAME_FILE``) and
a ``.env`` file, see settings_sources.py.
"""

from typing import Annotated

from pydantic import BeforeValidator, Field, FiniteFloat
from pydantic_settings import SettingsConfigDict
from tinkerforge_async.ip_connection_helper import base58decode

from settings_sources import EnvSettings

Port = Annotated[int, Field(ge=1, le=65535)]


def parse_uid(uid: int | str) -> int:
    """
    Parse the uid of a Tinkerforge device.

    Parameters
    ----------
    uid: int or str
        The uid, either as a number or base58 encoded, as shown by the Brick Viewer

    Returns
    -------
    int
        The uid as a number

    Raises
    ------
    ValueError
        If the uid is neither a number nor base58 encoded
    """
    try:
        return int(uid)
    except ValueError:
        pass
    try:
        return base58decode(str(uid))
    except ValueError:
        raise ValueError("The uid is neither a number nor base58 encoded.") from None


class ControllerSettings(EnvSettings):
    """The Labnode PID controller: CONTROLLER_IP, its hostname or IP address, and CONTROLLER_PORT."""

    model_config = SettingsConfigDict(env_prefix="CONTROLLER_")

    ip: str
    port: Port = 4223


class SensorSettings(EnvSettings):
    """
    The Tinkerforge temperature sensor: SENSOR_IP, the hostname or IP address of its brick, SENSOR_PORT and SENSOR_UID,
    a number or a base58 encoded string.
    """

    model_config = SettingsConfigDict(env_prefix="SENSOR_")

    ip: str
    port: Port = 4223
    uid: Annotated[int, BeforeValidator(parse_uid)]


class PidParameterSettings(EnvSettings):
    """The parameters of a PID controller. The derived classes set the prefix of the variables."""

    kp: FiniteFloat
    ki: FiniteFloat
    kd: FiniteFloat
    setpoint: FiniteFloat


class PrimaryPidSettings(PidParameterSettings):
    """The parameters of the primary PID controller: PRIMARY_PID_KP, _KI, _KD and _SETPOINT in °C."""

    model_config = SettingsConfigDict(env_prefix="PRIMARY_PID_")


class SecondaryPidSettings(PidParameterSettings):
    """The parameters of the secondary PID controller: SECONDARY_PID_KP, _KI, _KD and _SETPOINT in °C."""

    model_config = SettingsConfigDict(env_prefix="SECONDARY_PID_")


class PidSettings(EnvSettings):
    """The timing of the PID controllers in seconds: PID_INTERVAL and PID_TIMEOUT."""

    model_config = SettingsConfigDict(env_prefix="PID_")

    interval: FiniteFloat
    timeout: FiniteFloat


class OutputSettings(EnvSettings):
    """
    The output of the controller: OUTPUT_ENABLE_GAIN, which enables the 10 V output, and AUTO_RESUME. Both are enabled
    by default.
    """

    output_enable_gain: bool = True
    auto_resume: bool = True
