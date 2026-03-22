# Cognito Configuration For n8n-manager

This runbook sets up AWS Cognito as the identity provider for Cloudflare Access protecting the **n8n Web UI** (and optionally webhooks if you enable `cloudflare.access.webhook.protectWithAccess`).

## 1. Create Cognito user pool

- Create a user pool for platform admins/operators.
- Enable the sign-in identifiers you need (email recommended).
- Create groups for authorization boundaries (for example: `platform-admin`, `n8n-operator`).

Reference: [AWS Cognito user pools](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools.html).

## 2. Create Cognito app client (OIDC)

- Create an app client with OAuth 2.0 code flow.
- Configure allowed scopes: `openid`, `email`, `profile`.
- Keep client secret enabled if your security posture requires it.

Reference: [App client settings](https://docs.aws.amazon.com/cognito/latest/developerguide/user-pool-settings-client-apps.html).

## 3. Configure Cognito hosted UI domain

- Set a Cognito hosted UI domain (AWS domain or custom domain).

Reference: [Managed login domain](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-assign-domain.html).

## 4. Add Cognito as Cloudflare Access IdP

In Cloudflare Zero Trust:

1. Go to `Settings` -> `Authentication` -> `Login methods`.
2. Add an `OIDC` provider using Cognito endpoints.
3. Save and note the generated Cloudflare Access Identity Provider ID.

Reference: [Cloudflare Access identity providers](https://developers.cloudflare.com/cloudflare-one/identity/idp-integration/).

## 5. Set n8n-manager config values

Update in [`platform-config/values.yaml`](../../platform-config/values.yaml):

- `cloudflare.access.cognito.identityProviderId`
- `cloudflare.routes.webuiHostname`
- `cloudflare.routes.webhookHostname`

## 6. Validate end-to-end

1. Run Cloudflare reconciliation:

```bash
pip install -r scripts/requirements.txt
CLOUDFLARE_API_TOKEN='<token>' python scripts/reconcile_cloudflare_access.py
```

2. Test browser access for `https://<n8n-webui-host>`.

Expected: redirect to Cognito login, then Access policy allow.
