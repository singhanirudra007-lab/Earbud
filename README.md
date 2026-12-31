# Earbud

A voice recording button for the web, designed by **Anirudra Singh**.

Tap **Start recording** and an ear pops up inside the button. The sound waves react to your voice while the timer runs. Tap **Stop** to see a checkmark and the length of your recording. Your site gets the audio as a browser `Blob`.

![Earbud recording a six-second clip, with waves traveling into the animated ear and a checkmark appearing on stop](docs/preview.gif)

Earbud runs in the browser. The button, styles and ear artwork ship in [one JavaScript file](recording-button.js). There is no npm install, service account, API key or recording server. The [code is MIT-licensed](LICENSE). The [original ear artwork](ARTWORK.md) may be used unmodified inside Earbud.

## Choose how to add it

| I want to… | Use |
| --- | --- |
| Paste one block into my site and get playback and downloads | [Copy the complete HTML](#paste-the-complete-html) |
| Ask an AI agent to integrate the button | [Copy the prompt](#give-this-prompt-to-a-coding-agent) |
| Connect just the button to my app | [Use the Web Component](#use-the-web-component) |
| Try it before installing | [Run the demo](#run-the-demo) |

**Microphone access requires HTTPS or localhost and the visitor’s permission.** GitHub's file viewer displays source. Run the demo locally or publish it with GitHub Pages to record.

## Paste the complete HTML

1. Open [embed.txt](embed.txt) on GitHub. Use **Copy raw file**, or open **Raw** and copy the entire file. The running demo also has a **Copy HTML** button.
2. Paste the block into the HTML source inside your page’s `<body>`, wherever the recorder belongs. The block includes inline JavaScript, so use an editor that allows scripts.
3. Open the published HTTPS page. Press **Start recording**, allow microphone access, speak, then press **Stop**. A player and **Download recording** link appear below the button.

That one block contains the artwork, code and license notices. A second successful take replaces the previous playback link. Download a take before replacing it or leaving the page if you want to keep it. For multiple buttons, a strict Content Security Policy or site builders with character limits, use the separate JavaScript file below.

## Give this prompt to a coding agent

Attach the Earbud ZIP, give the agent the repository URL or open the project in the agent’s workspace. Tell it where the button belongs, for example “below the message composer.” Copy the prompt below or use [agent-prompt.txt](agent-prompt.txt). A prompt gives instructions to an agent. To install directly in HTML, copy [embed.txt](embed.txt).

<!-- PROMPT -->
```text
Add Earbud, the voice recording Web Component, to my site using the Earbud project I supplied. Use the attached files, the repository link I provided or the source URL below. If none is available, ask me for the project. If the insertion point is unclear, ask where the button should go.

1. Inspect the app. Copy recording-button.js to a public static folder, keep the embedded artwork and notices intact, and load the script once from the correct site-relative path. In a server-rendered app load it in the browser. No npm package is required.
2. Place <recording-button></recording-button> where requested. Use a real closing tag. Keep the black capsule, red controls, animated ear, timer, checkmark and saved duration. Preserve keyboard support and reduced motion.
3. Use the component's native microphone flow. Request permission only after a user action. On recordingcomplete, event.detail is an audio Blob. Use the site's existing audio handler if present. Otherwise add local playback and a Download recording link after the first take, following examples/with-playback.html. Use the Blob MIME type for the extension, pause playback before recording and release old object URLs and event listeners when appropriate.
4. Keep audio local. Do not add a server, tracking, automatic uploads or fake success states. Surface the component's microphone errors. Follow LICENSE for the code and ARTWORK.md for the bundled ear, which may only be used unmodified inside Earbud.
5. Test on localhost or HTTPS. Verify start, stop, playable audio, a second take, denied permission and microphone release. Report the changed files, test results and any browser checks you could not perform.
```
<!-- /PROMPT -->

## Use the Web Component

Copy [recording-button.js](recording-button.js) beside your HTML file. Load it once per page and put the element wherever you want the button to appear.

```html
<script src="./recording-button.js" defer></script>
<recording-button></recording-button>
```

This renders only the button. Use [examples/minimal.html](examples/minimal.html) for a complete page. If you serve the script from a different directory, change the `src` path. The defined tag is `recording-button`, including the hyphen. Use the closing tag in HTML.

### Receive the audio

Here is a minimal player. For a download link that picks a filename based on the browser’s audio format, see [examples/with-playback.html](examples/with-playback.html).

```html
<script src="./recording-button.js" defer></script>
<recording-button id="voice"></recording-button>
<audio controls hidden id="preview" aria-label="Latest recording"></audio>

<script>
  const recorder = document.querySelector('#voice');
  const player = document.querySelector('#preview');

  recorder.addEventListener('recordingstart', () => player.pause());
  recorder.addEventListener('recordingcomplete', event => {
    const blob = event.detail;
    if (player.src) URL.revokeObjectURL(player.src);
    player.src = URL.createObjectURL(blob);
    player.hidden = false;
  });
</script>
```

When unmounting a player in a single-page app, pause it and revoke its current object URL. Remove listeners you installed on persistent objects. Multiple instances have separate recording sessions and `lastRecording` values.

### API

| Member | Behavior |
| --- | --- |
| `start()` | Requests the microphone and starts capture after permission is granted. Call it from a user action. Repeated starts during a session are ignored. |
| `stop()` | Ends capture or cancels a pending request. Wait for `recordingcomplete` to get the finished audio. |
| `lastRecording` | Latest successful audio `Blob`, initially `null`. Set it to `null` to release the component’s reference. |
| `recordingstart` | Bubbling event fired when capture begins. |
| `recordingcomplete` | Bubbling custom event. `event.detail` is the audio `Blob`. |
| `recordingerror` | Bubbling custom event. `event.detail` is the error. The button also shows a message. |

**Saved** means capture finished in memory. Earbud does not upload audio, write to a database or automatically download it. The examples keep only the latest take for playback. The browser chooses the recording format, which can include WebM, Ogg or MP4. Inspect `blob.type` before choosing a file extension. Changing an extension does not transcode audio.

### Sizing and accessibility

The default width is 252 px. The layout scales with the host and fits its parent. Add this to your stylesheet to make the button larger or change the error message color on a dark surface.

```css
recording-button {
  width: min(320px, 100%);
  --recording-error: #fafafa;
}
```

The component uses Shadow DOM, a native button, keyboard activation with Enter or Space, visible focus, live status announcements and reduced-motion support. Allow space below for permission messages and around the button for the shadow. The demo grid and copy controls belong to the example page.

### React, Next.js and other frameworks

Serve the file from your public assets folder, for example `public/recording-button.js`. Load it once in your app’s HTML shell, or with a browser-side script loader. Render `<recording-button></recording-button>` in a client view. For React, subscribe with a ref and clean up the listener when the component unmounts.

```jsx
'use client';

import { useEffect, useRef } from 'react';

// Load /recording-button.js once in your layout or HTML shell.
export default function VoiceButton({ onRecording }) {
  const ref = useRef(null);
  useEffect(() => {
    const el = ref.current;
    const receive = event => onRecording(event.detail);
    el.addEventListener('recordingcomplete', receive);
    return () => el.removeEventListener('recordingcomplete', receive);
  }, [onRecording]);
  return <recording-button ref={ref}></recording-button>;
}
```

Adjust the asset path if the app is mounted under a subdirectory. If a framework has a custom-element allowlist or TypeScript JSX declarations, register the `recording-button` tag there. Keep microphone calls in the browser.

## Run the demo

From the project directory, run this with Python 3.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Visit [http://localhost:8000](http://localhost:8000). Try the recorder or copy the embed and prompt. Use **Ctrl+C** to stop the server. Python serves static files only. It does not receive recordings.

### Publish on GitHub Pages

1. Extract the ZIP. Upload its contents to the root of your repository. Check that `index.html`, `README.md`, `recording-button.js` and the `docs` folder are at the top level.
2. In **Settings → Pages**, choose **Deploy from a branch**, select your branch and **/ (root)**, then save.
3. Open the HTTPS URL shown by GitHub once deployment completes. Try recording there. On a standard `github.io` deployment, **Copy AI prompt** includes the published script and example URLs.

## Microphone troubleshooting

| Symptom | What to check |
| --- | --- |
| Button does not appear | Verify the script URL returns JavaScript and the site allows scripts. A text or Markdown editor may strip the script. |
| No permission prompt | Serve via HTTPS or localhost. Allow microphone access in the site's browser settings and the operating system, then reload. |
| Microphone blocked inside a preview | Open the page directly. For an iframe, the parent must allow microphone access and the frame needs `allow="microphone"`. Check the parent’s Permissions Policy. |
| No microphone or capture failed | Check the input device, close other apps using the microphone and try a current browser with `getUserMedia` and `MediaRecorder`. |
| Ear missing | Check that the embedded WebP is intact. A strict CSP must allow the embedded `data:` image and the component’s shadow styles. Use a reviewed policy appropriate for your site. |
| Playback blocked | Allow `blob:` media under your media policy. Press Play after finishing a recording. |

Capture stays local to the tab. The component releases microphone tracks on stop, on page exit and when removed from the document. If someone cancels a pending prompt and permission arrives later, the stream is immediately released. Wait for `recordingcomplete` before removing the component if you need the take. Long recordings use more memory. Consider a duration limit in your app.

## Developing and testing

Edit `recording-button.js` for the component, `examples/with-playback.html` for the pasteable player and `agent-prompt.txt` for the AI instructions. The demo uses `index.html`, `docs/demo.css` and `docs/demo.js`. Run `python3 tools/build.py` to regenerate `embed.txt` and the prompt section in this README.

The optional smoke test uses Chromium with a simulated microphone. It checks keyboard recording, animation, playback, download, repeat takes, copy actions, the self-contained embed, blocked permission, cancellation and microphone cleanup. These are development dependencies only.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/smoke.py
```

Set `CHROMIUM` to an existing Chromium executable to choose a local browser. Before shipping, confirm permissions and play a short recording on the actual devices and browsers you support.

## License

**Code** · [MIT](LICENSE) © 2026 Anirudra Singh. Retain the copyright and license notice.

**Original ear and cuff** · [Separate artwork terms](ARTWORK.md). You may use and ship the unmodified artwork inside Earbud, including on your site. Editing the artwork or reusing it separately requires permission.
