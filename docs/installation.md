# Install Social Cleanup

[Overview](../README.md) · [User guide](user-guide.md) · [Latest release](https://github.com/rishmesheriff/social-cleanup/releases/latest) · [MIT license](../LICENSE)

The app runs in a local browser tab. **Try demo** and file imports work without an agent. For a guided scan, use the app with the launcher skill in a Codex session that can control your browser.

## Windows

Download the files you need from the [latest release](https://github.com/rishmesheriff/social-cleanup/releases/latest). Keep both components on the same version.

| File | Purpose |
| --- | --- |
| [SocialCleanup-Windows.exe](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SocialCleanup-Windows.exe) | Opens the workspace and includes the Python runtime and all eight platform skills. |
| [SocialCleanup-Skill.zip](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SocialCleanup-Skill.zip) | Teaches Codex to open the workspace, wait for your choices and return the report automatically. |
| [SHA256SUMS.txt](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SHA256SUMS.txt) | Lists the SHA-256 hashes of the executable and skill ZIP. |

### Verify the downloads

The Windows executable is unsigned. If Windows displays an unknown publisher, check the release source and compare the files against the published hashes before opening them.

Open PowerShell in the folder with all three downloads. This checks each file against the matching entry from the same release.

```powershell
foreach ($file in 'SocialCleanup-Windows.exe', 'SocialCleanup-Skill.zip') {
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash
    if ((Get-Content -LiteralPath .\SHA256SUMS.txt) -notcontains "$hash  $file") {
        throw "Checksum mismatch for $file. Download it again from the release page."
    }
    Write-Output "Verified $file"
}
```

### Open the app

1. Double-click **SocialCleanup-Windows.exe**. Keep the launcher window open during your session.
2. Look for **Choose what to scan** in your default browser. If the tab doesn't open, copy the complete session link from the launcher into the browser you want to use. Keep that link private.
3. Select **Try demo** to explore the report and simulate an approval with fictional accounts. Return to **New scan** when you're ready.

![The opening screen includes Try demo, a sign-in reminder and eight available accounts.](setup.png)

## Use the launcher skill in Codex

1. Extract [SocialCleanup-Skill.zip](https://github.com/rishmesheriff/social-cleanup/releases/latest/download/SocialCleanup-Skill.zip). Copy the entire **social-cleanup** folder into your [Codex skills directory](https://developers.openai.com/codex/skills/). Create the directory if needed.
2. Check the final path. On Windows, paste `%USERPROFILE%\.agents\skills` into File Explorer. On macOS or Linux, use `$HOME/.agents/skills`. Inside that directory you should see `social-cleanup/SKILL.md`.
3. Open a fresh Codex chat with browser or computer control. Keep the Windows executable in Downloads or launch the app yourself first. Say **Use Social Cleanup**. The **New scan** screen should open and wait for you.

If the launcher already appears in your skill list, update that copy in place. A second copy can make it hard to tell which version Codex loaded.

<details>
<summary>Install the skill from PowerShell on Windows</summary>

In the folder containing the verified ZIP, run the following for a first install. If you have a customized launcher, save a copy before upgrading.

```powershell
$skills = Join-Path $HOME '.agents\skills'
New-Item -ItemType Directory -Force -Path $skills | Out-Null
Expand-Archive -LiteralPath .\SocialCleanup-Skill.zip -DestinationPath $skills
Test-Path -LiteralPath (Join-Path $skills 'social-cleanup\SKILL.md')
```

The last command should print `True`.

</details>

## Before a live scan

**Sign in to every selected platform in the browser profile your agent controls.** Check the exact username, personal profile or YouTube channel. Complete passwords and verification prompts directly on each site. If you use several profiles, make sure the agent sees the same tabs you do.

Say **Use Social Cleanup** to open the workspace. Choose your accounts, activity and criteria on screen. Then say **Start scan** in the same Codex chat. The agent checks your signed-in accounts, reads the selected activity and returns results to the workspace. It stops at the report.

The app can run offline for demos and supported imports. Live scans require internet access and a screen-capable agent. Your agent provider sets its own pricing and data controls.

[Walk through a first scan](user-guide.md#1-choose-the-accounts-and-scope) · [Fix a login or browser issue](user-guide.md#troubleshooting)

## Run from source

You can run the local workspace on Windows, macOS or Linux with Python 3.10 or newer and a browser. The app uses the Python standard library.

1. Download **Source code (zip)** from the [release page](https://github.com/rishmesheriff/social-cleanup/releases/latest) and extract the folder.
2. In the folder containing `app.py`, run the command for your system.

   | System | Command |
   | --- | --- |
   | Windows | `py -3 app.py` or double-click **Run Social Cleanup.cmd** |
   | macOS or Linux | `python3 app.py` |

3. Keep the terminal open. For guided scans, install the [launcher skill](#use-the-launcher-skill-in-codex) and open the workspace in the browser your agent controls.

[Developer setup and tests](development.md)

## Exit and update

Use **Save report**, **Save JSON** or **Export receipt** before closing. **Settings → Exit application** clears the session from memory. Saved files remain wherever you exported them.

To upgrade, close the running copy, download the new app and skill together, verify the files and replace the old launcher skill. Open a fresh Codex chat and check the version at the bottom of the sidebar.
