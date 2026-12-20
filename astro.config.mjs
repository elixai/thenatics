// @ts-check
import { defineConfig } from 'astro/config';

// GitHub Actions passes SITE and BASE_PATH from actions/configure-pages,
// so the same build works at user.github.io/<repo>/ or on a custom domain.
export default defineConfig({
  site: process.env.SITE || undefined,
  base: process.env.BASE_PATH || '/',
  trailingSlash: 'always',
  build: { format: 'directory' },
  devToolbar: { enabled: false },
});
