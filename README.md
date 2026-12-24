![Social Cleanup — Scan your history. Choose what to remove.](docs/banner.svg)

[**Download for Windows**](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SocialCleanup-Windows.exe) · [**Get the Codex skill**](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SocialCleanup-Skill.zip) · [Install](docs/installation.md) · [User guide](docs/user-guide.md) · [Releases](https://github.com/rishmesheriff/social-cleanup/releases) · [MIT license](LICENSE)

Social Cleanup helps you review your own posts, comments, likes and shares across eight platforms. Search the combined report, check the original activity and decide which individual items to remove.

> [!IMPORTANT]
> **The scan is read-only. Every report starts with zero items selected.** You can stop after saving the report. Changing an account requires you to select items, review the proposed actions and confirm the exact changes with your agent.

![The demo report shows flagged activity, the reason for each finding and an empty selection.](docs/inbox.png)

## Get started

| I want to… | What I need |
| --- | --- |
| Try the app with fictional data | Open the [Windows app](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SocialCleanup-Windows.exe) and choose **Try demo**. The demo runs offline. |
| Scan my signed-in accounts | Install the [app and Codex launcher skill](docs/installation.md). Use a Codex session with browser or computer control. **Sign in to every selected platform** in the browser profile Codex controls. |
| Run from source | Use [Python 3.10 or newer](docs/installation.md#run-from-source) on Windows, macOS or Linux. |

The app includes eight platform skills. Your agent works through visible browser controls. You don't need social platform API keys. Your agent provider sets its own pricing.

### Your first scan

1. Say **Use Social Cleanup** in Codex. The workspace opens and waits for your choices.
2. Select the accounts, enter each handle or channel and choose the activity to review. For a first scan, try **Likes** on Instagram over the last month.
3. Say **Start scan** in Codex. The agent checks each signed-in profile and returns the results automatically. Open **Scan coverage** to check which dates and activity were accessible.
4. Choose **Save report** for an HTML copy. To consider a change, check the box beside that specific item and choose **Review actions**.

[Follow the illustrated walkthrough](docs/user-guide.md) · [Check the downloads](docs/installation.md#verify-the-downloads) · [Troubleshooting](docs/user-guide.md#troubleshooting)

## What can I remove?

You can delete a comment you wrote, remove your like, undo a repost or remove a post you published where the platform offers that control. Removing a like leaves the original post in place. **Deleting your own content can be permanent.** Check the account, text and action on every row before you prepare a task.

![Two example actions awaiting review. One moves a Facebook share to Trash and the other removes a LinkedIn like. Each row has a Remove button.](docs/approval-live.png)

**Prepare approved tasks** creates a pending task for each account. In **Activity**, you can edit the selection or cancel a pending task. The agent asks for confirmation before acting, checks the result on screen and returns a receipt. [Review approvals and receipts](docs/user-guide.md#4-review-individual-actions)

## Supported platforms

| Platform | Activity you can choose |
| --- | --- |
| [Instagram](skills/instagram-social-cleanup/SKILL.md) | Posts, Reels, comments, replies, likes and visible reposts |
| [YouTube](skills/youtube-social-cleanup/SKILL.md) | Channel posts, videos, Shorts, comments, replies and visible likes |
| [X / Twitter](skills/x-social-cleanup/SKILL.md) | Posts, replies, likes and reposts |
| [Reddit](skills/reddit-social-cleanup/SKILL.md) | Your own posts and comments |
| [TikTok](skills/tiktok-social-cleanup/SKILL.md) | Published posts and videos, likes and reposts |
| [Facebook](skills/facebook-social-cleanup/SKILL.md) | Personal profile posts, comments, Likes and shares you published |
| [LinkedIn](skills/linkedin-social-cleanup/SKILL.md) | Personal profile posts, comments, Likes and reposts |
| [Threads](skills/threads-social-cleanup/SKILL.md) | Posts, replies, likes and native reposts |

Available history varies by account and platform. The agent records gaps when a site hides items, dates or controls. [Understand coverage](docs/user-guide.md#understand-coverage)

## Screenshots

| [Choose accounts and criteria](docs/scope.png) | [Track a read-only scan](docs/scan-progress.png) |
| --- | --- |
| ![A sample Instagram account with its own activity filters.](docs/scope.png) | ![One account has returned results and four are waiting.](docs/scan-progress.png) |
| **[Explore the timeline](docs/timeline.png)** | **[Check action results](docs/activity.png)** |
| ![Monthly bars and two selected demo findings.](docs/timeline.png) | ![A simulated receipt shows one verified action and one that needs checking.](docs/activity.png) |

All screenshots use fictional accounts and sample activity. [See every step in the user guide](docs/user-guide.md)

## Privacy

The workspace holds the current session in memory on your computer. Save any reports and receipts you want to keep before exiting. The session link, exported files and agent instructions can contain private information. Your agent processes the screens and data it receives under its own settings.

## Development and license

[Build from source](docs/development.md) · [Import formats](docs/development.md#import-files) · [Screen-control rules](AGENTS.md) · [Report an issue](https://github.com/rishmesheriff/social-cleanup/issues)

Social Cleanup is released under the [MIT License](LICENSE). You may use, modify and distribute it, including commercially. Include the copyright and permission notice when distributing copies or substantial portions.
