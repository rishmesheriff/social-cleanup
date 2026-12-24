---
name: social-cleanup
description: Open the Social Cleanup desktop app when the user says to use, run, or execute Social Cleanup. Let the user select platforms and activity types in the app, then run the selected read-only scans and show the combined report. Use the approval screen for any later item-by-item cleanup.
---

# Social Cleanup

## Open the workspace first

Treat an initial request such as “use Social Cleanup,” “run the Social Cleanup skill,” or “execute Social Cleanup” as a request to open the app. Keep the user's choices in the app. Wait until the user says **Start scan** after choosing their accounts and criteria. Opening the app, changing choices or preparing a task does not authorize a scan.

1. Reuse an open Social Cleanup tab when possible. Keep its current selection and report intact. Show **New scan** when the user is starting a new scan.
2. If the app is closed, launch the user's existing Windows executable or the local source project's app.py. The launcher prints the local session URL, which can also be opened with browser tools. Keep that session running while the user works. The canonical download is the [latest GitHub release](https://github.com/rishmesheriff/social-cleanup/releases/latest). If the app is unavailable, explain how to get it and continue when it can be opened.
3. Show the actual app setup screen and let the user choose the platforms, account handles or channels, activity types, dates and review reasons. Keep the same browser tab available. If the user asked to make their choices on screen, wait for them there rather than replacing the setup with questions in chat.

## Run and show the report

1. When the user says **Start scan** after choosing their scope, read the visible selections in the same tab. Use **Prepare scan task** to open the combined task. Read the task from the visible dialog. If the dialog is already open, use the instructions it displays. The list in the dialog identifies the exact account and scope for each platform.
2. Verify every selected account is signed in to the browser or device you can control and that the active identity matches. If one is missing or mismatched, pause for the user to sign in, switch accounts, or change their selection. Never request a password, authentication code, cookie or social API credential. Use only visible browser or computer controls for social platforms.
3. Follow the platform instructions in the app-generated task. Scan only the selected activity. Record any gaps in the JSON scan file for each account, including unavailable history and missing media. A scan makes zero social account changes.
4. Close the task dialog with **Done**. Import each matching JSON file through the visible file chooser on its account card and select **Build report**. Show the live report, summarize the counts and gaps, and save or link a report when useful. Stop at the report so the user can pick items themselves.

## Apply only the selected actions

If the user wants to clean up after reading the report, let them check individual items and review the exact accounts, items and actions in **Review actions**. Use **Prepare approved tasks** to obtain the matching tasks in **Activity**. Present the exact proposed changes and obtain confirmation for those items before the first account change. Preparing a task, opening the app or asking for a scan does not authorize deletion.

For approved changes, follow the generated platform instructions, use visible controls only and confirm the author or active interaction on each exact item. Skip changed or ambiguous targets, and keep unresolved outcomes unverified. Import the generated JSON receipts through **Activity**, then show the outcomes to the user.
