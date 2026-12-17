# How payments work

Mini-UPI is a payments sandbox. All money is demo money, not real euros.

Every user has a payment ID (VPA) in the form name@bankA or name@bankB.
To pay someone, enter their payment ID and an amount in euros, then press Send.

Behind the scenes, the Mini-UPI switch finds the receiver's bank from the
part after the @ sign. It takes the money from your bank (a debit), then
gives it to the receiver's bank (a credit). This usually takes about a second.

You cannot send money to yourself, and the amount must be more than €0.
