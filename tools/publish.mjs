// Puts the page on the gh-pages branch, which is the one GitHub Pages serves.
// Run it as `npm run deploy`.
//
//   /           what is in site/: the page the Windows game is downloaded from
//   /browser/   the first version of the game, which ran in the browser. It is finished,
//               so it is carried over from the last time exactly as it was
//
// The branch is written through a throwaway index, so the files you are working on, and
// whatever you have staged, are never touched.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const BRANCH = 'gh-pages';
/** The last time the browser version was the page itself. */
const BROWSER = '88e8b6b';
const dry = process.argv.includes('--dry');
const box = mkdtempSync(join(tmpdir(), 'night-shift-'));
const run = (env, a) => execFileSync('git', a, { encoding: 'utf8', env: { ...process.env, ...env }, stdio: ['ignore', 'pipe', 'pipe'] }).trim();
const git = (...a) => run({}, a);
/** The same, but adding to the throwaway index. */
const aside = (...a) => run({ GIT_INDEX_FILE: join(box, 'index') }, a);
const maybe = (...a) => {
  try {
    return git(...a);
  } catch {
    return '';
  }
};

try {
  if (!existsSync('site/index.html')) throw new Error('There is no site/index.html. Run this from the top of the repository.');
  if (git('status', '--porcelain', '--', 'site')) throw new Error('Commit what you changed in site/ first, so what is online can be traced back to a commit.');
  const from = git('rev-parse', '--short', 'HEAD');
  const said = git('log', '-1', '--format=%s');

  if (maybe('remote', 'get-url', 'origin')) maybe('fetch', 'origin', `${BRANCH}:refs/remotes/origin/${BRANCH}`);
  const parent = maybe('rev-parse', '--verify', '--quiet', `refs/remotes/origin/${BRANCH}`) || maybe('rev-parse', '--verify', '--quiet', `refs/heads/${BRANCH}`);

  aside('read-tree', 'HEAD:site');
  aside('read-tree', '--prefix=browser/', maybe('rev-parse', '--verify', '--quiet', `${parent}:browser`) || `${BROWSER}^{tree}`);
  const tree = aside('write-tree');
  if (parent && git('rev-parse', `${parent}^{tree}`) === tree) {
    console.log(`Already online: nothing has changed since ${parent.slice(0, 7)}.`);
  } else {
    const commit = git('commit-tree', tree, ...(parent ? ['-p', parent] : []), '-m', `Publish ${from}: ${said}`);
    console.log(`${BRANCH} ${commit.slice(0, 7)} is ${from}: ${said}`);
    if (dry) console.log(git('ls-tree', '-r', '--name-only', commit));
    else {
      git('push', 'origin', `${commit}:refs/heads/${BRANCH}`);
      git('update-ref', `refs/heads/${BRANCH}`, commit);
      console.log('Pushed. GitHub takes a minute or so to put it up.');
    }
  }
} catch (e) {
  console.error(e.stderr?.trim() || e.message);
  process.exitCode = 1;
} finally {
  rmSync(box, { recursive: true, force: true });
}
