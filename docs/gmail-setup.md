# Gmail Configuration

## IMAP Connection Settings

| Setting | Value |
|---|---|
| IMAP server | imap.gmail.com |
| Port | 993 |
| Encryption | SSL/TLS |
| Authentication | Google App Password |

## Account Configuration

1. Sign in to your Google Account.
2. Navigate to https://myaccount.google.com/security.
3. Enable 2-Step Verification.
4. Navigate to https://myaccount.google.com/apppasswords.
5. Create an App Password named `EmailSorter`.
6. Copy the generated 16-character password.

## Troubleshooting

### Invalid Credentials

If the following error occurs:

```
[AUTHENTICATIONFAILED] Invalid credentials (Failure)
```

Verify that:

- The email address is correct.
- Two-Step Verification is enabled.
- A valid App Password is being used.
- The regular Google Account password is not being used.

### App Passwords Unavailable

If Google displays the following message:

> The setting you are looking for is not available for your account.

Check whether:

- Two-Step Verification is enabled.
- Your account is managed by an organization.
- Your account uses security-key-only verification.
- Google's Advanced Protection Program is enabled.

Some account configurations may require OAuth 2.0, which is not currently supported by EmailSorter.

## Connection Testing

From the project root, execute:

```bash
PYTHONPATH=. python tests/test_connection.py
```

Enter the IMAP server, email address, and generated App Password when prompted.

## Security

- Never commit credentials to GitHub.
- Never share App Passwords.
- Revoke unused App Passwords through Google Account settings.
- Initial connection testing uses read-only access and does not modify or delete emails.
