# GitHub setup (first repository)

Repository name:

`endometrial-cancer-enhancer-rewiring`

## A. Create the empty remote repository

1. Sign in to GitHub (create an account and verify your email first if needed).
2. Choose **New repository**.
3. Repository name: `endometrial-cancer-enhancer-rewiring`.
4. Choose **Public** if you want internship reviewers to see it.
5. Do not pre-create a README, `.gitignore`, or licence; this starter folder already contains project files.
6. Create the repository and copy its HTTPS URL.

## B. Prepare WSL Ubuntu

```bash
sudo apt update
sudo apt install -y git python3 unzip
python3 --version
git --version
```

Set your Git commit identity using your preferred display name and the email verified on GitHub:

```bash
git config --global user.name "Your Display Name"
git config --global user.email "YOUR_VERIFIED_GITHUB_EMAIL"
```

## C. Enter the extracted project folder

After extracting the starter ZIP, use `cd` to enter `endometrial_day1_starter`. If you extracted it under Windows Downloads, first locate your Windows profile folder:

```bash
ls /mnt/c/Users
```

Then use the matching profile name in a path such as:

```bash
cd /mnt/c/Users/YOUR_WINDOWS_PROFILE/Downloads/endometrial_day1_starter
```

If you extracted elsewhere, change that path accordingly.

## D. Validate and download Day 1 data

```bash
python3 scripts/validate_manifest.py
python3 scripts/download_day1.py --check-only --max-mb 150
python3 scripts/download_day1.py --max-mb 150
```

Inspect the final report:

```bash
column -t -s $'\t' data/metadata/download_report.tsv | less -S
```

The download script writes the exact byte sizes and SHA-256 checksums. It checks gzip integrity and enforces the cumulative 150 MB budget.

## E. Publish the starter files to GitHub

From inside the project directory:

```bash
git init -b main
git add .
git status
git commit -m "Set up endometrial cancer epigenomics project"
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/endometrial-cancer-enhancer-rewiring.git
git push -u origin main
```

Replace `YOUR_GITHUB_USERNAME` with your GitHub username. GitHub may ask you to authenticate in a browser; use GitHub's browser/device authentication, not your account password as a Git password.

If Git says `remote origin already exists`, inspect it with `git remote -v` before changing anything.
