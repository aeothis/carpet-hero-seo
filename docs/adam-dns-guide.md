# DNS Setup — guides.carpethero.ca

Hi Adam,

One quick DNS record to add in GoDaddy. Takes about 2 minutes and DNS usually
propagates within a few hours.

## Step 1: Log In to GoDaddy DNS

1. Go to godaddy.com and sign in
2. Go to **My Products**, find carpethero.ca, click **DNS**

## Record to Add (CNAME)

This makes guides.carpethero.ca point to the new pages.

Click **Add New Record** and fill in:
- **Type:** CNAME
- **Name:** guides
- **Value:** aeothis.github.io
- **TTL:** 1 hour (or default)

Click **Save**.

## When You Are Done

Reply to confirm you have added the CNAME record. DNS usually takes
1-4 hours to propagate, up to 24 hours in rare cases. I will confirm
once I can see it resolving.

Questions? Text or call Johnny.
