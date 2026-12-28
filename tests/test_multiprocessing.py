"""Regression tests for DetailedException across process boundaries."""
import multiprocessing
import unittest
from concurrent.futures import ProcessPoolExecutor
from importlib.util import find_spec

from errr import DetailedException


class WorkerError(DetailedException, details=["job"]):
    pass


def fail_job(use_tblib):
    if use_tblib:
        from tblib import pickling_support

        pickling_support.install(WorkerError)
    raise WorkerError("Failed job %job%", 42, reason="empty input")


class MultiprocessingTests(unittest.TestCase):
    def check_worker_error(self, use_tblib):
        with ProcessPoolExecutor(
            max_workers=1, mp_context=multiprocessing.get_context("spawn")
        ) as executor:
            future = executor.submit(fail_job, use_tblib)
            with self.assertRaises(WorkerError) as caught:
                future.result(timeout=10)

        error = caught.exception
        self.assertEqual(error.args, ("Failed job %job%", 42))
        self.assertEqual(error.job, 42)
        self.assertEqual(error.details, {"job": 42, "reason": "empty input"})
        self.assertEqual(str(error), "Failed job 42")

    def test_worker_error(self):
        self.check_worker_error(False)

    @unittest.skipUnless(find_spec("tblib"), "Install errr[test] to test tblib")
    def test_worker_error_with_tblib(self):
        self.check_worker_error(True)
