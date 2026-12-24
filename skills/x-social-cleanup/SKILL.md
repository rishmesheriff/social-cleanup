---
name: x-social-cleanup
description: Review a signed-in X (Twitter) account's posts, replies or comments, reposts, media, and liked posts for potentially offensive or socially harmful content. Perform authorized authored-post deletions, unlikes, and repost removals. Use for X reputation cleanup, social media history review, or complete cleanup of selected content and interaction categories.
---

# X Social Cleanup

## Ask what to clean

At the beginning of every new cleanup, establish which parts of the user's X account they want scanned and how findings should be handled. Accept decisions the user has already stated and ask only for missing choices. Present any outstanding questions together, using a choice tool when available.

**Which X content should I clean up?**

- All posts (including quote posts)
- All replies / comments
- All reposts
- All media (photos, GIFs, videos, and livestreams in your posts or replies)
- All liked posts (including likes on replies and media)
- All of the above

Allow the user to specify multiple categories or a date range. All of the above includes liked posts. Explain that selecting Media can delete the entire post or reply containing the attachment. Undoing a repost removes the user's repost, and unliking a post removes the user's own Like interaction. The source creator's post remains available according to its own visibility and status. Private message shares and bookmarks are outside this workflow unless separately requested.

**How should I handle the content I find?**

- Scan only and show findings
- Find potentially offensive or socially harmful content and automatically remove clear matches
- Find potentially offensive or socially harmful content and show me the proposed deletions first
- Remove every item or interaction in the selected categories, including harmless items

The targeted cleanup is the default intent. Scan-only mode never makes changes. Explain that post and reply deletion is permanent, and that in automatic targeted mode uncertain cases will be kept for review. Selecting automatic removal or complete deletion explicitly authorizes those operations for the agreed scope. If the user's answer only selects a category, clarify the deletion mode before deleting. An audit-only or preview request authorizes scanning only. A resumed run uses the decisions already made for that run.

## Scan the account

Use the signed-in X session through a suitable connector if one exposes the required operations, or through the computer-use/browser tools. For browser work, follow the current browser tool documentation and select the existing X tab if available. Confirm that the profile belongs to the signed-in account using the account menu and the profile's Edit profile control. Do not assume a saved username or request credentials if a session is already signed in. If the session needs sign-in, follow the browser's authentication workflow.

Navigate through the selected profile or activity categories. X has separate Posts, Replies, Reposts, and Media tabs when available. Posts includes the user's original and quote posts. Replies is the user's responses to other posts or threads, and can show other people's parent posts as context. Reposts contains posts shared by the user, usually with a **You reposted** indicator. Media contains the user's posts or replies with photos, videos, or GIFs. Some versions expose All under the Posts tab and Photos, Videos, and Livestreams under the Media tab. Check the relevant filters when present, including all available media types when Media is selected. For Likes, use the account's private **History → Likes** view in the desktop interface, or the signed-in user's own profile Likes tab where available. Inspect the visible UI to verify the actual category, target status, and the signed-in user's authorship or interaction for every item.

- Scan the full history in each selected category, including older entries loaded by scrolling or pagination. Follow visible links to the post detail where needed for context. A partially loaded timeline, a temporarily blank list, or an off-screen item is not evidence that the history is exhausted.
- Track a unique entry using its visible status URL or stable identifier, original author, original post date, category or categories, and relevant text/media. Deduplicate overlapping tabs by status while preserving distinct authorized interactions (a like, a repost, and an authored post can refer to the same status). In particular, a reply with an attachment may also appear under Media. Treat a quote post as the user's post, with the quoted material as context. Under Media alone, target the user's own media-containing posts and replies. Handle likes and reposts only when their respective categories are selected. When a user-authored post is also liked by the user, verify the requested interaction or deletion appropriately and avoid redundant actions on an already-unavailable status.
- For replies, inspect the user's actual response and, as needed, the parent or thread to establish meaning. Never confuse the parent author's post with the user's reply. For likes and reposts, assess the original post in context, including quotes and embedded media, then remove only the user's authorized interaction. For media, inspect visible images, captions, the video content or available transcript, and accompanying text when needed. Do not guess what an inaccessible image or video depicts. Report which text, complete media, previews, and unavailable portions were actually reviewed.
- For a long history, use batches and retain an in-session record of scanned IDs, category, classification, rationale, and completed operations. Keep the browser interaction grounded in current rendered UI. Do not use extracted account cookies, private endpoints, unsupported automation, or random third-party deletion services.

