# Job Search Pipeline for Aravind

[![license](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Node.js](https://img.shields.io/badge/Node.js-18%2B-green.svg)](https://nodejs.org/)
[![made-with-javascript](https://img.shields.io/badge/Made%20with-JavaScript-1f425f.svg)](https://www.javascript.com/)

### Automated Job Search & Matching Pipeline

This script automates job searching from Indeed and LinkedIn, matches jobs against your profile, and sends you daily email notifications with the best matches.

Use this script to search for jobs on schedule every day; this can be completed in seconds.

In order to use this, you need Node.js 18+, npm, and Git on your machine.

## Features

- **Automated Scraping**: Scrapes 50+ jobs daily from Indeed and LinkedIn (India)
- **Smart Matching**: AI-powered matching algorithm with ≥80% threshold
- **Excel Export**: Generates `jobs_YYYY-MM-DD.xlsx` with all matches
- **Gmail Notifications**: Daily email with top 20 job matches
- **Tier 1 Autofill**: Playwright-powered form autofill for high-match jobs (≥90%)
- **Secure Credentials**: Windows Credential Manager integration
- **Apply Logging**: Complete audit trail in `apply_log.json`

## Profile

- **Role**: Principal IT Infrastructure Consultant
- **Skills**: Windows Server, Active Directory, VMware ESXi, Azure, PowerShell, SCCM, AWS
- **Location**: Bengaluru, India
- **Experience**: 12+ years

## Installation

### Prerequisites

- [Node.js 18+](https://nodejs.org/)
- npm or yarn
- Windows 10/11 (for Credential Manager support)
- Git

### Setup Steps

1. **Clone or Fork this repository**
   ```bash
   git clone https://github.com/yourusername/job-search-pipeline.git
   cd job-search-pipeline
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Install Playwright browsers**
   ```bash
   npx playwright install chromium
   ```

4. **Run the setup script**
   ```bash
   npm run setup
   ```
   
   This will guide you through:
   - Gmail App Password configuration
   - Apify API Token (optional, for real scraping)
   - Resume path configuration

5. **Configure credentials manually (alternative)**
   
   Copy `.env.example` to `.env` and fill in your credentials:
   ```bash
   copy .env.example .env
   # or on macOS/Linux:
   # cp .env.example .env
   ```
   
   Edit `.env` with your credentials:
   ```env
   GMAIL_EMAIL=your-email@gmail.com
   GMAIL_APP_PASSWORD=your-app-password
   APIFY_API_TOKEN=your-apify-token
   RESUME_PATH=./Job1/Resume_Aravind.docx
   ```

> [!WARNING]
> NEVER commit `.env` or any file containing credentials to Git. See [CREDENTIALS_SETUP_GUIDE.txt](CREDENTIALS_SETUP_GUIDE.txt) for details.

## Usage

### Basic Commands

```bash
# Run full pipeline (Indeed + LinkedIn)
npm run scrape

# Scrape only LinkedIn
npm run scrape:linkedin

# Scrape only Indeed
npm run scrape:indeed

# Test with sample data (no API required)
npm test

# Run with Tier 1 autofill (opens browser for high-match jobs)
npm run apply:tier1
```

### Command Line Options

```bash
# Scrape specific platform
node job-pipeline.js --platform=indeed
node job-pipeline.js --platform=linkedin

# Enable Tier 1 autofill
node job-pipeline.js --apply-tier1

# Test mode (uses sample data)
node job-pipeline.js --test
```

## How It Works

### 1. Job Scraping

The pipeline scrapes jobs from:
- **Indeed**: Using Apify's Indeed scraper
- **LinkedIn**: Using Apify's LinkedIn Jobs scraper

Jobs are filtered by:
- Location (Bangalore, Remote, India)
- Role relevance (Cloud, Azure, VMware, Windows, Infrastructure)
- Freshness (posted within 24 hours)

### 2. Profile Matching

Each job is scored 0-100 based on:

| Category | Weight | Description |
|----------|--------|-------------|
| Role Match | 30 pts | Exact/partial match with preferred roles |
| Skills Match | 30 pts | Skills mentioned in job description |
| Keywords | 20 pts | High/medium/low priority keywords |
| Experience Level | 10 pts | Senior, Lead, Principal, Consultant, etc. |
| Location | 10 pts | Bangalore > Remote > India |

**Penalties**: -20 points for excluded keywords (fresher, entry level, intern, etc.)

### 3. Excel Export

Generates `jobs_YYYY-MM-DD.xlsx` with columns:
- Job Title
- Company
- Platform
- Location
- Apply URL
- Match %
- Matched Skills
- Posted Date
- Timestamp

### 4. Email Notification

Sends Gmail notification with:
- Subject: `Daily Job Matches (≥80%) - DD/MM/YYYY`
- Top 20 matches with:
  - Job title & company
  - Platform & location
  - Match percentage
  - Direct apply URL
  - Top 5 matched skills

### 5. Tier 1 Autofill (Supervised Mode)

For jobs with ≥90% match:
1. Opens browser in supervised mode (visible)
2. Navigates to application URL
3. Waits for your confirmation
4. Autofills:
   - Name
   - Email
   - Phone (if in profile)
   - Resume upload
5. Waits for you to review and submit
6. Logs the attempt

**Note**: This is semi-automated. You must manually review and submit each application.

### 6. Apply Logging

All application attempts are logged to `apply_log.json`:
```json
{
  "timestamp": "2024-01-15T10:30:00.000Z",
  "jobTitle": "Principal IT Infrastructure Consultant",
  "company": "Microsoft",
  "platform": "LinkedIn",
  "applyUrl": "https://linkedin.com/jobs/view/123",
  "matchScore": 95,
  "status": "completed",
  "error": null
}
```

## File Structure

```
Portfolio/
├── job-pipeline.js          # Main pipeline script
├── setup-credentials.js     # Credential setup wizard
├── profile.json             # Your profile & preferences
├── package.json             # Dependencies
├── .env.example             # Environment template
├── .env                     # Your credentials (git-ignored)
├── .gitignore               # Git ignore rules
├── apply_log.json           # Application logs (append mode)
├── jobs_YYYY-MM-DD.xlsx     # Daily job matches
├── Job1/
│   ├── Resume_Aravind.docx  # Your resume
│   └── ...
├── config/
│   └── profileLoader.js     # Profile configuration loader
├── services/
│   ├── scraper.js           # Job scraping services
│   └── matcher.js           # Job matching algorithm
├── utils/
│   └── helpers.js           # Utility functions
├── CREDENTIALS_SETUP_GUIDE.txt  # Detailed credential setup
├── CREDENTIALS_AND_CONFIG_GUIDE.txt  # Configuration reference
└── README.md                # This file
```

## Security

### Credential Storage

**Primary**: Windows Credential Manager (via `keytar`)
- Secure, encrypted storage
- Integrated with Windows security
- No plaintext passwords

**Fallback**: `.env` file
- Ensure `.env` is in `.gitignore`
- Never commit credentials to Git
- Use environment variables in production

### Best Practices

1. **Never hardcode credentials** in scripts
2. **Use Gmail App Password** (not your main password)
3. **Enable 2FA** on Gmail
4. **Rotate API tokens** regularly
5. **Review apply_log.json** for audit trail
6. **Keep `.env` file secure** and never commit to Git

### Quick Security Checklist

- [ ] `.env` file created with your credentials (not committed to Git)
- [ ] Gmail 2FA enabled
- [ ] Using Gmail App Password (not main password)
- [ ] `.gitignore` includes `.env` and credential files
- [ ] Apify API token has appropriate permissions
- [ ] Resume file path is correct and accessible

## Configuration

### Profile Customization

Edit `profile.json` to update:
- Skills & certifications
- Preferred roles & companies
- Keywords (high/medium/low priority)
- Excluded keywords
- Minimum match score
- Location preferences

See [CREDENTIALS_AND_CONFIG_GUIDE.txt](CREDENTIALS_AND_CONFIG_GUIDE.txt) for detailed configuration options.

### Thresholds

Adjust in `config/profileLoader.js` or via environment variables:
- `MIN_MATCH_SCORE`: 80 (default) - Minimum match to include
- `TIER1_THRESHOLD`: 90 (default) - Tier 1 for autofill
- `TIER2_THRESHOLD`: 75 (default) - Tier 2 for review
- `TIER3_THRESHOLD`: 60 (default) - Tier 3 for manual apply
- `TOP_JOBS_EMAIL`: 20 (default) - Jobs in email
- `MAX_RESULTS`: 50 (default) - Max jobs to scrape

## Scheduling

### Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task → "Daily Job Search"
3. Trigger: Daily at 9:00 AM
4. Action: Start a program
   - Program: `node`
   - Arguments: `C:\Temp\Job\Portfolio\Job3\job-pipeline.js`
   - Start in: `C:\Temp\Job\Portfolio\Job3`
5. Check "Run whether user is logged on or not"

### n8n Automation

Import this workflow to n8n:
1. Schedule Trigger (Daily 9 AM)
2. Execute Command: `node job-pipeline.js`
3. (Optional) Slack/Teams notification

## Troubleshooting

### No jobs scraped
- Check Apify API token in `.env`
- Verify internet connection
- Check Apify account credits
- Ensure LinkedIn/Indeed are accessible

### Email not sent
- Verify Gmail App Password
- Check Gmail security settings
- Ensure 2FA is enabled on Gmail
- Verify `GMAIL_EMAIL` in `.env`

### Playwright not working
- Run `npx playwright install chromium`
- Check if resume file exists at `RESUME_PATH`
- Verify apply URL is accessible

### Keytar errors
- Install Visual Studio C++ Build Tools
- Or use `.env` fallback (less secure)

### Matcher errors
- Ensure `profile.json` is valid JSON
- Check that all required fields are present in profile
- Verify job data format from scrapers

## API Costs

**Apify Pricing**:
- Free tier: $5/month credits
- Indeed scraper: ~$0.01 per job
- LinkedIn scraper: ~$0.02 per job
- 50 jobs/day ≈ $1-2/month

**Alternative**: Use sample data (no cost) by leaving `APIFY_API_TOKEN` empty.

## Advanced Usage

### Custom Scrapers

Add new platforms in `services/scraper.js`:
```javascript
async function scrapeCustomJobs() {
    // Your scraping logic
    return jobs;
}
```

### Custom Matching

Modify `services/matcher.js` to:
- Add custom scoring rules
- Adjust weights
- Add company preferences
- Filter by salary range

### Batch Applications

For multiple Tier 1 jobs:
```bash
node job-pipeline.js --apply-tier1
```

The script will:
1. Open each job in browser
2. Autofill form
3. Wait for your confirmation
4. Log the attempt
5. Move to next job

## Support

For issues or questions:
1. Check `apply_log.json` for errors
2. Review console output
3. Verify credentials in `.env`
4. Test with `npm test` (sample data)
5. Review [CREDENTIALS_SETUP_GUIDE.txt](CREDENTIALS_SETUP_GUIDE.txt)
6. Review [CREDENTIALS_AND_CONFIG_GUIDE.txt](CREDENTIALS_AND_CONFIG_GUIDE.txt)

## Reference Links

- [Node.js](https://nodejs.org/)
- [Playwright](https://playwright.dev/)
- [Apify](https://apify.com/)
- [Gmail App Passwords](https://myaccount.google.com/security)
- [How to Use Task Scheduler](https://www.wikihow.com/Open-Task-Scheduler-in-Windows-10)

## License

MIT - Feel free to modify and use as needed.

## Changelog

### v2.0.0 (Current)
- ✅ Indeed + LinkedIn scraping
- ✅ Profile-based matching (≥80%)
- ✅ Excel export with auto-width
- ✅ Gmail notifications
- ✅ Playwright autofill (Tier 1)
- ✅ Apply logging
- ✅ Secure credential management
- ✅ Windows Task Scheduler ready
- ✅ Comprehensive documentation

### v1.0.0 (Legacy)
- Basic LinkedIn + Naukri scraping
- Simple keyword matching
- Excel export only

---

**Built for Aravind** | Principal IT Infrastructure Consultant | Bengaluru

