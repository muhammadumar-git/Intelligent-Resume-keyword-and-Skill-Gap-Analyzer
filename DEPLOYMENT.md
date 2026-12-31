# Deploying to Streamlit Community Cloud (Free Live URL)

This repository is pre-configured for one-click deployment on **Streamlit Community Cloud**.

## Pre-Deployment Checklist (Already Done)
- `app.py` is located at the repository root.
- `requirements.txt` includes all Linux-compatible Python dependencies (`streamlit`, `numpy`, `pandas`, `matplotlib`, `scikit-learn`, `python-docx`, `pypdf`, `reportlab`).
- `.streamlit/config.toml` sets the PAF-IAST light theme automatically.
- `src/history_store.py` automatically falls back to the container temp directory if the repository filesystem is read-only.

---

## Step-by-Step Deployment Instructions

1. **Confirm your GitHub repository is Public**
   - Visit: https://github.com/muhammadumar-git/Intelligent-Resume-keyword-and-Skill-Gap-Analyzer
   - Verify the **Public** badge appears next to the repository name (if Private, go to **Settings → Danger Zone → Change repository visibility → Make public**).

2. **Sign in to Streamlit Community Cloud**
   - Open https://share.streamlit.io
   - Click **Continue with GitHub** and sign in with the `muhammadumar-git` account.

3. **Create & Configure the App**
   - Click **Create app** → **Deploy a public app from GitHub** (or **Yup, I have an app**).
   - Fill in these exact values:
     - **Repository:** `muhammadumar-git/Intelligent-Resume-keyword-and-Skill-Gap-Analyzer`
     - **Branch:** `main`
     - **Main file path:** `app.py`
     - **App URL (optional):** e.g., `paf-iast-resume-skill-analyzer`
   - Click **Advanced settings...** and select **Python version: `3.12`**.

4. **Click Deploy!**
   - Streamlit Cloud will install `requirements.txt` and launch the app in ~1–2 minutes.
   - Once live, copy your public URL (e.g., `https://paf-iast-resume-skill-analyzer.streamlit.app`) and test **Sample 1** from the sidebar to confirm charts and PDF/CSV exports work cleanly.

---

## Notes for Cloud Hosting
- **Ephemeral Storage:** Streamlit Community Cloud containers reset local files when an app sleeps or redeploys. Built-in sample files and `data/skills_dictionary.json` always reload from GitHub, while new SQLite history runs persist for the active session.
- **Auto-Updates:** Any future `git push origin main` automatically updates your live Streamlit Cloud app within seconds.
