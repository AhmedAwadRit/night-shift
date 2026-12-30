// The browser version, served to be looked at while the native one is made:
//   npx vite --config tools/native/reference.vite.config.mjs
// It watches no files. Watching this folder while ten people write into it cost
// 3,500 file requests a second and slowed everybody down.
import { mergeConfig } from 'vite';
import base from '../../vite.config.ts';

export default mergeConfig(base, { server: { watch: null, hmr: false, strictPort: true } });
