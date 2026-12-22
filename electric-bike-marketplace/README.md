# Electric Bike Marketplace

A multi-page Streamlit application for browsing and managing electric-bike listings. It uses Firebase Cloud Firestore for catalogue data, Firebase Storage for product images, and Groq for AI-assisted descriptions and catalogue Q&A.

## Features

- Browse bikes with category and text search.
- Admin login for adding, editing, and deleting bike listings.
- Upload multiple product images.
- Store product metadata in Cloud Firestore and images in Firebase Storage.
- Groq AI product-description generation and catalogue assistant.

## Requirements

- Python 3.11 or newer.
- A Firebase project with Cloud Firestore and Cloud Storage enabled.
- Firebase service-account credentials.
- A Groq API key.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt
mkdir -p .streamlit
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Edit `.streamlit/secrets.toml` with your own Firebase and Groq credentials, then run:

```bash
streamlit run app.py
```

## Firebase setup

1. Create a Firebase project.
2. Create a Cloud Firestore database.
3. Enable Firebase Storage and note the exact bucket name shown in Firebase/Google Cloud.
4. Create a Firebase service account and put its credentials in Streamlit secrets.
5. The app creates documents in the `electric_bikes` collection automatically.

The service account needs permission to read/write Firestore and create/read/delete objects in the configured Storage bucket. Cloud Storage availability and billing requirements depend on the current Firebase plan and project.

Images are uploaded with Firebase download-token metadata. The returned image URLs are usable by the customer catalogue. Treat product images as public information: anyone with a download URL may be able to view that image. Do not upload private images.

## Groq setup

Create an API key at https://console.groq.com/ and add it to the `[groq]` section in Streamlit secrets. The model is configurable through `groq.model`; verify that the selected model is currently available to your Groq account.

## Deploy to Streamlit Community Cloud

1. Push this project to GitHub. Do not commit `.streamlit/secrets.toml`.
2. Create an app at https://share.streamlit.io/.
3. Select your repository, branch, and `app.py`.
4. In the app's Settings → Secrets, paste the contents of your local secrets file.
5. Deploy.

## Security notes

- Never commit service-account JSON, API keys, or `secrets.toml`.
- The included admin login is a simple single-admin password gate suitable only as a starter. For a public production deployment, replace it with proper identity authentication, role-based authorization, and secure password management.
- Streamlit secrets protect credentials from being committed, but they do not replace application-level authorization.
- Consider adding upload size limits, rate limiting, audit logs, backups, and tests before production use.


### Configure credentials securely

The Firebase project ID is set to `ai-bikes` in `.streamlit/secrets.toml.example`.
Copy that file to `.streamlit/secrets.toml` for local development and replace every placeholder with a newly generated Firebase service-account key, your Firebase Storage bucket name, a strong admin password, and a newly generated Groq API key.

**Never commit `.streamlit/secrets.toml` or service-account JSON files to GitHub.** The local secrets file is excluded by `.gitignore`. For Streamlit Community Cloud, add the same TOML values in your app's **Settings → Secrets**; the credentials do not need to be in the GitHub repository.

Because credentials were pasted into a chat, revoke the exposed Firebase service-account key and Groq API key, then use replacement keys.
