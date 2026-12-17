# Can I be charged twice?

No. Every payment is sent with a unique payment key (an idempotency key).
If you press Send twice, or the app retries because of a slow connection,
Mini-UPI recognises the same key and returns the original result instead of
charging you again.

Banks also check this key, so even if the switch retries, your account is only
debited once.
