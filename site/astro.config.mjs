import { defineConfig } from 'astro/config';
export default defineConfig({
  site: 'https://github.com/jaysanthosh/Brian-dots',
  base: '/',
  output: 'static',
  build: { format: 'file' },
  trailingSlash: 'never',
  devToolbar: { enabled: false },
});
