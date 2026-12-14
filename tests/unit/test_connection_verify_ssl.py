from unittest import mock

import pytest

from calm.dsl.api.connection import Connection, REQUEST
from calm.dsl.config.env_config import parse_verify_ssl


@pytest.mark.parametrize(
    "value, expected",
    [
        ("true", True),
        ("True", True),
        ("false", False),
        ("", False),
        (True, True),
        (False, False),
        ("/etc/ssl/pc-ca.pem", "/etc/ssl/pc-ca.pem"),
    ],
)
def test_parse_verify_ssl(value, expected):
    assert parse_verify_ssl(value) == expected


def _post_verify(verify_ssl):
    """Returns the 'verify' value a caller's verify=False ends up with"""

    connection_config = {
        "connection_timeout": 5,
        "read_timeout": 30,
        "retries_enabled": False,
        "verify_ssl": verify_ssl,
    }
    with mock.patch("calm.dsl.api.connection.get_context") as get_context:
        get_context.return_value.get_connection_config.return_value = connection_config
        get_context.return_value.get_nc_server_config.return_value = {}

        connection = Connection("127.0.0.1", 9440, auth=("user", "password"))
        connection.connect()
        with mock.patch.object(connection.session, "post") as post:
            post.return_value.ok = True
            connection._call(
                "api/nutanix/v3/projects/list",
                verify=False,
                method=REQUEST.METHOD.POST,
            )
        return post.call_args[1]["verify"]


def test_verify_ssl_default_keeps_caller_value():
    assert _post_verify(False) is False


def test_verify_ssl_enabled_overrides_caller_value():
    assert _post_verify(True) is True


def test_verify_ssl_ca_bundle_overrides_caller_value():
    assert _post_verify("/etc/ssl/pc-ca.pem") == "/etc/ssl/pc-ca.pem"
