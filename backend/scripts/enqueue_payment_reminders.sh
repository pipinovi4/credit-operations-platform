# backend/scripts/enqueue_payment_reminders.sh

#!/usr/bin/env bash
set -euo pipefail

cd /app

python -m scripts.enqueue_payment_reminders