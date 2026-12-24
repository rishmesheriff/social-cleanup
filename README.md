# Social Cleanup

A local workspace for reviewing Instagram, X, YouTube, Reddit, TikTok, Facebook, LinkedIn and Threads activity. Each skill uses visible controls in a signed-in browser.

**Scan first, save a report, choose individual items, confirm and check the outcomes.** A scan makes zero account changes. Every report starts with zero actions selected.

![Split inbox](docs/inbox.png)

## Get started

> **Sign in before scanning a real account.** Open each selected platform in the browser profile your agent controls. Sign in and switch to the exact account or channel you plan to review. The demo works without signing in.

1. Open the [GitHub Releases](https://github.com/rishmesheriff/social-cleanup/releases) page and download **SocialCleanup-Windows.exe**.
2. Double-click the executable. It opens a private local workspace in your default browser. Keep the small launcher window open.
3. Choose **Try demo** to explore the full process offline.
4. In Social Cleanup, enter the handle you signed into on each platform. Set the scope and choose **Open scan task**. Copy the instructions into your browser-capable agent or attach the downloaded task.
5. Import the JSON scan report and select **Build report**. Save a copy, or select individual items and use **Review actions → Prepare approved tasks**.
6. Open each approved task in the browser-capable agent, confirm the proposed actions there and import the JSON receipt in **Activity**.
7. When finished, go to **Settings → Exit application**.

The Windows binary is unsigned. Windows may display the publisher as unknown. A SHA-256 checksum is provided in the release.

### Run from source (Windows, macOS, Linux)

Install Python 3.10 or newer, download the source ZIP from GitHub and unzip it. Open a terminal in that directory:

    python app.py

On macOS or Linux, use python3 if appropriate. No Python packages are required. The app uses the default browser and a randomly assigned local port.

## Review layouts

- Split inbox — findings, proposed action, evidence and context in a single workspace.
- Timeline — month-by-month view with the same rows, report and selection.
- Final confirmation — each selected item, account and consequence.
- Activity — pending skill tasks and reported screen verification.

![Timeline](docs/timeline.png)

## Screen-control workflow

The app generates tasks from the skills/ directory. The browser-capable agent uses your signed-in session to inspect visible account history and controls. Each platform gets a separate task, so you can run read-only scans separately and review them together.

| Platform | Activity covered | Where the skill looks |
|---|---|---|
| Reddit | Your own posts and comments | Your profile’s Posts and Comments tabs, then each item’s overflow menu after approval. [Reddit cleanup skill](skills/reddit-social-cleanup/SKILL.md) |
| TikTok | Published posts and videos, likes, and reposts | Profile tabs and exact post controls. If something is absent on desktop, the report identifies the gap for mobile follow-up. TikTok comment history, Stories and LIVE are outside this release. [Published TikTok cleanup skill](https://github.com/rishmesheriff/tiktok-social-cleanup) |
| Facebook | Personal-profile posts and comments | Activity Log and the original comment thread. Approved posts move to Trash when that control is available. [Facebook cleanup skill](skills/facebook-social-cleanup/SKILL.md) |
| LinkedIn | Personal-profile posts and comments | **Me → View profile → Activity → Show all activity**. Older or inaccessible activity is reported as a coverage gap. [LinkedIn cleanup skill](skills/linkedin-social-cleanup/SKILL.md) |
| Threads | Your own threads and replies | Your Threads profile and the exact authored item. [Threads cleanup skill](skills/threads-social-cleanup/SKILL.md) |

If a session has expired or the wrong account is active, sign in or switch accounts yourself in that browser and then resume the task. Enter passwords and verification codes on the platform’s own sign-in page.

You need a browser-capable agent for signed-in work. The Windows download handles reports, selections, task preparation and receipt import. It does not include an agent runtime. Social platform API keys, OAuth setup and API credits are unnecessary for this version. The agent you choose may have its own usage fees.

The scan task asks the agent to return JSON with the exact account, activity, evidence and coverage gaps. The cleanup task lists only approved items and asks the agent to verify account identity and match each item on screen. It asks for confirmation before any clicks that change account data. Items without an exact link or source ID can be reviewed in the report. Activity shows whether a result is still pending or came from a skill receipt.

### Optional offline file import

Use selected activity JSON files or a ZIP containing supported files (maximum 40 MB of activity files). Instagram comments and likes JSON and X tweets/likes archive JS are recognized. For Reddit, TikTok, Facebook, LinkedIn and Threads, use the JSON produced by the screen scan. Normalized JSON and CSV are also supported:

    {
      "items": [
        {
          "network": "youtube",
          "account": "@example",
          "type": "comment",
          "text": "Example comment",
          "date": "2025-01-20",
          "url": "https://www.youtube.com/watch?v=example",
          "source_id": "exact-comment-id",
          "context": "Nearby conversation",
          "assessment": {"status": "context", "category": "harassment", "reason": "The surrounding conversation is needed."}
        }
      ]
    }

Types are post, comment, like, repost, video and save. Unknown dates can be blank. The optional assessment captures a contextual finding from the skill. The account must match the selected handle when supplied. Include only the user's own activity. The app excludes direct messages, chats and drafts from archive imports.

## Local review and privacy

Local rules look for selected categories such as targeted harassment, threats and identity attacks. Rules provide leads and can miss nuanced language. Quotation, ambiguous wording, missing text or media and custom keyword matches need human context. Review the evidence before acting. A no-match label means the selected local rules did not match. The optional external skill route gives a contextual review in your chosen agent environment.

The app processes each selected account's files locally. It accepts results only for items in a matching approved task and labels imported results as coming from the skill. Verify an uncertain result on the original platform before trying again. Closing the process clears its in-memory state. Save reports and receipts before leaving. An agent may handle the evidence under its own data settings.

The app is open source under MIT. The published skills are credited to Rishme Sheriff. See [Instagram](https://github.com/rishmesheriff/instagram-social-cleanup), [X](https://github.com/rishmesheriff/x-social-cleanup), [YouTube](https://github.com/rishmesheriff/youtube-social-cleanup) and [TikTok](https://github.com/rishmesheriff/tiktok-social-cleanup).

## Development

    python -m unittest discover -s tests -v
    python -m pip install pyinstaller
    python -m PyInstaller --noconfirm --onefile --name SocialCleanup-Windows --add-data "static;static" --add-data "skills;skills" app.py

The package uses a standard console launcher. Optional browser tests require Playwright and Edge on Windows.
