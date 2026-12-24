# Social Cleanup

Review your own social activity in one local workspace. Scan with a browser-capable agent, inspect the findings across accounts, and choose individual actions when you’re ready.

[**Download for Windows**](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SocialCleanup-Windows.exe) · [Installation](docs/installation.md) · [Illustrated user guide](docs/user-guide.md) · [Releases](https://github.com/rishmesheriff/social-cleanup/releases)

![Social Cleanup split inbox. The demo lists findings beside the selected item’s text, context, and proposed action.](docs/inbox.png)

## Quick start

If you use Codex, the [Social Cleanup launcher skill](skills/social-cleanup/SKILL.md) opens the app when you say **Use Social Cleanup**. Select your accounts and criteria on screen, then say **Start scan**. The skill waits for that instruction, runs the selected read-only scan and brings back the report. See [installing the Codex skill](docs/installation.md#use-the-launcher-skill-in-codex).

1. **Install and explore.** Download and open SocialCleanup-Windows.exe. Choose **Try demo** to explore the inbox, timeline, and approval screens with fictional data.
2. **Sign in for a real scan.** In the browser profile your agent controls, sign into each platform you want to scan. Switch to the exact profile or channel you want to review.
3. **Choose what to scan.** Enter the account handles and select activity types, dates and reasons. In Codex, say **Start scan** when your selection is ready. If you are handing the task off manually, choose **Prepare scan task**, share it with your browser-capable agent and say **Start scan**. The agent verifies each selected account before reading activity.
4. **Build and review the report.** Import each account’s JSON scan file and choose **Build report**. Review the findings in **Inbox** or **Timeline**, check **Scan coverage**, and save a copy if you want to keep it.
5. **Approve and verify individual actions.** Select the items you want to change, choose **Review actions** and **Prepare approved tasks**, then run each task in your agent. Confirm the exact changes there and import the JSON receipt under **Activity**.

> [!IMPORTANT]
> A scan is read-only, and every new report starts with zero actions selected. For live account work, bring a browser-capable agent that can use your signed-in browser. The desktop app prepares tasks and collects results. The agent uses visible platform controls, so social platform API keys and credits are unnecessary. The demo runs offline without signing in.

## Supported activity

| Platform | What you can review | Skill |
| --- | --- | --- |
| Instagram | Your posts, Reels, comments and visible likes or reposts | [Instagram](skills/instagram-social-cleanup/SKILL.md) |
| X | Your posts, replies, visible likes and reposts | [X](skills/x-social-cleanup/SKILL.md) |
| YouTube | Your comments and replies, uploads, Shorts, channel posts and accessible likes | [YouTube](skills/youtube-social-cleanup/SKILL.md) |
| Reddit | Your own posts and comments | [Reddit](skills/reddit-social-cleanup/SKILL.md) |
| TikTok | Your published posts and videos, visible likes and reposts | [TikTok](skills/tiktok-social-cleanup/SKILL.md) |
| Facebook | Personal-profile posts, comments, Likes and identifiable shared posts. Your approved post or share moves to Trash where available. | [Facebook](skills/facebook-social-cleanup/SKILL.md) |
| LinkedIn | Personal-profile posts, comments, Likes and reposts | [LinkedIn](skills/linkedin-social-cleanup/SKILL.md) |
| Threads | Your posts, replies, likes and native reposts | [Threads](skills/threads-social-cleanup/SKILL.md) |

Coverage depends on the account, available history and what the platform shows on screen. See [how to read coverage and handle partial scans](docs/user-guide.md#understand-coverage).

## Screens

| Screen | What it shows |
| --- | --- |
| [Scan setup](docs/setup.png) | Choose accounts, dates, activity types and review criteria. |
| [Prepare scan task](docs/scan-task.png) | Confirm the selected accounts and activity types, then copy the task for your agent. |
| [Timeline](docs/timeline.png) | Narrow your report to a month while keeping your selection. |
| [Approval](docs/approval.png) | Check the exact account, item and action before preparing a task. |
| [Activity and receipts](docs/activity.png) | See which outcomes were verified and which need follow-up. |

All screenshots show fictional demo data. The [illustrated user guide](docs/user-guide.md) walks through each screen.

## Data and development

Social Cleanup processes scan files and builds reports on your computer. Reports, tasks and receipts can contain excerpts from your activity. Save them where you want to keep them. Your chosen agent handles any data you give it under its own settings.

[Build from source and import formats](docs/development.md) · [Report an issue](https://github.com/rishmesheriff/social-cleanup/issues) · [MIT license](LICENSE)
