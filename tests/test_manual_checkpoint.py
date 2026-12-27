import inspect
import json
import subprocess
import threading
import time
import unittest
from unittest.mock import MagicMock


class ManualCheckpointBrokerTests(unittest.TestCase):
    def test_publish_notifies_listener_and_resume_releases_waiter(self) -> None:
        from ordering.manual_checkpoint import ManualCheckpointBroker

        broker = ManualCheckpointBroker()
        listener = broker.listen("session-1")
        checkpoint = broker.publish("session-1", "Complete login in the browser.")

        event = listener.get_nowait()
        self.assertEqual(event["event"], "manual_checkpoint")
        self.assertEqual(
            event["checkpoint"]["message"], "Complete login in the browser."
        )
        self.assertEqual(event["checkpoint"]["run_id"], checkpoint.run_id)

        resumed = []

        def waiter() -> None:
            resumed.append(checkpoint.resume_event.wait(timeout=1))

        thread = threading.Thread(target=waiter)
        thread.start()
        self.assertTrue(broker.resume("session-1", checkpoint.run_id))
        thread.join(timeout=1)

        self.assertEqual(resumed, [True])

    def test_resume_returns_false_when_checkpoint_is_not_active(self) -> None:
        from ordering.manual_checkpoint import ManualCheckpointBroker

        broker = ManualCheckpointBroker()

        self.assertFalse(broker.resume("missing-session", "missing-run"))


class PrepareBbqOrderCheckpointTests(unittest.TestCase):
    def test_runner_and_api_share_same_broker(self) -> None:
        from api.routers import sessions
        from api.services import response
        from ordering.runner import run_browser_command

        default = inspect.signature(run_browser_command).parameters["broker"].default
        self.assertIs(default, sessions.manual_checkpoint_broker)
        self.assertIs(default, response.manual_checkpoint_broker)

    def test_runner_kills_process_when_timeout_expires(self) -> None:
        from ordering.runner import PROJECT_ROOT, run_browser_command

        process = MagicMock()
        process.stdout.readline.return_value = ""
        process.stderr.readline.return_value = ""
        process.wait.side_effect = subprocess.TimeoutExpired("runner", 1)

        with self.assertRaises(subprocess.TimeoutExpired):
            run_browser_command(
                ["runner"], PROJECT_ROOT, {}, 1, "", "", lambda *_, **__: process
            )
        process.kill.assert_called_once_with()

    def test_runner_publishes_manual_checkpoint_and_resumes_stdin(self) -> None:
        from ordering.manual_checkpoint import ManualCheckpointBroker
        from ordering.runner import PROJECT_ROOT, run_browser_command

        broker = ManualCheckpointBroker()

        command = [
            "python",
            "runner.py",
            "--manual-checkpoint",
            "Complete login in the browser.",
        ]

        result_holder = {}

        def run_command() -> None:
            result_holder["completed"] = run_browser_command(
                command,
                cwd=PROJECT_ROOT,
                env={},
                timeout=2,
                session_id="session-1",
                manual_checkpoint="Complete login in the browser.",
                popen_factory=FakeCheckpointPopen,
                broker=broker,
            )

        thread = threading.Thread(target=run_command)
        thread.start()

        listener = broker.listen("session-1")
        event = listener.get(timeout=1)
        self.assertEqual(event["event"], "manual_checkpoint")
        run_id = event["checkpoint"]["run_id"]

        self.assertTrue(broker.resume("session-1", run_id))
        thread.join(timeout=1)

        completed = result_holder["completed"]
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(
            json.loads(completed.stdout),
            {"ok": True, "result": "Cart is ready"},
        )
        self.assertEqual(FakeCheckpointPopen.last_instance.stdin.writes, ["\n"])


class FakeStream:
    def __init__(self, lines=None):
        self.lines = list(lines or [])
        self.writes = []

    def readline(self):
        if self.lines:
            return self.lines.pop(0)
        return ""

    def write(self, value):
        self.writes.append(value)

    def flush(self):
        return None

    def close(self):
        return None


class FakeCheckpointPopen:
    last_instance = None

    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs
        self.returncode = None
        self.stdin = FakeStream()
        self.stdout = FakeStream([json.dumps({"ok": True, "result": "Cart is ready"})])
        self.stderr = FakeStream(
            [
                "Complete login in the browser.\n",
                "Press Enter after completing this step in the browser...\n",
            ]
        )
        FakeCheckpointPopen.last_instance = self

    def wait(self, timeout=None):
        deadline = time.time() + float(timeout or 1)
        while not self.stdin.writes:
            if time.time() > deadline:
                raise TimeoutError("stdin was not resumed")
            time.sleep(0.01)
        self.returncode = 0
        return 0

    def kill(self):
        self.returncode = -9


if __name__ == "__main__":
    unittest.main()
