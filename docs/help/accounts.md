# Accounts and balances

Each bank only opens accounts for its own customers: Bank A for IDs ending in
@bankA, Bank B for IDs ending in @bankB. Each payment ID is unique.

Your balance can never go below €0. Balances are stored in cents to avoid
rounding errors, so €10.50 is stored as 1050 cents.

Your Recent activity shows money sent, money received and refunds, newest first.
