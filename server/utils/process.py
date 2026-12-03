"""Execute an explicitly admitted local command with bounded output and lifetime."""
from contextvars import ContextVar
import os
import signal
import subprocess
from tempfile import TemporaryFile
from time import monotonic, sleep


_admitted_command: ContextVar[tuple[str, ...] | None] = ContextVar("admitted_command", default=None)


def process_is_admitted(event, arguments) -> bool:
    command = _admitted_command.get()
    if command is None:
        return False
    if event == "subprocess.Popen":
        executable, argv = arguments[:2]
        return executable == command[0] and tuple(argv) == command
    if event == "_winapi.CreateProcess":
        executable, command_line = arguments[:2]
        return executable in (None, command[0]) and command_line == subprocess.list2cmdline(command)
    return False


def run_local_command(command, *, check, timeout_seconds, maximum_output_bytes, cwd=None):
    """The caller supplies trusted argv; no shell or user-selected executable."""
    command = tuple(command)
    check()
    deadline = monotonic() + timeout_seconds
    with TemporaryFile() as stdout, TemporaryFile() as stderr:
        token = _admitted_command.set(command)
        try:
            process = subprocess.Popen(
                command, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                cwd=cwd, start_new_session=os.name != "nt",
            )
        finally:
            _admitted_command.reset(token)
        try:
            while True:
                check()
                if os.fstat(stdout.fileno()).st_size + os.fstat(stderr.fileno()).st_size > maximum_output_bytes:
                    raise OverflowError("Local command output exceeded the configured limit")
                if process.poll() is not None:
                    break
                if monotonic() >= deadline:
                    raise TimeoutError("Local command timed out")
                sleep(.05)
            stdout.seek(0)
            stderr.seek(0)
            return subprocess.CompletedProcess(
                command, process.returncode,
                stdout.read(maximum_output_bytes + 1).decode("utf-8", "replace"),
                stderr.read(maximum_output_bytes + 1).decode("utf-8", "replace"),
            )
        finally:
            if process.poll() is None:
                if os.name == "nt":
                    process.kill()
                else:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                process.wait()
