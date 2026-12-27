import { defineConfig } from '@inugram/cli'

export default defineConfig({
  outDir: 'dist',
  manifest: {
    author: 'vitaminc55',
  },
  plugins: {
    videofeed: 'src/videofeed/index.ts',
  },
})
