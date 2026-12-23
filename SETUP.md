# Profile Repository Setup Guide

This repository powers the public GitHub profile for **AashishSingh0**. All visuals are generated locally as dual Light and Dark SVGs using Python standard library code and the GitHub GraphQL API. No third-party stats services are used.

## 1. Create the Special Public Repository

1. Open GitHub and click **New repository**.
2. Set **Repository name** to `AashishSingh0` (exact match to your GitHub username).
3. Keep visibility set to **Public** so the profile README displays on your profile page.
4. Leave **Add a README file**, **.gitignore**, and **license** unchecked so the initial push stays clean.
5. Click **Create repository**.

## 2. Connect and Push Local Files (When Ready)

From `E:\Github`, run:

```powershell
git branch -M main
git remote add origin https://github.com/AashishSingh0/AashishSingh0.git
git push -u origin main
```

Note: Do not run `git push` until you have reviewed all local files and confirmed no private files or secrets are staged.

## 3. Enable GitHub Actions Write Permissions

The scheduled workflow needs permission to commit refreshed SVGs back to `assets/`.

1. In the `AashishSingh0` repository, open **Settings**.
2. Navigate to **Actions**, then **General**.
3. Scroll to **Workflow permissions**.
4. Select **Read and write permissions**.
5. Click **Save**.

## 4. Optional: Include Private Contribution Counts Safely

By default, GitHub Actions uses `GITHUB_TOKEN`, which only sees public contributions. To include private contribution counts inside your totals and 3D contribution graph (while keeping private repository names completely hidden):

1. Open your GitHub profile **Settings**, then **Developer settings**.
2. Open **Personal access tokens**, then **Tokens (classic)** (or create a fine-grained token with read-only user access).
3. Click **Generate new token (classic)**.
4. Set a descriptive note (for example, `profile-readme-stats`) and choose an expiration period.
5. Select only the **`read:user`** scope. Do not grant write scopes.
   - Note: In your GitHub profile contribution settings, make sure **Include private contributions on my profile** is enabled if you want anonymous private counts included.
6. Copy the generated token.
7. Go to your `AashishSingh0` repository: **Settings**, then **Secrets and variables**, then **Actions**.
8. Click **New repository secret**.
9. Name the secret `PROFILE_GH_TOKEN`, paste the token value, and click **Add secret**.

### Privacy Guarantee

Even when `PROFILE_GH_TOKEN` is configured, `scripts/generate_profile.py`:

- Never outputs private repository names, PR titles, or issue titles.
- Aggregates the top languages bar only from public non-fork repositories.
- Replaces any private contribution in the Recent Activity strip with generic text such as `Contributed commits to a private repository`.

## 5. Run the First Live Refresh

1. Open the **Actions** tab in your `AashishSingh0` repository.
2. Select **Update Profile SVGs**.
3. Click **Run workflow** on branch `main`.
4. After it finishes, refresh your profile page at `https://github.com/AashishSingh0`.

The workflow runs automatically every day at `01:15 UTC` (`06:45 IST`) and commits updated SVGs only when the output changes.

## 6. Local Offline Preview

To regenerate preview SVGs locally without a token or network call:

```powershell
python scripts/generate_profile.py --offline
```

To test against the live GitHub GraphQL API from your terminal without saving the token to any file:

```powershell
$env:PROFILE_GH_TOKEN = "your_read_only_token"
python scripts/generate_profile.py --username AashishSingh0 --strict
Remove-Item Env:PROFILE_GH_TOKEN
```

## 7. Public Repository Safety Checklist

Before every commit, confirm this public repository never contains:

- Phone numbers, WhatsApp links, or personal street addresses.
- Private resume PDFs, certificate scans, or `.env` files.
- Personal access tokens or API keys.
- Private repository names inside `assets/` or `scripts/`.
