# Auto-post setup (one time, ~25 min)

Keys go ONLY in GitHub: repo -> Settings -> Secrets and variables -> Actions -> "New repository secret".
Never paste them in a chat or a file.

## 1. Instagram + Facebook (META_TOKEN, IG_USER_ID, FB_PAGE_ID)
1. Go to developers.facebook.com -> My Apps -> Create App -> "Other" -> "Business". Name it anything.
2. In the app, add the products "Instagram" (API setup with Facebook login) and "Facebook Login for Business".
3. Open Tools -> Graph API Explorer. Pick your app. Click "Get User Access Token" and tick:
   instagram_basic, instagram_content_publish, instagram_manage_comments, instagram_manage_insights,
   pages_show_list, pages_read_engagement, pages_manage_posts, business_management.
   Log in and choose the "Mohamed milion" Page and the @mohamedsmillion account.
4. In the Explorer, run:  me/accounts  -> copy the Page "id" (that's FB_PAGE_ID) and its "access_token".
5. Make that token permanent: open Tools -> Access Token Debugger, paste the token, click
   "Extend Access Token". Then run me/accounts again with the extended user token; the Page token
   it shows now never expires. Save it as META_TOKEN.
6. Run:  <FB_PAGE_ID>?fields=instagram_business_account  -> the id shown is IG_USER_ID.

## 2. YouTube (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN)
1. console.cloud.google.com -> new project -> APIs & Services -> Library -> enable "YouTube Data API v3".
2. OAuth consent screen -> External -> add yourself as a test user -> then click "Publish app"
   (otherwise the key expires after 7 days).
3. Credentials -> Create credentials -> OAuth client ID -> "Web application".
   Add redirect URI: https://developers.google.com/oauthplayground . Copy the ID and secret.
4. Open developers.google.com/oauthplayground -> gear icon -> "Use your own OAuth credentials" -> paste them.
   Scope: https://www.googleapis.com/auth/youtube.upload -> Authorize (pick the Mohamed channel)
   -> "Exchange authorization code for tokens" -> copy the refresh token.

## 3. Daily use
- Drop queue/2026-12-19.mp4 and queue/2026-12-19.json in the repo (Claude does this).
- At 6:15 PM Pacific it posts, then wipes the video from the repo and its history.
- 9 AM Pacific: stats + A/B votes appear under Actions -> daily-post -> latest run.
- To post right now: Actions -> daily-post -> "Run workflow".
- TikTok: upload yourself.
