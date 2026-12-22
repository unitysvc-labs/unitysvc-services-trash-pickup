#!/usr/bin/env python3
"""Pass (exit 0) only if the alert worker answers and its last run worked."""

import os
import urllib.request

# APP_URL lets you test a copy running elsewhere, such as on your own machine.
APP_URL = os.environ.get("APP_URL", "https://demo.unitysvc.dev/trash-pickup-alerts-paid/health")

# Raises, and so exits non-zero, on no answer or an HTTP error status (503 after a failed run).
urllib.request.urlopen(APP_URL, timeout=15)
