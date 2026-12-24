# Social Cleanup user guide

[Overview](../README.md) · [Installation](installation.md) · [Choose accounts](#1-choose-the-accounts-and-scope) · [Scan](#2-run-each-read-only-scan) · [Report](#3-build-the-report-and-review-findings) · [Approval](#4-review-individual-actions) · [Receipts](#5-run-approved-tasks-and-import-receipts) · [Help](#troubleshooting)

**You can finish with just a report.** Scanning reads the activity you choose. Every new report opens with zero items selected. You decide whether to prepare any changes after reading it.

All screens here use fictional data. Choose **Try demo** to practice the flow offline. The demo simulates actions and receipts. The [live approval example](#4-review-individual-actions) uses test files to show the controls you'll see with your own accounts.

## 1. Choose the accounts and scope

After [installing the app and skill](installation.md), say **Use Social Cleanup** in Codex. The workspace opens and waits. Select **New scan** if you already have a report open. Export any results you want to keep first.

1. **Sign in** on each site in the browser profile your agent controls. Check the active profile or channel on each site.
2. Check a platform and enter the exact account handle or channel name. For Reddit, use your `u/` username. For LinkedIn, use the personal profile slug from your profile link.
3. Under **Shared activity types**, set the defaults for all accounts. Customize an individual account by changing the boxes on its card. **Use shared activity types** restores the shared choices.
4. Set an optional **Date range** and choose criteria under **Look for**. You can check for harassment, threats, identity attacks, personal information or custom keywords. To find a particular phrase, select **Custom keywords** and enter terms separated by commas.

To review only Instagram likes, check Instagram, enter your handle and leave only **Likes** checked on that card. To include Threads replies in the same report, add Threads and choose **Comments & replies** on its card. Check both cards before starting.

![The selected Instagram card shows its own activity choices alongside the shared defaults, dates and review criteria.](scope.png)

## 2. Run each read-only scan

Say **Start scan** in the same Codex chat once your choices are ready. If you clicked **Start scan** in the app first, leave **Scan instructions** open and say **Start scan** in Codex. The button prepares the instructions. The chat command tells the agent to begin.

The agent verifies each active profile on screen. If it pauses, sign in or switch profiles directly in your browser and tell the agent to continue. Keep the launcher and workspace open.

![The read-only scan shows one account with results and four awaiting results.](scan-progress.png)

The agent returns one result per account. The last result opens **Review findings** automatically. If you lose your place, open **Reports → Open scan instructions** in the same session. **Stop and show results** ends the scan early and records missing coverage.

<details>
<summary>Use a manual handoff or import saved activity</summary>

For a manual screen scan, choose **Start scan** in the app. Copy or download the instructions and give them to a browser-capable agent with the command **Start scan**. Each result needs the current `scan_id`, exact account and coverage notes. Choose **Done** and use **Paste scan results → Add scan results** or **Import scan file** on the matching account card.

![Scan instructions list the selected profiles and include controls for copying or downloading the task.](scan-task.png)

For offline files, open **Manual scan or file import** on a selected card, supply files for each selected account and choose **Build report**. See the [supported import formats](development.md#import-files). The exported HTML report is for reading. For a new import, use the original account scan files.

</details>

## 3. Build the report and review findings

Start with **Scan coverage** to check what the agent could see. In **Inbox**, click an item's text to read the explanation. Use **Open original** to check the conversation or media where a link is available. Use the checkbox only when you want to include that specific action in your review.

![The demo Inbox shows a flagged comment with the surrounding context, reason and proposed action. Zero items are selected.](inbox.png)

| Report tab | What it tells you |
| --- | --- |
| **Flagged** | A local rule or the scanning skill found a possible match. Check the reason and the original before deciding. |
| **Needs context** | The agent or app needs more information, such as surrounding replies or missing media. |
| **No match** | The evidence available for this item didn't match your selected criteria. |
| **All** | Every item included in this report, across all three categories. |

Use **Timeline** to inspect a month. Search or narrow by account to find an item. **Selections persist across filters**, so check the total at the bottom, including hidden items. **Clear** resets the selection.

![The Timeline groups activity by month. Two example rows remain selected after changing views.](timeline.png)

### Understand coverage

**Scan coverage** lists counts and notes for each account. Compare the visible history with your requested activity and dates. An inaccessible Likes view, missing media or limited history can leave gaps even when the report shows zero flagged items.

- A date filter excludes records with an unknown activity date. Leave both fields blank to include accessible undated items. An original post's publication date can differ from the date you liked it.
- On Facebook and LinkedIn, the **Likes** filter covers only the Like reaction. **Reposts & shares** includes identifiable shares you published on Facebook, LinkedIn reposts and native Threads reposts.
- If an activity type is missing, check the site's activity view directly.

![The coverage dialog shows a separate count and coverage note for each demo account.](coverage.png)

### Save a report and finish

Choose **Save report** for a readable HTML file or **Save JSON** for structured data. You can exit here. Keep the saved files private because they can include handles, links and excerpts. If you plan to act on the current report, keep the workspace running.

## 4. Review individual actions

To make a change, check only the rows you want. For example, if four likes are flagged and you want to remove one, select that one row. Choose **Review 1 action** and check that the account, text and action match.

| Proposed action | What changes if you confirm |
| --- | --- |
| Delete a post, comment or video | Removes your own published content. Deletion can be permanent. |
| Remove like | Removes your reaction. The other person's original stays in place. |
| Undo repost | Removes your repost. A LinkedIn repost with your thoughts can also include text you added. |
| Move shared post to Trash | Moves the identified share on your Facebook profile to Trash where available. The task leaves Trash intact. |

**Remove** drops an item from the proposed list. **Cancel** takes you back to the report. When every row is correct, choose **Prepare approved tasks**. The app creates one pending task per selected account.

![Two pending choices show their source text, account, action and Remove controls above the Prepare approved tasks button.](approval-live.png)

In **Activity**, choose **Edit selection** to change an account’s pending choices or **Cancel task** to withdraw them. Either option invalidates that pending task. Check the new selection before preparing it again.

![Each pending account has Open cleanup task, Edit selection and Cancel task controls.](pending.png)

<details>
<summary>Why the demo has a different confirmation button</summary>

**Try demo** uses **Confirm 2 selected actions** to generate sample results locally. Live accounts use the pending tasks and agent confirmation described above.

![Demo review shows a comment deletion and a like removal with a simulated confirmation button.](approval.png)

</details>

## 5. Run approved tasks and import receipts

1. In **Activity**, choose **Open cleanup task**. Ask your agent to show the signed-in account and the exact changes. Confirm only the items you intend to authorize.
2. The agent checks that the task still matches, chooses **Start approved cleanup** and verifies the account and original item before each change. It skips ambiguous targets and checks the outcome on screen.
3. The agent returns a receipt through **Paste receipt** or **Import skill receipt**. A running task stays locked while it awaits results. If interrupted, have the agent check each outstanding item before retrying.
4. Check **Action results** in **Activity**. **Verified** means the agent supplied screen evidence. **Unverified** means the outcome still needs checking. Read the reason for any **Skipped**, **Failed** or **Stopped** result. Save a copy with **Export receipt**.

![The demo shows one verified comment deletion and one unverified like removal.](activity.png)

## Troubleshooting

| Problem | Next step |
| --- | --- |
| Codex can't find the launcher skill | Check the [installed folder](installation.md#use-the-launcher-skill-in-codex) for an extra nested folder. Restart Codex and open a fresh chat. |
| The app shows instructions and waits | Say **Start scan** in the chat that opened the workspace. Check that the agent can see the app tab and your signed-in browser. |
| A login screen or different profile appears | Sign in directly, switch to the requested profile or channel and ask the agent to resume the same scan. |
| An account has zero results | Open **Scan coverage**. Check the username, selected activity and date range. Try a narrower activity scope or remove the date filter to include undated items. |
| A checkbox is disabled | A live task needs an exact source link or ID. Check **Activity** for an existing task or result. |
| The app rejects a file or receipt | Match the account, scan or task ID and item IDs to the current session. A canceled or replaced task is no longer valid. |
| The workspace tab stopped responding | Keep the launcher running and reopen its complete session URL. Restarting the launcher begins a fresh session. |

Before exiting, export the report and receipts you want to keep. **Settings → Exit application** ends the local session.
