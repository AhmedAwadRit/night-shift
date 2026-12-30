import '@fontsource/jersey-10/latin-400.css';
import '@fontsource/jersey-20/latin-400.css';
import '@fontsource/departure-mono/latin-400.css';
import './ui/ui.css';

const wait = document.getElementById('wait');

/** Why there is nothing on the screen, in words somebody can act on. */
function sorry(e: unknown): void {
  console.error(e);
  if (!wait) return;
  document.body.append(wait);
  wait.textContent = document.createElement('canvas').getContext('webgl2')
    ? 'Something went wrong while opening up. Your save is safe. Reloading the page usually fixes it.'
    : 'Night Shift draws in 3D with WebGL 2, and this browser has that switched off or does not have it. A current Chrome, Edge, Firefox or Safari will do.';
}

if (import.meta.env.DEV && new URLSearchParams(location.search).has('look')) {
  void import('./dev/lookdev').then((m) => m.runLookdev());
} else {
  // The lettering first, so nothing is measured or shown in the wrong face. Not for ever, though.
  const faces = Promise.all(['10px "Jersey 10"', '20px "Jersey 20"', '11px "Departure Mono"'].map((f) => document.fonts.load(f))).catch(() => {});
  const enough = new Promise((r) => setTimeout(r, 3000));
  Promise.all([import('./game'), Promise.race([faces, enough])]).then(([{ Game }]) => {
    const g = new Game();
    if (import.meta.env.DEV) Object.assign(window, { game: g });
    g.begin();
    wait?.remove();
  }).catch(sorry);
}
