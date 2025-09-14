# 🚀 Deployment Guide: GitHub → Render

## Quick Start

### Step 1: Push to GitHub
1. **Create a new GitHub repository:**
   - Go to [github.com](https://github.com) and click "New repository"
   - Name it something like `logistics-analytics-dashboard`
   - Make it public (required for free Render deployment)
   - Don't initialize with README (we already have files)

2. **Push your code from Replit:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Logistics Analytics Dashboard"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git push -u origin main
   ```

### Step 2: Deploy to Render
1. **Go to [render.com](https://render.com)**
2. **Sign up/Login** and connect your GitHub account
3. **Click "New Web Service"**
4. **Select your repository** from GitHub
5. **Configure the service:**
   - **Name**: `logistics-dashboard` (or your choice)
   - **Branch**: `main`
   - **Build Command**: Leave empty (auto-detected)
   - **Start Command**: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
   - **Instance Type**: Free

6. **Click "Create Web Service"**
7. **Wait 3-5 minutes** for deployment
8. **Your app will be live** at `https://your-app-name.onrender.com`

## Files Created for Deployment

- ✅ `requirements.txt` - Python dependencies
- ✅ `render.yaml` - Render configuration (optional)
- ✅ `DEPLOYMENT.md` - This guide
- ✅ `.gitignore` - Files to exclude from Git

## Important Notes

- **Free Render apps sleep** after 15 minutes of inactivity
- **Takes ~30 seconds to wake up** on first visit
- **Auto-deploys** whenever you push to GitHub
- **750 hours/month** compute time on free tier

## Your App Features

🎯 **Enhanced RFM Analysis** with Customer Lifetime Value
📊 **Interactive Visualizations** with Plotly  
📋 **CSV Export** functionality for analysis results
🔍 **Behavioral Change Detection** for customer patterns
📈 **Business Intelligence Insights** and recommendations

## Support

If deployment fails:
1. Check the build logs in Render dashboard
2. Verify all dependencies are in `requirements.txt`
3. Make sure the start command is correct

**Your dashboard will be publicly accessible and ready to share!** 🎉