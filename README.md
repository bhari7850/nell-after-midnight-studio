# Nell After Midnight
An English 2D cartoon horror studio for private YouTube Shorts. Eight shots per episode, 20 fps, portrait H.264 with AAC. Original artwork is drawn on a 360 × 640 virtual camera and upscaled to 1080 × 1920. Start with the supplied pilot and model sheet.

## Browser-only setup
1. Create a new GitHub repository on your personal account, initialize it with a README and use the standard ubuntu runner. Public source is the free-compute option. Your scripts, motif bank and history will be readable. Public-repo runs omit episode artifacts. Keep the original Instagram clip and credentials out of the repo.
2. Extract the project ZIP with your operating system. In the new repo use Add file → Upload files and upload the project contents at the root. Use Add file → Create new file to create **.github/workflows/shorts.yml** at exactly that path if the upload dialog skipped the hidden directory. Copy the supplied workflow text from the ZIP. Include the history folder. Commit on the default branch.
3. Under Settings → Actions → General allow standard GitHub actions and give workflows read/write contents access. Branch rules must permit the bot's commits to history. In a private repo use a billing budget that blocks paid usage and monitor included minutes.
4. Select Actions → Nell After Midnight → Run workflow. Initially this only renders, decodes and logs the result. A private repo retains its preview artifact for one day. Public repo test runs discard the media when the runner exits. A successful rerun of the same run ID is a no-op. A new manual dispatch creates a new episode.
5. To enable YouTube, follow the next section. Dispatch once, then verify the padlock for the new Short in the correct channel's YouTube Studio. After checking it, create repository variable ENABLE_SCHEDULE with value yes. Schedule targets 07:47, 15:47 and 23:47 India time. GitHub may delay or miss scheduled runs. There is no backfill. Remove the variable or disable the workflow to pause.

## Authorize your channel once
In Google Cloud Console create or select a project, enable YouTube Data API v3 and configure Google Auth Platform Branding, Audience and Data Access. Add your personal channel account as a test user if using External/Testing. Create a **Web application** OAuth client with the exact authorized redirect URI https://developers.google.com/oauthplayground .
Open Google OAuth Playground. In the gear menu select Use your own OAuth credentials, supply that client ID and secret, choose offline access and request consent. Enter both scopes in the scope field, separated by a space:
```
https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly
```
Authorize with the account and channel that should receive the videos, exchange the code, and copy the refresh token. On GitHub go to Settings → Secrets and variables → Actions → Secrets. Add YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN and YT_CHANNEL_ID. The last is the channel ID beginning UC, available in YouTube advanced account settings. Keep tokens outside chat, files, issues and logs. The readonly scope verifies the selected channel; upload scope inserts the private video. External OAuth apps in Testing may issue short-lived refresh tokens (typically seven days); configure the appropriate production consent status for unattended operation and reauthorize as needed. OAuth app publishing status is separate from video privacy.
Under Actions → Variables set ENABLE_PRIVATE_UPLOAD to yes. The upload request hardcodes private, omits publishAt and disables subscriber notifications. There is no public mode. No paid cloud inference, hosting or external sound library is used.

## Voice and audio
The default Actions voice is Piper en_US-kristin-medium. The runner fetches the female English neural model and synthesizes speech locally. Its model card identifies LibriVox public-domain training recordings: https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/kristin/medium/MODEL_CARD . Model downloads require working internet. A Piper error fails the run before reservation. The verified pilot instead uses FFmpeg Flite voice slt, a lower-fidelity female voice. To reproduce it set Actions variable NARRATOR=flite. Optional NARRATOR=edge requests Aria via the unofficial edge-tts client; use only where the provider permits your intended use. An Edge failure rerenders all speech using Flite so the voice stays consistent. See storyboard.voice for the actual engine. Ambience, creaks, footsteps and notification tones are synthesized in produce.py. Narration timing follows measured speech duration; caption groups are estimated within each utterance.

## Production controls
- story.py combines original hook, premise, message, physical reveal and twist with one of eight clue pairs. There are 12 core plots, 96 combinations. Shared plots have recurring endings. The generator avoids recent motifs when possible and stops on exhaustion. Expand assets/motifs.json using prompts/episode.md. At three daily runs the initial bank lasts at most 32 days. No text-model account is required.
- art.py contains the shared character rig, room, camera, text animation and reveal props. The two PNGs in assets are visual references exported from the rig. The animation uses limited cutout motion. The reference's large eyes, dark rooms, cut-ins and compact captions informed the shot language. Nell, the dialogue and the sets are original. No Instagram pixels, interface elements or soundtrack are reused.
- produce.py writes the MP4, measured scene timing, storyboard, SEO metadata and PCM mix under out/. verify.py checks codecs, frame geometry, timing and full decode.
- publish.py checks the authorized channel before inserting. A serialized job pushes history/run-ID.json before submitting the video. A retry seeing any reservation skips. If a run stopped at reserved, search private Studio uploads for the episode key in its description before changing history. If found, mark uploaded_private. If definitely absent, delete only that reservation and rerun the original job. If uncertain, leave it reserved. A rendered record represents a render-only run; enabling uploads later affects new runs.
- No YouTube ID or watch URL is written to public history. GitHub repository admins can change code; restrict write access to trusted people.
- For a render problem read the first failing Actions step. For a 403 inspect API enablement, OAuth scopes and quota. For invalid_grant refresh the OAuth authorization. For failed git push check branch rules and workflow permissions. Do not remove a reservation to resolve a token error until reconciliation is complete.

## Reference documentation
https://docs.github.com/en/actions/concepts/billing-and-usage
https://developers.google.com/youtube/data/guides/uploading_a_video
https://developers.google.com/youtube/data/reference/rest/v3/videos/insert
https://developers.google.com/identity/protocols/oauth2#expiration
