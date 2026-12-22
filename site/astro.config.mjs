import { defineConfig } from 'astro/config';
export default defineConfig({
  site: 'https://github.com/jaysanthosh/BrianOS',
  base: '/',
  output: 'static',
  build: { format: 'file' },
  trailingSlash: 'never',
  devToolbar: { enabled: false },
});
