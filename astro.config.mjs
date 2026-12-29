// @ts-check
import { defineConfig } from 'astro/config';

/** Adds /athlete/ to the dev server only: every movement of the 3D athlete on one page (tools/athlete/README.md). */
const athletePreview = {
  name: 'athlete-preview',
  hooks: {
    /** @param {{ command: string, injectRoute: (route: { pattern: string, entrypoint: string }) => void }} options */
    'astro:config:setup': ({ command, injectRoute }) => {
      if (command === 'dev') injectRoute({ pattern: '/athlete', entrypoint: './src/dev/athlete.astro' });
    },
  },
};

// GitHub Actions passes SITE and BASE_PATH from actions/configure-pages,
// so the same build works at user.github.io/<repo>/ or on a custom domain.
export default defineConfig({
  site: process.env.SITE || undefined,
  base: process.env.BASE_PATH || '/',
  trailingSlash: 'always',
  build: { format: 'directory' },
  devToolbar: { enabled: false },
  integrations: [athletePreview],
  // The 3D viewer is one large file, loaded only when he's about to appear.
  vite: { build: { chunkSizeWarningLimit: 700 } },
});
