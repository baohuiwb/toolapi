# Rotate Cloudflare API Token (ToolAPI)

When the current token may have been exposed, rotate without downtime:

## 1. Cloudflare dashboard

1. Log in → **My Profile** → **API Tokens**
2. **Create Token** → use template *Edit zone DNS* or custom:
   - Zone: `toolapi.org` — Read, Edit
   - Account: Cloudflare Tunnel — Read, Edit (if using tunnels)
   - Cache Purge — Purge
3. Copy the new token (shown once)

## 2. Update on 189 jump host

```bash
nano ~/.cloudflare.env
# CLOUDFLARE_API_TOKEN=your_new_token
# CLOUDFLARE_ACCOUNT_ID=unchanged
# CLOUDFLARE_ZONE_ID=unchanged (optional)
```

Verify:

```bash
source ~/.cloudflare.env
curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  https://api.cloudflare.com/client/v4/user/tokens/verify | python3 -m json.tool
```

## 3. Re-apply ToolAPI rules + purge

```bash
source ~/.cloudflare.env
python3 ~/toolapi/cloudflare_ai_rules.py
python3 ~/toolapi/ops/cf-purge-discovery.py
python3 ~/toolapi/ops/ping-indexnow.py
```

## 4. Revoke old token

In CF dashboard, delete/revoke the **old** token after verifying step 3 succeeds.

## 5. Local (optional)

Update `deploy.local.env` / `cloudflare.env` on dev machine if used locally — **never commit**.
