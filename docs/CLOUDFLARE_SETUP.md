# 🚀 Cloudflare Deployment Setup for Bolt Projects

This guide migrates your Bolt.echo projects from failing Vercel deployments to working Cloudflare Pages/Workers deployments.

## Quick Start

### 1. Create Cloudflare API Token

Go to: https://dash.cloudflare.com/profile/api-tokens

Create a token with these permissions:
- **Account** → Cloudflare Pages → Edit
- **Account** → Workers Scripts → Edit  
- **Zone** → Zone → Read (if using custom domains)

Copy the token value.

### 2. Add GitHub Secrets

In each repository (EchoCog/bolt.echo, EchoCog/bolt.marduk, etc.):

1. Go to **Settings** → **Secrets and variables** → **Actions**
2. Add these secrets:

| Secret Name | Value |
|-------------|-------|
| `CLOUDFLARE_API_TOKEN` | Your API token from step 1 |
| `CLOUDFLARE_ACCOUNT_ID` | `d1fcd8dbbd35aec43e5499200f6baede` |

### 3. Add Workflow File

Copy `.github/workflows/deploy-cloudflare.yml` to your repository.

### 4. Update wrangler.toml

Copy `wrangler.toml` to your repository root and customize the `name` field for each project:

| Repository | Project Name |
|------------|--------------|
| bolt.echo | `bolt-echo` |
| bolt.marduk | `bolt-marduk` |
| bolt.cog | `bolt-cog` |

---

## Detailed Configuration

### For Remix Projects (bolt.echo, bolt.marduk)

Your `package.json` build scripts should look like:

```json
{
  "scripts": {
    "build": "remix vite:build",
    "dev": "remix vite:dev",
    "start": "wrangler pages dev ./build/client",
    "deploy": "wrangler pages deploy ./build/client --project-name=bolt-echo"
  }
}
```

### Required Dependencies

Ensure these are in your `package.json`:

```json
{
  "devDependencies": {
    "@cloudflare/workers-types": "^4.20241205.0",
    "wrangler": "^3.99.0"
  }
}
```

### Remix Cloudflare Adapter

Your `vite.config.ts` should use the Cloudflare adapter:

```typescript
import { cloudflareDevProxy } from "@remix-run/dev";
import { vitePlugin as remix } from "@remix-run/dev";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [
    cloudflareDevProxy(),
    remix({
      future: {
        v3_fetcherPersist: true,
        v3_relativeSplatPath: true,
        v3_throwAbortReason: true,
      },
    }),
  ],
});
```

---

## Disable Vercel Auto-Deploy

To stop Vercel from trying to deploy (and failing):

### Option A: Disconnect GitHub Integration
1. Go to Vercel Dashboard → Project → Settings → Git
2. Click "Disconnect" next to GitHub

### Option B: Add vercel.json to Skip Builds
Add to repository root:

```json
{
  "git": {
    "deploymentEnabled": false
  }
}
```

### Option C: Delete Vercel Projects
Since all deployments are failing anyway, you can delete them:
- bolt-echo, bolt-marduk from RZone
- bolt-cog from drzo's projects
- zone-bolt-diy, bolto from Zonify

---

## Environment Variables

### In Cloudflare Dashboard

Go to: Workers & Pages → Your Project → Settings → Environment Variables

Add your API keys:

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Claude API key |
| `OPENAI_API_KEY` | OpenAI API key |
| `GOOGLE_GENERATIVE_AI_API_KEY` | Gemini API key |
| `GROQ_API_KEY` | Groq API key |
| `OPEN_ROUTER_API_KEY` | OpenRouter API key |

### In GitHub Actions (for build-time vars)

Add to `.github/workflows/deploy-cloudflare.yml`:

```yaml
- name: Build
  run: pnpm run build
  env:
    NODE_ENV: production
    VITE_PUBLIC_VAR: ${{ vars.VITE_PUBLIC_VAR }}
```

---

## Local Development

```bash
# Install dependencies
pnpm install

# Run local dev server with Cloudflare runtime
pnpm run dev

# Or use wrangler directly
npx wrangler pages dev ./build/client
```

---

## Deployment Commands

### Manual Deploy

```bash
# Build the project
pnpm run build

# Deploy to Cloudflare Pages
npx wrangler pages deploy ./build/client --project-name=bolt-echo
```

### Deploy to Production

```bash
npx wrangler pages deploy ./build/client --project-name=bolt-echo --branch=main
```

### Deploy Preview

```bash
npx wrangler pages deploy ./build/client --project-name=bolt-echo --branch=feature-branch
```

---

## Project URLs

After deployment, your projects will be available at:

| Project | URL |
|---------|-----|
| bolt-echo | https://bolt-echo.pages.dev |
| bolt-marduk | https://bolt-marduk.pages.dev |
| bolt-cog | https://bolt-cog.pages.dev |

Preview deployments: `https://<branch>.<project>.pages.dev`

---

## Troubleshooting

### Build Fails with "workerd" Errors
This is expected on Vercel. Cloudflare's `workerd` runtime only works on Cloudflare.

### "nodejs_compat" Flag Required
Add to `wrangler.toml`:
```toml
compatibility_flags = ["nodejs_compat"]
```

### Module Not Found Errors
Ensure you're using Cloudflare-compatible imports:
```typescript
// ✅ Correct
import { getAssetFromKV } from "@cloudflare/kv-asset-handler";

// ❌ Wrong (Node.js specific)
import fs from "fs";
```

### Environment Variables Not Available
- Build-time vars: Use `VITE_` prefix for client-side access
- Runtime vars: Access via `context.env` in Remix loaders

---

## Migration Checklist

- [ ] Create Cloudflare API token
- [ ] Add secrets to GitHub repository
- [ ] Add `.github/workflows/deploy-cloudflare.yml`
- [ ] Add/update `wrangler.toml`
- [ ] Disable Vercel deployments
- [ ] Add environment variables to Cloudflare dashboard
- [ ] Push to main branch
- [ ] Verify deployment at `*.pages.dev`

---

## Support

- Cloudflare Pages Docs: https://developers.cloudflare.com/pages/
- Remix on Cloudflare: https://remix.run/docs/en/main/guides/cloudflare
- Wrangler CLI: https://developers.cloudflare.com/workers/wrangler/
