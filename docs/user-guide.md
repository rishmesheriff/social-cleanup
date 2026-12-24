# Social Cleanup user guide

[Project overview](../README.md) · [Installation](installation.md)

[Choose a scope](#1-choose-the-accounts-and-scope) · [Run a scan](#2-run-each-read-only-scan) · [Review findings](#3-build-the-report-and-review-findings) · [Approve](#4-review-individual-actions) · [Verify](#5-run-approved-tasks-and-import-receipts)

Start with **Try demo** if you want to learn the workflow using fictional accounts. All screenshots below use fictional data. The approval and results screens show simulated actions.

In Codex, **Use Social Cleanup** opens setup when [the launcher skill is installed](installation.md#use-the-launcher-skill-in-codex). Make your selections there and say **Start scan**. You can also use the app's **Prepare scan task** button to hand the task to a browser-capable agent that waits for the same instruction.

## 1. Choose the accounts and scope

1. Open **New scan** and select the platforms you want to review.
2. Enter the exact handle or channel name for each selected account. On Reddit you can use the u/ prefix. On LinkedIn you can use the personal profile slug.
3. Select the activity types, date range and review criteria. Social Cleanup applies the supported portion of that scope to each platform. For a first run, use a small set of recent posts or comments so you can check the report closely.

If you set a date range, items with unknown activity dates are excluded and noted in **Scan coverage**. Leave the date fields blank if you want the report to include accessible activity with unknown dates.

![Setup shows eight platform choices, a sign-in reminder, activity types, date filters and review criteria.](setup.png)

## 2. Run each read-only scan

1. Sign into each selected platform **in the browser profile your agent controls**. Switch to the exact profile or channel you entered in the app.
2. Say **Start scan** in Codex once you’re happy with the selection. For a manual handoff, choose **Prepare scan task**, then use **Copy instructions** or **Download task** to give it to your browser-capable agent. Say **Start scan** there when ready. For an individual account task, use **Open scan task** on its card.
3. The agent waits for your instruction, checks the signed-in identity on every selected platform, then reads the visible activity and saves one JSON scan file per account. A scan makes zero account changes.
4. An agent that can control this app can import the files and choose **Build report** for you. To import them yourself, close the task dialog and choose **Import scan report** on each matching account card. Then choose **Build report**.

If the agent asks you to sign in, use the platform’s own sign-in page, then resume. If you want to proceed with fewer accounts, change the selection and run the updated scan task.

![The Prepare scan task dialog lists three fictional accounts and their selected activity types, with sign-in, copy and download controls.](scan-task.png)

## 3. Build the report and review findings

- **Inbox** shows the activity list beside an inspector with the selected item’s text, context, review reason and proposed action. Click a row to inspect it. Use **Open original** when a source link is available.
- **Timeline** groups dated items by month. Click a month to narrow the report. A date or account filter preserves your selections outside the current view.
- **Save report** creates a readable HTML file. **Save JSON** saves the report data. You can end the workflow after saving the report.

![The inbox starts with zero items selected and an inspector showing the evidence for one finding.](inbox.png)

![The timeline groups the report by month and shows the active month filter above the findings.](timeline.png)

### Understand the labels

| Label | How to use it |
| --- | --- |
| **Flagged** | Review the text, evidence and reason. A skill finding or local rule identified a possible match. |
| **Needs context** | Open the original or review the surrounding conversation. The item may have ambiguous wording, incomplete media or missing context. |
| **No match** | The reviewed evidence produced no match against the selected criteria. Consider the recorded coverage when interpreting the result. |

### Understand coverage

Open **Scan coverage** to see what each scan actually reached. Platforms can hide older activity, omit media or provide only excerpts. The report records those gaps. On Facebook and LinkedIn, the **Likes** option means the Like reaction specifically. **Reposts & shares** covers identifiable personal-profile shares on Facebook, reposts on LinkedIn and native reposts on Threads. If the site exposes an item’s original posting date but leaves your interaction date unavailable, the report can show the original date as context.

## 4. Review individual actions

1. Check the box beside each item you want to consider. Every new report starts with zero items selected.
2. Choose **Review actions**. Check the account, selected item and exact verb. Use **Remove** to drop an item or **Cancel** to return to the report.
3. Choose **Prepare approved tasks**. Social Cleanup prepares one task per selected account. Each task carries only its approved items.

Deleting authored content can be permanent. A like or repost action applies to your own interaction with the original item. Facebook’s **Move shared post to Trash** applies to the share you published when the site offers that control. Removing a LinkedIn repost that includes your thoughts removes the text you added with it.

![The demo approval screen shows two selected items and the exact action for each, with a Remove control per row.](approval.png)

## 5. Run approved tasks and import receipts

1. Go to **Activity** and choose **Open cleanup task** for the account you want to act on.
2. Copy or download the task and give it to your agent. It verifies the active account and exact item, then asks for confirmation before using the visible controls.
3. Save the JSON receipt returned by the agent. In **Activity**, choose **Import skill receipt** while the approved task is still in the current session.
4. Check **Action results**. **Verified** means the agent reported specific screen evidence. **Unverified** means the outcome needs checking. **Skipped**, **Failed**, and **Stopped** include a reason when supplied. Use **Export receipt** to save a copy.

If an outcome is uncertain, open the original and check the exact item before deciding whether to retry. The app matches each receipt to the approved task and its item IDs.

![The demo results distinguish a verified comment deletion from an unverified unlike.](activity.png)

## Troubleshooting

| What you see | What to check |
| --- | --- |
| The agent sees a login screen or another account | Open the platform in the browser profile the agent controls, sign in, and switch to the exact account or channel in the task. |
| The app asks for a scan report | Run the task for that account and import the resulting JSON scan file. The **Build report** button combines files already imported. |
| The report returns zero rows for an account | Compare the file's account, selected content types and dates. See **Scan coverage** for unsupported formats, excluded records or incomplete history. |
| An action checkbox is unavailable | Review the item’s details. A cleanup task needs an exact source link or ID. An item with a recorded outcome is already in Activity. |
| The app rejects a receipt | Use the receipt generated for an outstanding approved task in the current session. Check that it belongs to the exact account and item IDs. |
| The browser workspace stops responding | Check that the launcher is still open. Open the session URL printed in its window, or restart the launcher to begin a fresh session. |

Reports, tasks and receipts can contain your activity. Save the files you want to keep before clearing the workspace or exiting.
