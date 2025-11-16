# TQQQ Strategy Dashboard - GCP Cloud Run Deployment Guide

This guide will help you deploy the TQQQ Strategy Dashboard to Google Cloud Run with IAM Authentication.

## Prerequisites

1. **Google Cloud Account**: You need a GCP account with billing enabled
2. **gcloud CLI**: Install the [Google Cloud SDK](https://cloud.google.com/sdk/docs/install)
3. **Docker** (optional): Only needed for local testing

## Step 1: Initial GCP Setup

### 1.1 Install gcloud CLI (if not already installed)
```bash
# Follow instructions at: https://cloud.google.com/sdk/docs/install
```

### 1.2 Login to Google Cloud
```bash
gcloud auth login
```

### 1.3 Create a new GCP project (or use existing)
```bash
# Create new project
gcloud projects create tqqq-dashboard --name="TQQQ Strategy Dashboard"

# Set as active project
gcloud config set project tqqq-dashboard
```

### 1.4 Enable required APIs
```bash
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

### 1.5 Set your region (choose one close to you)
```bash
# US regions: us-central1, us-east1, us-west1
# Europe: europe-west1, europe-west2
# Asia: asia-east1, asia-southeast1

gcloud config set run/region us-central1
```

## Step 2: Deploy to Cloud Run

### 2.1 Deploy the application
From the project root directory (where Dockerfile is located), run:

```bash
gcloud run deploy tqqq-dashboard \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated=false \
  --memory 2Gi \
  --cpu 1 \
  --timeout 300 \
  --max-instances 1 \
  --min-instances 0
```

**Important flags explained:**
- `--source .`: Builds from current directory using Dockerfile
- `--allow-unauthenticated=false`: **Enables IAM Authentication** (only you can access)
- `--memory 2Gi`: Allocates 2GB RAM (needed for data processing)
- `--cpu 1`: 1 vCPU
- `--max-instances 1`: Only 1 instance max (as requested)
- `--min-instances 0`: Scales to zero when not in use (saves money)
- `--timeout 300`: 5 minute timeout for long-running backtests

### 2.2 Wait for deployment
The deployment will:
1. Build your Docker container
2. Push to Google Container Registry
3. Deploy to Cloud Run
4. Return a service URL

**Expected output:**
```
Building using Dockerfile and deploying container to Cloud Run service [tqqq-dashboard]...
✓ Building and deploying... Done.
  ✓ Uploading sources
  ✓ Building Container
  ✓ Creating Revision
  ✓ Routing traffic
Done.
Service [tqqq-dashboard] revision [tqqq-dashboard-00001-xyz] has been deployed and is serving 100 percent of traffic.
Service URL: https://tqqq-dashboard-xxxxx-uc.a.run.app
```

## Step 3: Grant Yourself Access

Since we enabled IAM authentication, you need to grant yourself permission to access the service:

```bash
gcloud run services add-iam-policy-binding tqqq-dashboard \
  --region=us-central1 \
  --member="user:your-email@gmail.com" \
  --role="roles/run.invoker"
```

**Replace `your-email@gmail.com` with your actual Google account email.**

## Step 4: Access Your Application

You have two options to access your authenticated Cloud Run service:

### Option A: Direct Browser Access (Recommended)
Simply open the Service URL in your browser:
```
https://tqqq-dashboard-xxxxx-uc.a.run.app
```

You'll be prompted to sign in with your Google account. Once authenticated, you can use the app normally.

### Option B: Local Proxy (No browser authentication needed)
If you prefer to access via localhost without browser authentication:

```bash
gcloud run services proxy tqqq-dashboard --region=us-central1 --port=8080
```

Then open: `http://localhost:8080`

## Step 5: Verify Deployment

1. Open the Service URL in your browser
2. Sign in with your Google account (the one you granted access to)
3. You should see the TQQQ Strategy Dashboard
4. Try running a backtest to verify everything works

## Managing Your Deployment

### View logs
```bash
gcloud run services logs read tqqq-dashboard --region=us-central1 --limit=50
```

### Update the application (after making code changes)
```bash
gcloud run deploy tqqq-dashboard \
  --source . \
  --region us-central1
```

### Delete the deployment (to save costs when not needed)
```bash
gcloud run services delete tqqq-dashboard --region=us-central1
```

### Grant access to additional users
```bash
gcloud run services add-iam-policy-binding tqqq-dashboard \
  --region=us-central1 \
  --member="user:friend@gmail.com" \
  --role="roles/run.invoker"
```

### Revoke access from a user
```bash
gcloud run services remove-iam-policy-binding tqqq-dashboard \
  --region=us-central1 \
  --member="user:friend@gmail.com" \
  --role="roles/run.invoker"
```

### Check who has access
```bash
gcloud run services get-iam-policy tqqq-dashboard --region=us-central1
```

## Cost Optimization

With your configuration:
- **min-instances=0**: Service scales to zero when idle (you pay nothing)
- **max-instances=1**: Only one instance max
- **Expected costs**: ~$0-5/month for personal use (mostly free tier eligible)

Cloud Run pricing:
- First 2 million requests/month: FREE
- First 360,000 GB-seconds of memory: FREE
- First 180,000 vCPU-seconds: FREE

Since you're the only user and it scales to zero, you'll likely stay within free tier.

## Troubleshooting

### Issue: "Permission denied" when accessing URL
**Solution**: Make sure you granted yourself access (Step 3)

### Issue: "Container failed to start"
**Solution**: Check logs with:
```bash
gcloud run services logs read tqqq-dashboard --region=us-central1 --limit=100
```

### Issue: "Out of memory"
**Solution**: Increase memory:
```bash
gcloud run deploy tqqq-dashboard --memory 4Gi --region=us-central1
```

### Issue: Backtest times out
**Solution**: Increase timeout:
```bash
gcloud run deploy tqqq-dashboard --timeout 600 --region=us-central1
```

## Local Testing (Optional)

Before deploying to GCP, you can test the Docker container locally:

```bash
# Build the container
docker build -t tqqq-dashboard .

# Run locally
docker run -p 8080:8080 tqqq-dashboard
```

Open `http://localhost:8080` in your browser.

## Security Notes

- ✅ IAM Authentication is enabled - only authorized Google accounts can access
- ✅ No public access - URL requires authentication
- ✅ HTTPS is enforced by Cloud Run automatically
- ✅ No secrets or API keys needed (yfinance is public data)

## Next Steps

After successful deployment:
1. Bookmark your Service URL
2. Consider setting up budget alerts in GCP Console
3. Monitor usage in Cloud Run dashboard

## Support

- [Cloud Run Documentation](https://cloud.google.com/run/docs)
- [Cloud Run Pricing](https://cloud.google.com/run/pricing)
- [IAM Authentication](https://cloud.google.com/run/docs/authenticating/public)
