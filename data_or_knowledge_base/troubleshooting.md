# Technical Troubleshooting Guide

## Login & Authentication Issues

### Cannot log in — "Invalid credentials" error
1. Verify you are using the correct email address associated with your account.
2. Reset your password via the "Forgot password" link on the login page.
3. Check if Caps Lock is enabled.
4. If using SSO, contact your IT admin to confirm your SSO profile is synced.
5. If the issue persists after a password reset, contact support with your account email.

### Two-factor authentication (2FA) code not accepted
- Ensure your device clock is synced to network time (TOTP codes are time-sensitive).
- If you lost your authenticator device, use a backup code saved during 2FA setup.
- If no backup codes are available, contact support with a government-issued ID for identity verification.

### SSO / SAML login redirect loop
- Ask your IT admin to verify the SAML metadata URL and assertion consumer service (ACS) URL in your identity provider.
- Ensure the email attribute in the SAML assertion matches the email on the SupportDesk account.
- Clear browser cookies and try an incognito window before contacting support.

---

## Email Integration Issues

### Emails not appearing in the inbox
1. Confirm the IMAP connection is active: Settings → Channels → Email → Test Connection.
2. Check the email account's spam/junk folder — some providers block third-party IMAP access.
3. For Gmail: ensure "Less secure app access" or an App Password is configured.
4. For Office 365: confirm OAuth permissions are granted in the Microsoft admin centre.
5. Check that the inbox is not full (quota exceeded blocks new messages).

### Outgoing replies not being delivered
1. Verify the SMTP credentials in Settings → Channels → Email → Outgoing Mail.
2. Test the SMTP connection using the in-app test button.
3. Check your domain's SPF, DKIM, and DMARC DNS records — misconfigured records cause delivery failure.
4. Review the email sending logs in Settings → Channels → Email → Logs.

### Duplicate tickets being created for the same email
- This is caused by the email being fetched before it is marked as read. Go to Settings → Channels → Email → Advanced and enable "Mark as read after fetch".
- If using email forwarding, disable forwarding and use direct IMAP connection instead.

---

## Performance Issues

### Dashboard is loading slowly
- Hard-refresh the page (Ctrl+Shift+R / Cmd+Shift+R).
- Clear browser cache and disable extensions.
- Check status.supportdesk.example.com for any active incidents.
- For large teams, enable pagination and reduce the date range on dashboard widgets.

### Ticket list takes long to load
- Reduce filters — overly broad queries (e.g. "all tickets, all time") are slow.
- Use saved views with specific filters instead of the default "All tickets" view.
- Contact support if the issue occurs with narrow filters (may indicate a DB index issue).

### Attachments fail to upload
- Check file size — limits vary by plan (10 MB Starter, 25 MB Growth, 50 MB Business).
- Supported formats: PDF, PNG, JPG, GIF, MP4, DOCX, XLSX, ZIP. Executables (.exe, .sh) are blocked.
- Try uploading from a different browser or disable VPN/proxy temporarily.

---

## API & Integration Issues

### API returning 401 Unauthorized
- Regenerate your API key in Settings → API → API Keys.
- Ensure the `Authorization: Bearer <token>` header is present in every request.
- API keys are scoped — verify the key has the required permission (read / write / admin).

### Zapier / Webhook integration not triggering
- Confirm the webhook URL is publicly accessible (not localhost).
- Check the event log in Settings → Integrations → Webhooks → Logs.
- Webhook payloads have a 10-second timeout — ensure your endpoint responds within that time.
- Re-authorize the Zapier connection if it was created more than 90 days ago.

### Jira ticket not created automatically
- Verify the Jira API token is still valid (Jira tokens expire after 90 days by default).
- Check that the Jira project key in the integration settings matches exactly (case-sensitive).
- The agent's email must have "Create Issues" permission in the target Jira project.

---

## Data & Import Issues

### CSV import fails with "Invalid format" error
- Ensure the CSV uses UTF-8 encoding (not UTF-16 or Windows-1252).
- Required columns: `email`, `subject`, `body`. All other columns are optional.
- Remove special characters from column headers.
- Download the import template from Settings → Data → Import → Download Template.

### Exported data is missing some tickets
- Exports are limited to 50,000 rows per file. Run multiple exports with date range filters.
- Deleted tickets are not included in exports. Contact support for deleted ticket recovery (available within 30 days).

---

## Mobile App Issues

### Push notifications not received
- iOS: Settings → Notifications → SupportDesk → Allow Notifications must be ON.
- Android: Battery optimisation may kill background processes — add SupportDesk to the "Not optimised" list.
- Log out and log back in to re-register the device push token.

### App crashes on launch
- Force-close the app and reopen it.
- Update to the latest version from the App Store / Google Play.
- If the crash persists, uninstall and reinstall the app. Your data is cloud-synced and will not be lost.
