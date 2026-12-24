# Social Cleanup

A local multi-agent workspace for reviewing your Instagram, X and YouTube activity.

**Scan first, save a report, choose individual items, confirm and check the outcomes.** A scan makes zero account changes. Every report starts with zero actions selected.

![Split inbox](docs/inbox.png)

## Get started

1. Open the [GitHub Releases](https://github.com/rishmesheriff/social-cleanup/releases) page and download **SocialCleanup-Windows.exe**.
2. Double-click the executable. It opens a private local workspace in your default browser. Keep the small launcher window open.
3. Choose **Try demo** to explore the full process offline.
4. Select a real account, choose a source, check the scope and start a scan.
5. Save a readable HTML report or JSON file, or choose specific items by checkbox. Use **Review actions** to inspect your selection before confirming.
6. When finished, go to **Settings → Exit application**.

The Windows binary is unsigned. Windows may display the publisher as unknown. A SHA-256 checksum is provided in the release.

### Run from source (Windows, macOS, Linux)

Install Python 3.10 or newer, download the source ZIP from GitHub and unzip it. Open a terminal in that directory:

    python app.py

On macOS or Linux, use python3 if appropriate. No Python packages are required. The app uses the default browser and a randomly assigned local port.

## Review layouts

- Split inbox — findings, proposed action, evidence and context in a single workspace.
- Timeline — month-by-month view with the same rows, report and selection.
- Final confirmation — each selected item, account and consequence.
- Receipt — verified, skipped, unverified or manual follow-up.

![Timeline](docs/timeline.png)

## Real accounts

| Network | Read-only sources | Connected actions |
|---|---|---|
| Instagram | Instagram JSON activity files, normalized JSON/CSV, or a browser-capable agent using the included skill | Review-first skill task or manual follow-up |
| X | X archive tweets.js / like.js, normalized files, or authorized user API | Delete an authored post/reply or remove a like |
| YouTube | Normalized files or authorized user API (own comments on supplied video IDs, liked video metadata) | Delete a verified authored comment or remove a like |

The three original skills are included under skills/. They contain platform-specific instructions for finding your own activity, contextual review, author identity checks and targeted actions. The first build uses their scan-only and review-first workflows.

### Use a published skill with your browser-capable agent

Select an account, enter its exact handle and choose the content types and dates. Click **Get scan skill task**. Open the downloaded Markdown in a browser-capable agent that can safely access the signed-in platform. The task contains the relevant published skill and a JSON export schema. Ask the agent to complete its scan-only task and save its JSON report. Import that file here.

For archive or skill-scan entries, the application prepares a follow-up task containing only the individual approved items. Download it from **Activity → Download selected skill tasks**, run it in your browser-capable agent, and confirm the exact account and items there. You can also open the original and follow the platform controls manually. Those entries stay marked manual in the app; verify the result with the platform or the agent's receipt.

### Import files

Use selected activity JSON files or a ZIP containing supported files (maximum 40 MB of activity files). Instagram comments and likes JSON and X tweets/likes archive JS are recognized. Other sources, including YouTube history, can be supplied in normalized JSON or CSV:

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

Types are post, comment, like, repost, video and save. Unknown dates can be blank. The optional assessment captures a contextual finding from the skill; the report labels it as imported evidence and requires your decision. The account must match the selected handle when supplied. Only own activity should be included. Direct messages, chats and drafts are excluded. Missing context is surfaced in the report. Archive rows remain review-first skill tasks even if a source ID is present.

### Advanced official API mode

This optional mode requires your own provider-authorized OAuth user access token, a matching handle, appropriate permission and any applicable API quota. Tokens are never stored on disk. A regular account login does not produce a token for the app automatically.

- X requires a user-context token with read access for identity, posts and likes. Write permission is needed for deletion and unlike. See the [X API authentication and documentation](https://docs.x.com/x-api).
- YouTube requires a channel-authorized token with YouTube Data API permission. The connected comments scan covers only the video IDs you enter, up to 25. See the [YouTube Data API authorization guide](https://developers.google.com/youtube/v3/guides/authentication).

The first build uses conservative API page limits. A returned history is not guaranteed to cover an entire lifetime. Look at **Scan coverage**. The YouTube connector reviews video title and description only. X likes and YouTube likes may have no known interaction date, and date filters exclude unknown dates.

## Local review and privacy

Local rules look for selected categories such as targeted harassment, threats and identity attacks. Rules provide leads and can miss nuanced language. Quotation, ambiguous wording, missing text or media and custom keyword matches need human context. Review the evidence before acting. A no-match label means the selected local rules did not match. The optional external skill route gives a contextual review in your chosen agent environment.

Each selected account has an independent worker. The workspace coordinator combines the report. A separate executor checks connected account identity and source version against the selected items before sending an approved action. It consumes approval once and records service-specific outcomes. An unverified action requires checking the original before any retry. Closing the process clears its in-memory data; downloaded reports and skill tasks remain in the user's chosen folder.

## First-release limitations

This is an early preview. The connected X/YouTube request paths are implemented and guarded, but still need disposable-account end-to-end qualification. Instagram connected actions require a separate browser-capable agent or manual controls. Account history availability varies by provider and source.

The app is open source under MIT. The published skills are credited to Rishme Sheriff. See [Instagram](https://github.com/rishmesheriff/instagram-social-cleanup), [X](https://github.com/rishmesheriff/x-social-cleanup) and [YouTube](https://github.com/rishmesheriff/youtube-social-cleanup).

## Development

    python -m unittest discover -s tests -v
    python -m pip install pyinstaller
    python -m PyInstaller --noconfirm --onefile --name SocialCleanup-Windows --add-data "static;static" --add-data "skills;skills" app.py

The package uses a standard console launcher. Optional browser tests require Playwright and Edge on Windows.
