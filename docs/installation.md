# Install Social Cleanup

[Project overview](../README.md) · [Illustrated user guide](user-guide.md)

## Windows

1. [Download SocialCleanup-Windows.exe](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SocialCleanup-Windows.exe).
2. Double-click the downloaded file. The launcher opens Social Cleanup in your default browser. Keep the launcher window open while you work.
3. Select **Try demo** to use fictional data. The Windows executable includes its runtime, and the demo works offline.

The executable is unsigned, so Windows may show an unknown publisher. The [release page](https://github.com/rishmesheriff/social-cleanup/releases/latest) lists the exact version and its SHA-256 checksum.

### Verify the download

Download the executable and SHA256SUMS.txt from the **same** release. Open PowerShell in the folder containing both files and run these commands.

    Get-FileHash -Algorithm SHA256 -LiteralPath .\SocialCleanup-Windows.exe
    Get-Content -LiteralPath .\SHA256SUMS.txt

Compare the hash printed by PowerShell with the value in SHA256SUMS.txt. They should match regardless of letter case. Keep using the download from the official release page.

## Run from source

Use Python 3.10 or newer and a browser on Windows, macOS, or Linux. The app uses Python’s standard library.

1. Download the **Source code (zip)** asset from the [release page](https://github.com/rishmesheriff/social-cleanup/releases/latest) and unzip it.
2. Open a terminal in the extracted folder and launch the app.

       python app.py

   Use python3 on systems where that is the Python 3 command. On Windows you can also open **Run Social Cleanup.cmd** from the extracted folder.
3. Keep the terminal open while you use the app. It displays a session URL you can open if your default browser fails to start.

## Before a live scan

Use a separate browser-capable agent that can control your browser. Sign into each selected platform directly in the browser profile the agent controls and verify the active username or channel. If you have multiple accounts, switch to the one you want to review before saying **Start scan**. Follow the site’s own sign-in or verification screen for any expired sessions.

The desktop app builds the report and prepares approval tasks. The agent uses the platform's visible controls to perform live work. A separate agent may have its own pricing and data settings.

## Use the launcher skill in Codex

Download the [launcher skill ZIP](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SocialCleanup-Skill.zip). Extract its social-cleanup folder into your Codex skills directory. The installed file should be .codex/skills/social-cleanup/SKILL.md. Replace the previous launcher when upgrading and start a fresh Codex chat. Keep the executable in Downloads or open it before using the skill. Install both v0.6 components for the guided flow.

In Codex, say **Use Social Cleanup** or invoke the social-cleanup skill by name. Codex opens the app so you can choose the accounts and activity on screen. Say **Start scan** after you finish selecting. Codex waits for that instruction, checks the signed-in accounts, runs the read-only tasks through the browser and shows the combined report. Use the approval screen to choose any later changes.

## Exit and update

Save any reports or receipts you want to keep. Choose **Settings → Exit application** to close the local workspace. Closing the launcher also ends the session.

To update, close the running copy and open the executable from the [latest release](https://github.com/rishmesheriff/social-cleanup/releases/latest). Existing exported files stay in their saved locations.
