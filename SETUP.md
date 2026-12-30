# Setup

## Files (keep these names and folders)
    README.md
    scripts/generate_stats.py
    assets/*.svg
    assets/generated/{stats,languages,activity}.svg
    .github/workflows/snake.yml
    .github/workflows/profile-stats.yml

## Install
1. Open the repository `jeet-jana/jeet-jana`. If it does not exist, create it as **Public** with that exact name.
2. If it already has a README, save a copy first. This one replaces it.
3. Unzip, then from a terminal (`.github` is a hidden folder, so the web uploader can miss it):

       git clone https://github.com/jeet-jana/jeet-jana.git
       cp -r profile/. jeet-jana/
       cd jeet-jana
       git add -A
       git commit -m "New profile README"
       git push

   The default branch must be `main`. If yours differs, change `branches: [main]` in both workflows.
4. Settings > Actions > General > Workflow permissions: choose **Read and write permissions**, then Save.
5. Actions tab: run **Contribution snake** and **Profile stats** with "Run workflow".

## Test
- Both runs show a green tick.
- An `output` branch holds `github-snake.svg` and `github-snake-dark.svg`.
- Your profile shows numbers in place of "Waiting for the first workflow run". Hard refresh; images can be cached for a few minutes.

## What updates automatically (daily)
Public repositories, stars, followers, following, contributions, current and longest streak,
languages, the 52-week graph and the snake. Project cards and text are fixed; edit them by hand.
The 84.43% figure comes from your notebook output, so update it if you retrain.

Languages are measured by bytes in your public non-fork repositories, excluding Jupyter Notebook.
Private contributions count only if GitHub exposes them on your public profile.

## External dependencies
- GitHub Actions and the GitHub GraphQL API
- `actions/checkout@v6`
- `Platane/snk/svg-only@v3` (third-party action that draws the snake)
- Your two live demos (Vercel and Streamlit)

No third-party badge, typing or stats image services are used. All other images live in your repository.
GitHub can disable scheduled workflows in an inactive repository; re-enable them in the Actions tab.

## Verification status (30 Dec 2026)
| Item | Status |
|---|---|
| SVG files parse, README image paths exist, workflow YAML parses | Checked |
| Streak calculation | Checked with sample cases |
| Card layout | Checked in a headless browser with sample data (not shipped) |
| Workflows and GraphQL queries | **Not run**; step 5 is the first real test |
| Adult Income demo | Page loads; a prediction was not submitted |
| Adult Income and Student repositories | Read |
| Fuel Efficiency repository | **Not checked**; link is from your brief |
| Student live app | **Not checked**; link is from that repository's README |
| LinkedIn | Matches both project READMEs; page not opened |

## Optional
Public email: add below the last LinkedIn link in README.md, using your address:
`· [Email](mailto:you@example.com)`
