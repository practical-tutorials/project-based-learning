import unittest
from unittest.mock import patch

from scripts import check_readme


class DomainLimiterTests(unittest.TestCase):
    def test_waiter_rechecks_spacing_when_another_worker_starts_first(self):
        limiter = check_readme.DomainLimiter(min_interval=1)
        now = 10
        starts = []

        def start_request():
            limiter.acquire("example.org")
            starts.append(now)
            limiter.release("example.org")

        def sleep(delay):
            nonlocal now
            now += delay
            if len(starts) == 1:
                # A second worker gets the newly available start time while
                # the first is still returning from sleep.
                start_request()

        with patch.object(check_readme, "time") as clock:
            clock.monotonic.side_effect = lambda: now
            clock.sleep.side_effect = sleep
            start_request()
            start_request()

        self.assertEqual(starts, [10, 11, 12])

    def test_another_domain_can_start_immediately(self):
        limiter = check_readme.DomainLimiter(min_interval=1)
        with patch.object(check_readme, "time") as clock:
            clock.monotonic.return_value = 10
            limiter.acquire("example.org")
            limiter.acquire("example.net")
            clock.sleep.assert_not_called()
            limiter.release("example.net")
            limiter.release("example.org")
