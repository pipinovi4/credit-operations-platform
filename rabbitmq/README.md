# RabbitMQ

Queues for async background jobs.

## Telegram notifications

Main flow:

backend producer -> telegram.notifications.exchange -> telegram.notifications -> bot consumer

Retry flow:

bot consumer failed -> telegram.notifications.retry.exchange -> telegram.notifications.retry
TTL 60s -> telegram.notifications.exchange -> telegram.notifications

Dead flow:

permanent failure -> telegram.notifications.dead.exchange -> telegram.notifications.dead