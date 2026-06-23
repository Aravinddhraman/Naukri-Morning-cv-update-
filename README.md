# Daily Naukri Update
[![license](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](https://github.com/Aravinddhraman/Naukri-CV-Updated-Daily-Morning/blob/master/LICENSE) 
[![Test](https://github.com/Aravinddhraman/Naukri-CV-Updated-Daily-Morning/actions/workflows/main.yml/badge.svg?branch=master)](https://github.com/Aravinddhraman/Naukri-CV-Updated-Daily-Morning/actions/workflows/main.yml)
[![made-with-python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg)](https://www.python.org/) 


### Selenium and Python powered automation script

This script automates information updates on the job portal "Naukri". Most recruiters may filter users with the most recent updates on their profile.

Use this script to update your Naukri Profile on schedule every day; this can be completed in seconds.

In order to use this, you need Git, Python 3, and Google Chrome on your machine.


## Installation

 - Install [Python 3.10+](https://www.python.org/getit/) and run the below commands
  - Clone or Fork this repository
    ```bash
    git clone https://github.com/Aravinddhraman/Naukri-CV-Updated-Daily-Morning.git
    cd Naukri-CV-Updated-Daily-Morning
    pip install --upgrade pip
    ```
  - For detailed step-by-step instructions, see [USAGE.txt](USAGE.txt)
 - Create a virtual environment for installing dependencies
   ```
   python3 -m venv .venv
   ./.venv/bin/activate.ps1  # or  ./.venv/Scripts/Activate.ps1
   # source ./.venv/bin/activate  # command for macOS/linux
   # Install dependencies
   pip install -r requirements.txt
   ```
 - Set up secure file permissions
   ```
   # Linux/macOS:
   bash setup_permissions.sh
   
   # Windows (PowerShell as Administrator):
   icacls .env /inheritance:r /grant:r "$env:USERNAME:R"
   ```
 - Create your `.env` file from the template
   ```
   cp .env.example .env
   # Edit .env with your actual credentials (DO NOT commit this file!)
   ```
 > [!WARNING]
   > NEVER commit `.env` or any file containing credentials to Git. See [SECURITY.md](SECURITY.md) for details.

### Run the Script
```bash
python naukri.py
```


## Browsers support

| [<img src="https://raw.githubusercontent.com/alrra/browser-logos/master/src/chrome/chrome_48x48.png" alt="Chrome" width="24px" height="24px" />](http://godban.github.io/browsers-support-badges/)<br>Chrome |
| --------- |
| last 10 versions


## Contribute

Contributions are always welcome!

Please read the [contribution guidelines](contributing.md) first.

## Security

See [SECURITY.md](SECURITY.md) for complete security guidelines.

Quick checklist:
- [ ] `.env` file created with your credentials (not committed to Git)
- [ ] Run `python check_git_safety.py` to verify no secrets in Git history
- [ ] File permissions set via `setup_permissions.sh`
- [ ] Naukri account has 2FA enabled (if supported)

## Disclaimer

This script is not affiliated with or endorsed by Naukri.com.

It is intended for personal use to help improve profile visibility, but results are not guaranteed. Effectiveness may vary based on recruiter behavior and platform factors.

Ensure compliance with Naukri.com's terms of service. The script does not store or share personal data. Use responsibly and at your own risk.


## Contributors

 - Aravindh Dharaman ([Aravinddhraman](https://github.com/Aravinddhraman))

## Donate

[![BuymeCoffee Badge](https://img.shields.io/badge/-Buy%20a%20Coffee-ff813f?style=flat-square&logo=data%3Aimage%2Fpng%3Bbase64%2CiVBORw0KGgoAAAANSUhEUgAAADAAAAAwCAIAAADYYG7QAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAAEnQAABJ0Ad5mH3gAAAP5SURBVFhH7ZdrTFNnGMfftvSUXmTcBtNCWy6mXBRoAZWL1GAgIRnSiGOZkmF0W3YpJEYXtIm3qPEWP%2BgHRRogQLgmEmPiEpOZGBSX%2BAUZLES3%2Bc0PRiMJX5a5ubPnlCMxT9tznrcDYxae%2FD6c0vP%2Bn185p%2B95ysTjnveKFSE1VoTU%2BF8Ina3NIjL4ST5aqwq30K3PCxzpViLVztVouSrcQk1FaSK59Hr93b0ulKAMn9Bs6wboIXcjVGlJcYt7DQpRhiRUk5UAVGfEGwTw4a7sZPNCQkNOMkoOhSQUo9OWlZXV%2FIdqbm622WwNeakoORSqUFdXl3wZoq3GxsalFBIEvdEYC5gAkxEwA2bTIpa3juGthXOAhVWAwSAsmdD%2B8rRUi%2FChWV%2FsENz5zJXHioBcVpjLCnJYgZOtfwO8LARypXfhHDjZ7WDF6UyjYVszEyAHJYdCEgJ2FaRAonh6o%2Fg74yPAnhxhULd3F6LMsFCFTlQ7rHEG6fhRSEsFppl4kf3wtST09EDZ24GRoApNf1cCoT996RJvWXBXBX6UhL4qZ5vSLSgwElShv45WgVCP1yneiMddFbgmCXmyNLtdH6HASFCFAGeyqb0yXey14a4KjEhCKas0Z2oyUVokOIRgn5W2Wq77OsCen5JuoOufUR%2F7JKHLH6%2B1J1kSLUZTrAEO7FaBSrKwOkGAsiaY7fGxKDYsJKHxPUXwKdva2k5EWy6Xy5OdgmLDQhKaO1QBQqOjo%2FJTgL%2Fchet9G60oNizUe2ibM8nr9crxnDUzMwOfZ%2BIL0mBEFfJX2bIz7HIHzhoaGgKheX8lygwLVWhoR64UOj8vN%2BEpv9%2BfnRqPAiNBFZoJ7tQTExNyE56qr6%2F35i%2FDxijE6Do6OuQmPJVhSzvssaO0SHAIua0f%2BHw%2BuQm55ubmpG9oUx5KiwSHUEtRqmdzpdyHXOPj4yA021qK0iLBIQS%2FyCC6s7MTNqTh4eGBgYG%2Bvr6enh6YbuGPcDUDgUB3d3dvb29%2Ff%2F%2Fg4ODIyMjY2FhdXd0GexKKUoBDCAYaEEKl1Wr0MRqDQWuM1QmCVqfTwHCIao%2BbekcDHELAy4MV%2FdtzwOzPB9q%2FH7N%2Ffgt5mgZ5%2FSt7dZ%2F9cYElGnWwy79oL0c5CvAJAb%2F4SqU9V3VMC45m5bZVaLkq3EKvj1V1NRDGtOBoxnWxFuAWAr6vIIxpwdHsXC11LlskGqF6Z5L6mBZgz06yGzvXobWqRCMEX5xXR6rESS2WWGRS%2Bvdc%2FTSqcPSaAgj9%2FG2JeE%2FAHovckYT2bXmHQudrM6eumKZusvBcYlPtrDLzXQmlxRmk%2FY5QaCGFaNY8%2FKaYCFpIIRqhZWVFSI0VIWWOe%2F4FR6A6eCoawHAAAAAASUVORK5CYII%3D&logoColor=white&link=https://www.buymeacoffee.com/navchandar//)](https://www.buymeacoffee.com/navchandar/) 

## Reference Links

[Python 3+](https://www.python.org/downloads/)

[Selenium 3+](https://www.selenium.dev/downloads/)

[Google Chrome](https://www.google.com/intl/en/chrome/?standalone=1)

[Chrome Driver](https://developer.chrome.com/docs/chromedriver/downloads)

[How to Use Task Scheduler](https://www.wikihow.com/Open-Task-Scheduler-in-Windows-10)

## Documentation

- [USAGE.txt](USAGE.txt) - Complete usage guide with setup, scheduling, and troubleshooting
- [SECURITY.md](SECURITY.md) - Security best practices
- [contributing.md](contributing.md) - Contribution guidelines
