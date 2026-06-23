# Security Best Practices for Naukri Automation Script

## 🔐 Credential Protection

### 1. Use Environment Variables (Implemented)
The script now uses `python-dotenv` to load credentials from a `.env` file instead of hardcoding them in `constants.py`.

**Setup:**
```bash
# Copy the example file
cp .env.example .env

# Edit .env with your actual credentials
# (Use your preferred text editor)
nano .env
```

**Never commit `.env` to version control!** It is already in `.gitignore`.

### 2. Alternative: System Environment Variables
For extra security, set credentials as system environment variables instead of using a `.env` file:

**Windows (PowerShell):**
```powershell
[System.Environment]::SetEnvironmentVariable("NAUKRI_USERNAME", "your_email@example.com", "User")
[System.Environment]::SetEnvironmentVariable("NAUKRI_PASSWORD", "your_password", "User")
[System.Environment]::SetEnvironmentVariable("NAUKRI_MOBILE", "9876543210", "User")
```

**Linux/macOS:**
```bash
export NAUKRI_USERNAME="your_email@example.com"
export NAUKRI_PASSWORD="your_password"
export NAUKRI_MOBILE="9876543210"
```

### 3. Use a Secrets Manager (Advanced)
For production use, consider using a secrets manager:

- **Windows:** Windows Credential Manager
- **macOS:** Keychain
- **Linux:** GNOME Keyring or KDE Wallet
- **Cross-platform:** 
  - [HashiCorp Vault](https://www.vaultproject.io/)
  - [AWS Secrets Manager](https://aws.amazon.com/secrets-manager/)
  - [Azure Key Vault](https://azure.microsoft.com/services/key-vault/)

Example using `keyring` library:
```python
import keyring

# Store password once
keyring.set_password("naukri", "username", "your_email@example.com")
keyring.set_password("naukri", "password", "your_password")

# Retrieve in script
username = keyring.get_password("naukri", "username")
password = keyring.get_password("naukri", "password")
```

---

## 🛡️ Additional Security Measures

### 4. File Permissions
Restrict access to sensitive files:

**Linux/macOS:**
```bash
chmod 600 .env           # Only owner can read/write
chmod 600 naukri.log     # Protect log file (may contain URLs with tokens)
```

**Windows:**
```powershell
# Right-click .env → Properties → Security → Remove all users except yourself
```

### 5. Avoid Logging Sensitive Data
The current script logs page titles and URLs, which may contain session tokens. Consider:

```python
def log_msg(message):
    """Print to console and store to Log (sanitized)"""
    # Redact potential tokens/secrets
    sanitized = message
    for pattern in [USERNAME, PASSWORD]:
        if pattern and pattern in sanitized:
            sanitized = sanitized.replace(pattern, "***REDACTED***")
    print(sanitized)
    logging.info(sanitized)
```

### 6. Use a Dedicated Browser Profile
Create a separate Chrome profile for automation to isolate cookies and sessions:

```python
def LoadNaukri(headless):
    options = webdriver.ChromeOptions()
    # Use a dedicated profile directory
    options.add_argument("--user-data-dir=./chrome_profile")
    # ... rest of options
```

### 7. Enable Two-Factor Authentication (2FA)
If Naukri supports 2FA, enable it on your account. Note: This script may not work with 2FA enabled unless you modify it to handle OTP input.

### 8. Regular Password Rotation
Change your Naukri password periodically, especially if:
- You've shared the script with others
- You suspect any exposure
- The `.env` file was accidentally committed

### 9. Monitor Account Activity
Regularly check your Naukri account for:
- Unusual login locations
- Unknown sessions
- Unexpected profile changes

### 10. Use a Virtual Environment
Always run the script in an isolated virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

---

## ⚠️ Security Checklist

Before running the script, verify:

- [ ] `.env` file exists and contains your credentials
- [ ] `.env` is listed in `.gitignore`
- [ ] You have NOT committed `.env` to Git history (if you have, remove it with `git filter-branch` or `git filter-repo`)
- [ ] File permissions restrict access to `.env` and `naukri.log`
- [ ] You're using a virtual environment
- [ ] Naukri account has 2FA enabled (if supported)
- [ ] You understand the script's behavior (especially PDF modification)

---

## 🚨 If Credentials Are Exposed

If you accidentally commit `.env` or expose credentials:

1. **Immediately change your Naukri password**
2. **Review Git history** and remove the file:
   ```bash
   # Remove from current commit
   git rm --cached .env
   
   # Remove from history (use with caution!)
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch .env" \
     --prune-empty --tag-name-filter cat -- --all
   
   # Force push (if already pushed)
   git push origin --force --all
   ```
3. **Check for unauthorized access** to your Naukri account
4. **Consider using a password manager** to generate and store strong passwords

---

## 📚 Further Reading

- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [Python-dotenv Documentation](https://pypi.org/project/python-dotenv/)
- [Gitignore.io](https://www.toptal.com/developers/gitignore) (generate `.gitignore` files)