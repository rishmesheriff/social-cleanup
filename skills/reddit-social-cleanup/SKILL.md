---
name: reddit-social-cleanup
description: Review the signed-in Reddit account's own posts and comments and use the website's controls for individually approved deletions.
license: MIT
---

# Reddit Social Cleanup

## Confirm the account

Open Reddit in the browser the user signed into. Open the account menu to verify its username, then choose **Profile**. Compare the active username with the requested username. Reddit may display it with a u/ prefix. If there is a mismatch or sign-in is required, pause so the user can switch accounts or sign in.

## Scan own posts and comments

1. Open the profile's **Posts** or **Comments** tab for the requested category. Scan the date range and categories supplied by Social Cleanup. Follow visible scrolling or page controls and deduplicate entries. Record any gaps, including unavailable threads and the last portion you could cover.
2. For a post, record the title, visible body, subreddit, date and original permalink. For a comment, record the user's own text, date and direct comment permalink, plus enough parent-thread context to explain the finding. Keep the parent post or another person's comment separate from the user's comment. Preserve distinctions between quoted text and the author's own words.
3. Copy a stable ID from the original visible link only when you can identify the exact post or comment. Prefer the full permalink over a parent thread or generic share link. Leave uncertain identity or inaccessible text for context review and make no changes during a scan.
4. Apply the selected review reasons to each entry. Flag specific evidence of a match. Treat missing context and ambiguous quotation or sarcasm separately. Keep ordinary disagreement and criticism in the no-match group where appropriate.

## Apply approved actions and verify

- Review each selected entry with the user before acting. Open the exact original post or comment and compare the current account, author, permalink and visible text against the approved record. If an entry changed or you cannot identify it, skip it and state why.
- For a verified own post, open its overflow menu, choose **Delete** and follow the confirmation. For a verified own comment, use that comment's overflow menu and choose **Delete**. Keep each action attached to its individual item, especially in nested threads.
- Reopen the direct link or refresh the relevant view and verify the exact item. A clearly marked deletion of the selected item or an item-specific success confirmation is useful evidence. A missing profile row, a generic access error or an unavailable thread alone is inconclusive.
- Record confirmed, unverified, skipped, failed or stopped outcomes for the selected IDs. If Reddit rate-limits the session or blocks access, stop the affected work and report the blocker. Leave account deletion, votes, saved items, messages and moderation outside this release.

Official guides for [deleting a post](https://support.reddithelp.com/hc/en-us/articles/360043483071-How-do-I-delete-a-post) and [deleting a comment](https://support.reddithelp.com/hc/en-us/articles/360043483231-How-do-I-delete-a-comment).
