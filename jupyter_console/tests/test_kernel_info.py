"""Tests for the console's initial kernel handshake."""

from unittest.mock import Mock

import pytest

from jupyter_console.ptshell import ZMQTerminalInteractiveShell


@pytest.fixture
def shell():
    shell = Mock(spec=ZMQTerminalInteractiveShell)
    shell.client.kernel_info.return_value = "request"
    return shell


def reply(content, msg_type="kernel_info_reply", parent="request"):
    return {
        "msg_type": msg_type,
        "parent_header": {"msg_id": parent},
        "content": content,
    }


@pytest.mark.parametrize("message", [
    reply({"status": "error", "ename": "RuntimeError", "evalue": "No sessions left"}),
    reply({"traceback": ["No sessions left"], "evalue": ""}, msg_type="error"),
])
def test_kernel_info_error(shell, message):
    shell.client.get_shell_msg.return_value = message
    with pytest.raises(RuntimeError, match="No sessions left"):
        ZMQTerminalInteractiveShell.init_kernel_info(shell)


def test_kernel_info_ignores_unrelated_error(shell):
    info = {"banner": "Test kernel"}
    shell.client.get_shell_msg.side_effect = [
        reply({"status": "error"}, parent="other"),
        reply(info),
    ]
    ZMQTerminalInteractiveShell.init_kernel_info(shell)
    assert shell.kernel_info == info
