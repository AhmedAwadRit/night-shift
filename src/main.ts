import '@fontsource/jersey-10/latin-400.css';
import '@fontsource/jersey-20/latin-400.css';
import '@fontsource/departure-mono/latin-400.css';
import './ui/ui.css';

if (import.meta.env.DEV && new URLSearchParams(location.search).has('look')) {
  void import('./dev/lookdev').then((m) => m.runLookdev());
} else {
  void import('./game').then(({ Game }) => {
    const g = new Game();
    g.startNight();
    g.run();
    if (import.meta.env.DEV) Object.assign(window, { game: g });
  });
}
