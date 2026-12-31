(() => {
  const recorder = document.querySelector('recording-button');
  const audio = document.querySelector('audio');
  const link = document.querySelector('a[download]');
  const notice = document.querySelector('#notice');
  const fallback = document.querySelector('textarea');

  recorder.addEventListener('recordingstart', () => {
    recorder.removeAttribute('data-error');
    audio.pause();
  });
  recorder.addEventListener('recordingerror', () => recorder.setAttribute('data-error', ''));
  recorder.addEventListener('recordingcomplete', ({ detail: blob }) => {
    if (audio.src) URL.revokeObjectURL(audio.src);
    const extensions = { 'audio/mp4': 'm4a', 'audio/webm': 'webm', 'audio/ogg': 'ogg', 'audio/wav': 'wav' };
    link.download = 'earbud-' + Date.now() + '.' + (extensions[blob.type.split(';')[0]] || 'audio');
    link.href = audio.src = URL.createObjectURL(blob);
    document.querySelector('#result').hidden = false;
  });

  // Start loading on pointer-down or focus. Safari needs clipboard access during the click.
  for (const button of document.querySelectorAll('[data-file]')) {
    const file = button.dataset.file;
    const isPrompt = file === 'agent-prompt.txt';
    let pending;
    function prepare() {
      if (!pending) pending = fetch(file).then(async response => {
        if (!response.ok) return null;
        let value = await response.text();
        if (isPrompt && location.protocol === 'https:' && location.hostname.endsWith('.github.io')) {
          value += '\nEarbud source URL: ' + new URL('./recording-button.js', location.href).href;
          value += '\nExample: ' + new URL('./examples/with-playback.html', location.href).href;
        }
        return value;
      }).catch(() => null);
      return pending;
    }
    button.addEventListener('pointerdown', prepare);
    button.addEventListener('focus', prepare);
    button.addEventListener('click', async () => {
      fallback.hidden = true;
      const source = prepare();
      try {
        if (window.ClipboardItem && navigator.clipboard?.write) {
          const content = source.then(text => {
            if (!text) throw new Error('File unavailable');
            return new Blob([text], {type:'text/plain'});
          });
          await navigator.clipboard.write([new ClipboardItem({'text/plain':content})]);
        } else {
          const value = await source;
          if (!value) throw new Error('File unavailable');
          await navigator.clipboard.writeText(value);
        }
        notice.textContent = isPrompt ? 'Prompt copied. Share the Earbud project with your agent too.' :
          'HTML copied. Paste it into your page’s HTML source.';
      } catch {
        const value = await source;
        if (value) {
          fallback.value = value;
          fallback.hidden = false;
          fallback.focus();
          fallback.select();
          notice.textContent = 'Copy the selected text below.';
        } else {
          pending = null;
          const direct = document.createElement('a');
          direct.href = file;
          direct.textContent = file;
          notice.replaceChildren('Open this file and copy its contents: ',direct);
        }
      }
    });
  }
})();
