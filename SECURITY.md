# Security

Please report security issues privately via **Security → Report a vulnerability** in this repository, not as a public issue.

The integration only reads data from the Miele Data Act API. It stores the OAuth tokens in the Home Assistant config entry and the client ID and secret as Application Credentials; it never logs them.