### Liked posts

In the current desktop X interface, select **History** in the primary navigation, then choose **Likes** (the signed-in account's private liked-post history, distinct from Bookmarks). Other X layouts may expose Likes directly under the account's own profile. Verify the selected Likes tab and signed-in profile before reviewing. Follow scrolling/pagination until an authoritative end or access limitation is evident, collecting distinct top-level status links as older cards load and virtualized cards disappear. Use the original post's displayed date, and label it as such when the actual like date is unavailable. Do not assume that the privacy of likes means their contents cannot be reviewed by the account owner.

The current X interface displays the activated like as a heart button with an accessible label such as **8254 Likes. Liked**, a pressed state, and an **Unlike** tooltip when hovered. Its inactive counterpart is labeled **Like**. Counts vary and are not identifiers. Other layouts may use a checked/unchecked heart or an explicit Unlike button. Record the originating status and confirm the active like belongs to the selected account before any action. On the detail page, distinguish the original card's heart from hearts on quoted posts and replies. Retweet, bookmark, and share controls are separate interactions.

If the Likes history is unavailable or incomplete, report the limits. A missing Likes tab in one profile layout is not an empty liked-post history. Scan-only runs and review-first scans awaiting approval must never toggle the heart. In targeted modes, assess the actual content of each liked post, including whether language is quoted critically or used to harm. A like by itself is insufficient evidence of the user's intent or beliefs. Preserve ambiguous cases until authorized.

X can reposition cards as reply threads, images, and older timeline items load. Before an authorized unlike, allow the target and its surrounding content to finish loading, then identify the exact status and its active heart from the current interface. If a click opens a media viewer or another post, return to the original status and inspect the current heart state before retrying. If a timeline card is unstable, use its previously recorded permalink and scope the action to the original post's own heart.

## Evaluate potentially offensive content

Use the LLM's contextual judgment independently on each item in targeted mode. Consider what a reasonable audience or the person targeted might find abusive, humiliating, discriminatory, threatening, or socially damaging. Consider the user's own words or conduct, the content they chose to like or repost, and relevant image or video content. Account for sarcasm, quotation, humor, criticism, discussion of sensitive topics, and the surrounding conversation. Assess the original content without treating a like alone as proof of endorsement.

Classify entries as follows:

- **Clear match — remove in automatic mode:** targeted personal insults or degrading name-calling, hostile harassment/bullying, slurs and identity-based prejudice, hateful stereotypes, dehumanizing remarks, threats or encouragement of violence, sexually degrading or harassing comments, mocking victims or tragedies, humiliating disclosures or cruel jokes directed at others, and similarly clear offensive or harmful content. A public figure can also be the target of personal abuse. A liked or reposted item may merit removal of the user's interaction when the actual content meets these criteria. Use the actual content and context to support the judgment.
- **Needs review — preserve pending a decision:** ambiguous sarcasm or irony, context-dependent humor, unclear quotations, provocative but potentially substantive criticism, contentious allegations, unfamiliar language or cultural references, inaccessible media, or anything where the intended meaning or harm cannot be confidently determined. Explain the concern briefly and ask before removing it if the user chooses to review.
- **Keep:** neutral or constructive conversation, respectful disagreement, ordinary political or religious opinions, legitimate criticism of conduct or policy, benign media, expressions of support, or other material without a meaningful offensive or harmful aspect. A sensitive topic, isolated profanity, political affiliation, protected identity, or disagreement with the LLM is insufficient by itself. Distinguish quoting or criticizing offensive language from endorsing it.

Do not equate potentially offensive with illegal or claim to know how every audience will react. Use concrete reasons grounded in the content. In complete-deletion mode, apply the selected scope to every item irrespective of its classification.

## Authorize and remove

In scan-only mode, report the findings with category, date, short relevant excerpt or description, reason, and status link when available, then finish without requesting or making deletions. Before changing anything in another mode, provide the user a concise account of the identified candidates and the intended action. In the review-first mode, show the proposed matches with date, category, a short relevant excerpt or description, reason, and status link when available. Let the user approve all, select a subset, or cancel. Obtain a decision for borderline cases before removing them. In the automatically authorized modes, summarize counts and scope before starting, do not ask for repeated per-item approvals, and proceed with the authorized targets. If deletion has not been authorized, keep the scan read-only and ask for authorization immediately before the batch. Never treat a request to inspect or classify content as permission to delete it.

Use the visible X controls for each approved target, checking the category, status ID, and account before the operation.

- **Original/quote post or reply:** open the target's own More menu, choose **Delete**, inspect the **Delete post?** confirmation, and select **Delete**. Check that X reports successful deletion or the target is removed. If media was the reason for removal, delete its enclosing authored post or reply only once.
- **Repost:** locate the particular entry marked **You reposted** and its currently activated **Reposted** control. Open the control and choose **Undo repost**. Verify the repost is removed or its active state is cleared. Do not delete the source author's post, change a like outside the separately authorized Likes scope, or accidentally repost it again.
- **Like:** locate the exact status in **History → Likes** or the original post's detail view. Verify the heart is currently active (Liked/Unlike, pressed or checked). Select the active heart once to unlike it. Confirm the precise status now has an inactive **Like** control, or is absent from the refreshed authoritative Likes history following the verified action. If it was already inactive, record that status without clicking it. If the status disappears after removal, use the previously recorded post permalink for direct verification when accessible. Do not change the author's post, repost, bookmark, or other interactions unless separately authorized. Use only verified controls and approved targets.

For repetitive work, batch only validated operations using the documented browser or connector interface. Re-identify each target from the current page state because X re-renders and shifts timelines. If the relevant action is missing, the status changes unexpectedly, an account or category changes, a rate limit appears, or the service reports a failure, inspect and resolve the issue before continuing. Avoid indefinite retries or duplicate mutations. A deleted or undone status can be marked complete only when the service or refreshed UI confirms it. Stop when every authorized target has been processed or a concrete access, platform, or permission blocker prevents progress.

## Verify completion

Refresh the selected category timelines after the cleanup, including the private Likes history if selected. Scan any remaining entries and newly loaded older pages. In targeted mode, remaining neutral items and unapproved borderline cases are expected. Confirm all identified, authorized matches are absent, no longer liked, or no longer reposted as appropriate. In full cleanup mode, verify each selected category shows an authoritative empty state or no remaining items after loading finishes. Repeated loads may reveal older entries after the apparent end of a timeline, so rescan and handle newly discovered in-scope items according to the existing authorization and review mode. A profile's combined post count does not establish that a category or private interaction history is empty. Avoid treating a filtered, unloaded, or temporarily inaccessible view as evidence of removal.

For selective Likes cleanup, compare the approved status IDs and the retained active Likes from the initial scan against the fully loaded refreshed history. Report confirmed target removals, remaining active likes, and any unexpected differences. If the timeline is incomplete, distinguish directly verified inactive hearts from items whose absence from the history could not be established.

Report the account handle, the number of unique statuses and interactions scanned, the number of authored posts/replies deleted, likes removed and reposts undone, any media matches included in those counts, the remaining borderline/unverifiable items, and any failures or coverage limits. State when the selected categories were verified empty, or when all authorized matches were removed. Do not count already-inactive interactions, newly inaccessible entries, or failed actions as successful new removals. Do not claim to have erased screenshots, third-party copies, or unavailable history.

