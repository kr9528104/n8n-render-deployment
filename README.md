# MAX AI YouTube Shorts Pipeline (Free-first)

This branch adds a lightweight, scheduled Shorts builder. It deliberately does **not** change the existing Render/n8n deployment or Dockerfile.

## What it does

- Runs twice daily (09:00 and 18:00 Asia/Kolkata) through GitHub Actions.
- Takes the next item from `automation/content_queue.json`.
- Creates an original 9:16 cartoon-story video locally on the GitHub runner using Pillow, FFmpeg, and the free `espeak-ng` voice.
- If YouTube OAuth secrets are configured, uploads the video as **PRIVATE** by default.
- After the first videos have been reviewed and manually published in YouTube Studio, set the repository variable `YT_AUTO_PUBLISH=true` to allow future videos to publish publicly.
- Saves the MP4 as a GitHub Actions artifact for review.

## Important free-tier limits

- This pipeline uses GitHub Actions. Standard GitHub-hosted runners are free for public repositories. Scheduled runs are UTC-based unless a timezone is specified, and scheduled workflows run only from the default branch.
- GitHub may delay scheduled runs, and public-repository schedules can be disabled after 60 days without repository activity.
- The existing Render free web service is **not** the scheduler: free services sleep after 15 minutes of inactivity, lose local files on sleep/restart/redeploy, and free Render Postgres expires after 30 days. Do not store n8n's only copy of workflows or credentials there.
- The current Render deploy is failing because the n8n image registry returned HTTP 429. This pipeline does not need that service to run.
- No paid API, paid Render plan, paid database, or paid video-generation API is used by this starter.
- The sample content is a queue, not an AI writer. Fully automatic new-story generation needs a model/API; the connected Gemini video tool is usage-priced, so it is intentionally not called.

## One-time setup

### 1. Enable GitHub Actions
After reviewing and merging this branch into `main`, open the repository's **Actions** tab and enable workflows if GitHub asks.

### 2. Add YouTube OAuth secrets (required for automatic upload)
Create/authorize a Google OAuth client for the YouTube Data API with the scope:

`https://www.googleapis.com/auth/youtube.upload`

Add these under **Settings → Secrets and variables → Actions → Repository secrets**:

- `YT_CLIENT_ID`
- `YT_CLIENT_SECRET`
- `YT_REFRESH_TOKEN`

Never put credentials in the repository, JSON queue, issue text, or chat. The connected Composio YouTube account currently returns HTTP 403 when listing the authenticated channel, so its channel permissions need to be re-authorized before relying on it. GitHub Actions cannot reuse Composio's private OAuth session; it needs its own OAuth refresh token.

### 3. Keep the initial approval gate
Do not add the variable yet. With `YT_AUTO_PUBLISH` absent or false, uploads are private.

After reviewing and manually publishing the first videos in YouTube Studio, add the repository variable:

- Name: `YT_AUTO_PUBLISH`
- Value: `true`

Future scheduled uploads will then be public. This is a deliberate manual switch.

### 4. Add more content
Add new original entries to `automation/content_queue.json` with `status: "queued"`. One queue item is processed per run. Keep the content original and avoid copyrighted characters, clips, music, and voices.

## Run manually
After merging, open **Actions → MAX AI Daily Shorts → Run workflow**. The workflow also runs at 09:00 and 18:00 India time.

## Files
- `automation/content_queue.json`: content queue and processing status.
- `automation/build_short.py`: cartoon slide/video generation and optional YouTube upload.
- `.github/workflows/daily-shorts.yml`: scheduled runner.

## Not yet production-ready
Before enabling public auto-publishing, verify YouTube OAuth upload scope, review the first three private uploads, add a repeatable content source, and test one complete upload manually. GitHub Actions is a scheduled batch runner, not an always-on server.
