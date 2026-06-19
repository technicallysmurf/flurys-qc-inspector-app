# Flurys QC Inspector

Deployable Streamlit version of the Flurys quality inspection bot.

## Best free deployment path

Use Streamlit Community Cloud. It is the most direct free-friendly option for this app because it runs Python, supports file uploads/camera uploads from mobile browsers, and keeps the Anthropic API key in server-side secrets instead of exposing it in the browser.

Official Streamlit docs say Community Cloud apps can be deployed from a GitHub repository, and the deploy flow reads your app files, dependencies, and secrets.

## Files

- `app.py` - the website
- `requirements.txt` - Python packages Streamlit installs
- `.streamlit/config.toml` - theme and upload settings
- `QC_PROMPT.md` - the curated inspection prompt used by the app

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Set your Anthropic key before running:

```bash
set ANTHROPIC_API_KEY=your_key_here
```

PowerShell:

```powershell
$env:ANTHROPIC_API_KEY="your_key_here"
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository, for example `flurys-qc-inspector`.
2. Upload these files to the repository root.
3. Go to Streamlit Community Cloud and choose **Create app**.
4. Select the GitHub repo, branch, and `app.py` as the main file.
5. Add this in app secrets:

```toml
ANTHROPIC_API_KEY = "your_key_here"
ANTHROPIC_MODEL = "claude-sonnet-4-5"
```

6. Deploy and share the generated Streamlit link with staff.

## Notes

- The original HTML called Anthropic directly from the browser. That is not suitable for a public website because API keys must stay private.
- This version sends photos from the Streamlit server to Anthropic, so the key stays in Streamlit Secrets.
- The log is session-based and downloadable as CSV. For permanent shared storage, connect a free database or Google Sheet later.
