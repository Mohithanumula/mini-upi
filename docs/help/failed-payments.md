# Why did my payment fail?

A payment can fail for these reasons:

- Insufficient funds: your balance is lower than the amount. No money is taken.
- Account not found: the payment ID you entered does not exist. Check the
  spelling, including bankA or bankB at the end.
- Invalid payment ID: IDs must look like name@bankA or name@bankB, using
  lowercase letters, numbers and dots only.
- Payer bank unavailable: your own bank could not be reached. No money is taken.
- Payee bank unavailable: the receiver's bank went offline during the payment.
  Your money is returned automatically (see "Refunds").

Every payment has a status: PENDING (in progress), SUCCESS (completed),
FAILED (no money moved) or REVERSED (money was taken and then returned).
